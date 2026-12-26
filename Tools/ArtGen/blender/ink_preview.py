"""Shows a Blender scene about as the game draws it, without Unity: flat colours in hard bands of light, ink lines
where the depth, the surface or the part changes (DCM_Toon.shader and DCM_InkComposite.shader).

    shot = Shot((0, -1.6, 1.55), (0, 0, 1.42), fov=56, size=(960, 1080))
    shot.save("/tmp/x.png", light=HOME)

A mesh brings its picture in the material's `atlas` custom property (a PNG), its corners in that picture in UVMap,
and the ink id of each face in the face attribute `part`. Cycles draws one sample of each pixel; numpy does the rest.
"""
import math
import os
import tempfile

import bpy
import numpy as np
import OpenImageIO as oiio
from mathutils import Vector

INK = np.array([0.13, 0.11, 0.17])

# The light of StoryStage.Moods, in Blender's axes: (towards the sun, colour, strength), (towards the fill, colour,
# strength), then the light from above, the sides and below.


def _towards(x, y, z):
    v = np.array([-x, -z, -y], dtype=np.float64)
    return v / np.linalg.norm(v)


HOME = dict(sun=(_towards(0.28, -0.62, -0.8), (1, 0.86, 0.68), 1.35), fill=(_towards(0.45, -0.55, -0.7), (0.82, 0.9, 1), 0.42),
            sky=(0.58, 0.64, 0.78), side=(0.58, 0.61, 0.7), ground=(0.58, 0.52, 0.48), back=(0.80, 0.70, 0.55))
PLANT = dict(sun=(_towards(0.3, -0.95, 0.35), (0.96, 1, 0.98), 1.1), fill=(_towards(-0.35, -0.4, 0.8), (0.9, 0.98, 1), 0.42),
             sky=(0.66, 0.72, 0.78), side=(0.63, 0.68, 0.71), ground=(0.55, 0.59, 0.58), back=(0.72, 0.74, 0.70))
NIGHT = dict(sun=(_towards(0.1, -0.95, 0.1), (1, 0.76, 0.46), 1.2), fill=(_towards(0.2, -0.9, 0.1), (0.5, 0.58, 0.9), 0.07),
             sky=(0.2, 0.25, 0.44), side=(0.19, 0.22, 0.39), ground=(0.16, 0.16, 0.28), back=(0.35, 0.22, 0.16))


def seen(light, look):
    """The same light for somebody whom the viewer sees by looking along `look` (x, y in the room): the picture is
    always taken along +Y."""
    lx, ly = look[0] / math.hypot(*look), look[1] / math.hypot(*look)
    out = dict(light)
    for k in ("sun", "fill"):
        v, c, power = light[k]
        out[k] = (np.array([v[0] * ly - v[1] * lx, v[0] * lx + v[1] * ly, v[2]]), c, power)
    return out


def linear(c):
    c = np.asarray(c, dtype=np.float64)
    return np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)


def srgb(c):
    c = np.clip(c, 0, 1)
    return np.where(c <= 0.0031308, c * 12.92, 1.055 * c ** (1 / 2.4) - 0.055)


def step(x, at, soft):
    t = np.clip((x - at + soft) / (2 * soft), 0, 1)
    return t * t * (3 - 2 * t)


def load(path):
    img = oiio.ImageBuf(path)
    a = img.get_pixels(oiio.FLOAT)
    if a.shape[2] == 1:
        a = np.repeat(a, 3, axis=2)
    return a[:, :, :3]


class Shot:
    def __init__(self, eye, target, fov=56, size=(960, 1080), sun=None, frame=(0.0, 0.0), framed="Face"):
        """fov: from top to bottom, as in Unity. frame: how far the picture slides on materials named `framed`."""
        self.size, self.frame, self.framed = size, frame, framed
        self.eye = np.array(eye, dtype=np.float64)
        scn = bpy.context.scene
        scn.render.engine = 'CYCLES'
        scn.cycles.samples = 1
        scn.cycles.use_adaptive_sampling = False
        scn.cycles.use_denoising = False
        scn.cycles.pixel_filter_type = 'BOX'
        scn.cycles.filter_width = 0.01
        scn.cycles.max_bounces = 0
        scn.render.film_transparent = True
        scn.render.resolution_x, scn.render.resolution_y = size
        scn.render.resolution_percentage = 100
        scn.view_settings.view_transform = 'Raw'
        cam_data = bpy.data.cameras.new("PreviewEye")
        cam_data.sensor_fit = 'VERTICAL'
        cam_data.angle_y = math.radians(fov)
        cam_data.clip_start = 0.02
        cam = bpy.data.objects.new("PreviewEye", cam_data)
        scn.collection.objects.link(cam)
        cam.location = eye
        cam.rotation_euler = (Vector(target) - Vector(eye)).to_track_quat('-Z', 'Y').to_euler()
        scn.camera = cam
        lamp = None
        if sun is not None:
            data = bpy.data.lights.new("PreviewSun", 'SUN')
            data.angle = 0
            data.energy = math.pi
            lamp = bpy.data.objects.new("PreviewSun", data)
            scn.collection.objects.link(lamp)
            lamp.rotation_euler = Vector(-sun).to_track_quat('-Z', 'Y').to_euler()
        self.atlases = []
        kept = self._dress()
        layer = scn.view_layers[0]
        layer.use_pass_z = layer.use_pass_normal = layer.use_pass_diffuse_direct = True
        names = {a.name for a in layer.aovs}
        for n in ("where", "part"):
            if n not in names:
                a = layer.aovs.add()
                a.name = n
        scn.render.image_settings.media_type = 'MULTI_LAYER_IMAGE'
        scn.render.image_settings.file_format = 'OPEN_EXR_MULTILAYER'
        scn.render.image_settings.color_depth = '32'
        path = os.path.join(tempfile.gettempdir(), "ink_preview_%d.exr" % os.getpid())
        scn.render.filepath = path
        bpy.ops.render.render(write_still=True)
        self._read(path)
        os.remove(path)
        for slot, mat in kept:
            slot.material = mat
        bpy.data.objects.remove(cam)
        if lamp:
            bpy.data.objects.remove(lamp)

    def _dress(self):
        """One plain material per picture that also writes down where on the picture a pixel is, and its part."""
        kept, made = [], {}
        for ob in bpy.context.scene.objects:
            if ob.type != 'MESH' or ob.hide_render:
                continue
            for slot in ob.material_slots:
                mat = slot.material
                key = mat.name if mat else ""
                if key not in made:
                    number = len(self.atlases)
                    self.atlases.append((load(mat["atlas"]) if mat and "atlas" in mat else np.full((1, 1, 3), [mat.diffuse_color[:3] if mat else (0.7, 0.7, 0.7)]),
                                         mat is not None and "atlas" in mat, mat is not None and self.framed in mat.name,
                                         mat is not None and mat.name.endswith(("_Face", "_Hair"))))
                    m = bpy.data.materials.new("Preview_%d" % number)
                    m.use_nodes = True
                    t = m.node_tree
                    t.nodes.clear()
                    out = t.nodes.new('ShaderNodeOutputMaterial')
                    dif = t.nodes.new('ShaderNodeBsdfDiffuse')
                    dif.inputs['Color'].default_value = (1, 1, 1, 1)
                    t.links.new(dif.outputs[0], out.inputs[0])
                    uv = t.nodes.new('ShaderNodeUVMap')
                    uv.uv_map = "UVMap"
                    a = t.nodes.new('ShaderNodeOutputAOV')
                    a.aov_name = "where"
                    t.links.new(uv.outputs[0], a.inputs['Color'])
                    at = t.nodes.new('ShaderNodeAttribute')
                    at.attribute_name = "part"
                    mix = t.nodes.new('ShaderNodeCombineXYZ')
                    mix.inputs[1].default_value = number + 1
                    t.links.new(at.outputs['Fac'], mix.inputs[0])
                    b = t.nodes.new('ShaderNodeOutputAOV')
                    b.aov_name = "part"
                    t.links.new(mix.outputs[0], b.inputs['Color'])
                    made[key] = m
                kept.append((slot, mat))
                slot.material = made[key]
        return kept

    def _read(self, path):
        # Blender writes each layer as a picture of its own in the file.
        layers = {}
        for i in range(oiio.ImageBuf(path).nsubimages):
            buf = oiio.ImageBuf(path, i, 0)
            px = buf.get_pixels(oiio.FLOAT)
            for k, n in enumerate(buf.spec().channelnames):
                layers[n] = px[:, :, k]

        def pick(what, letters):
            out = [next(layers[n] for n in layers if n.endswith("." + what + "." + l)) for l in letters]
            return np.stack(out, axis=2) if len(out) > 1 else out[0]
        self.depth = pick("Depth", "Z")
        self.normal = pick("Normal", "XYZ")
        self.lit = pick("Diffuse Direct" if any("Diffuse Direct" in n for n in layers) else "DiffDir", "RGB")[:, :, 0]
        self.where = pick("where", "RGB")
        self.part = pick("part", "RGB")
        self.solid = self.part[:, :, 1] > 0.5
        self.depth = np.where(self.solid, self.depth, 1e4)

    def colours(self):
        """The picture's colour under each pixel, linear, softly read (bilinear)."""
        h, w = self.depth.shape
        out = np.zeros((h, w, 3))
        for i, (atlas, mapped, framed, _) in enumerate(self.atlases):
            mine = np.round(self.part[:, :, 1]) == i + 1
            if not mine.any():
                continue
            if not mapped:
                out[mine] = atlas[0, 0]
                continue
            ah, aw = atlas.shape[:2]
            u = (self.where[:, :, 0][mine] + (self.frame[0] if framed else 0)) * aw - 0.5
            v = (1 - self.where[:, :, 1][mine] - (self.frame[1] if framed else 0)) * ah - 0.5
            x0, y0 = np.floor(u).astype(int), np.floor(v).astype(int)
            fx, fy = (u - x0)[:, None], (v - y0)[:, None]
            c = 0
            for dy in (0, 1):
                for dx in (0, 1):
                    c = c + linear(atlas[np.clip(y0 + dy, 0, ah - 1), np.clip(x0 + dx, 0, aw - 1)]) * (fx if dx else 1 - fx) * (fy if dy else 1 - fy)
            out[mine] = c
        return out

    def save(self, path, light=HOME, glow=0.0, thickness=1):
        n = self.normal / np.maximum(np.linalg.norm(self.normal, axis=2, keepdims=True), 1e-6)
        colour = self.colours()
        up = n[:, :, 2:3]
        sky, side, ground = (linear(np.array(light[k])) for k in ("sky", "side", "ground"))
        ambient = side * (1 - np.abs(up)) + sky * np.maximum(up, 0) + ground * np.maximum(-up, 0)
        direct = np.zeros_like(colour)
        towards, c, power = light["sun"]
        # The game reads the shadow a hand's breadth in front of a face, clear of its own nose and fringe (_ShadowLift).
        seen = (self.lit > 1e-4) | np.isin(np.round(self.part[:, :, 1]), [i + 1 for i, a in enumerate(self.atlases) if a[3]])
        direct += linear(np.array(c)) * power * (step(n @ towards, 0, 0.03) * seen)[:, :, None]
        towards, c, power = light["fill"]
        direct += linear(np.array(c)) * power * step(n @ towards, 0.1, 0.04)[:, :, None]
        rgb = colour * (ambient + direct + glow)
        back = linear(np.array(light["back"]))
        rgb = np.where(self.solid[:, :, None], rgb, back)
        rgb = rgb * (1 - self._ink(n, thickness)[:, :, None]) + linear(INK) * self._ink(n, thickness)[:, :, None]
        out = (srgb(rgb) * np.array([1, 0.985, 0.955]) * 255 + 0.5).astype(np.uint8)
        img = oiio.ImageBuf(oiio.ImageSpec(out.shape[1], out.shape[0], 3, oiio.UINT8))
        img.set_pixels(oiio.ROI(), np.ascontiguousarray(out))
        img.write(path)
        return path

    def _ink(self, n, r):
        def moved(a, dx, dy):
            return np.roll(np.roll(a, -dy, axis=0), -dx, axis=1)
        w = np.where(self.solid, 1 / self.depth, 0)
        between = (n + moved(n, 1, 0) + moved(n, 0, 1) + moved(n, 1, 1)) / 4
        between /= np.maximum(np.linalg.norm(between, axis=2, keepdims=True), 1e-6)
        ring = [(-1, -1), (0, -1), (1, -1), (-1, 0), (1, 0), (-1, 1), (0, 1), (1, 1)]
        ws = [moved(w, dx * r, dy * r) for dx, dy in ring]
        lap = np.max([np.abs(ws[i] + ws[7 - i] - 2 * w) for i in range(4)], axis=0)
        depth = step(lap / np.maximum(np.max(ws + [w], axis=0), 1e-5), 0.0104, 0.0024)
        crease = np.zeros_like(w)
        ident = np.zeros_like(w)
        part = np.round(self.part[:, :, 0]) + 1000 * np.round(self.part[:, :, 1])
        for (dx, dy) in ring:
            both = self.solid & moved(self.solid, dx * r, dy * r)
            crease = np.maximum(crease, np.where(both, 1 - np.sum(between * moved(between, dx * r, dy * r), axis=2), 0))
            ident = np.maximum(ident, both & (part != moved(part, dx * r, dy * r)))
        return np.maximum(np.maximum(depth, step(crease, 0.4, 0.05) * 0.85), ident * 0.9) * 0.85


def sheet(paths, out, columns=3):
    """Several pictures of one size side by side."""
    pics = [load(p) for p in paths]
    h, w = pics[0].shape[:2]
    rows = (len(pics) + columns - 1) // columns
    page = np.ones((rows * h, columns * w, 3), dtype=np.float32) * 0.1
    for i, p in enumerate(pics):
        page[(i // columns) * h:(i // columns) * h + h, (i % columns) * w:(i % columns) * w + w] = p
    img = oiio.ImageBuf(oiio.ImageSpec(page.shape[1], page.shape[0], 3, oiio.UINT8))
    img.set_pixels(oiio.ROI(), np.ascontiguousarray((page * 255 + 0.5).astype(np.uint8)))
    img.write(out)
