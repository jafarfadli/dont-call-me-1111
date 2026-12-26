using System.Collections.Generic;
using DontCallMe.Gameplay;
using DontCallMe.Story;
using UnityEngine;
using UnityEngine.Rendering;

namespace DontCallMe.Rendering
{
    /// <summary>
    /// Draws a set's still furniture in a few large pieces instead of hundreds of small ones. The room is
    /// built from over six hundred meshes, and each is drawn four times a frame (twice into the sun's shadow,
    /// once for the ink lines, once in colour): in a browser that is what a slow laptop spends its frame on.
    /// When the set wakes up its parts stop drawing themselves and are joined, by material for the colour and
    /// all together for the shadows and the ink lines (DCM_InkShape). Everything else about a part (colliders,
    /// name, place in the hierarchy) stays, and so does the picture: outline ids belong to materials, and ink
    /// detail that follows an object's own axes is carried along in the mesh (_DetailBaked in DCM_Toon).
    /// The art pipelines list the parts; whatever turns out to be usable (<see cref="Interactable"/>,
    /// <see cref="StoryProp"/>) is left out, since it lights up and may move, and so are the parts of the cat and the
    /// clock that move by themselves.
    /// </summary>
    public class MergeStatics : MonoBehaviour
    {
        [System.Serializable]
        public class Group
        {
            [Tooltip("What the joined pieces hang under: the set itself, or the first of the things that come and go together (the Story's DAY_ and NIGHT_ things).")]
            public Transform under;
            public MeshRenderer[] parts;
        }

        [SerializeField] Group[] groups = System.Array.Empty<Group>();
        [Tooltip("DontCallMe/InkShape: the shadows and ink lines of all the parts at once.")]
        [SerializeField] Shader shape;

        /// <summary>Off for tools that compare the two ways of drawing.</summary>
        public static bool Enabled = true;

        static readonly int DetailBaked = Shader.PropertyToID("_DetailBaked");
        static readonly int DetailMode = Shader.PropertyToID("_DetailMode");
        static readonly int DetailStrength = Shader.PropertyToID("_DetailStrength");
        static readonly int InkId = Shader.PropertyToID("_InkId");
        static readonly int Cull = Shader.PropertyToID("_Cull");

        /// <summary>One joined mesh in the making.</summary>
        class Piece
        {
            public readonly List<Vector3> positions = new List<Vector3>();
            public readonly List<Vector3> normals = new List<Vector3>();
            public readonly List<Vector2> uvs = new List<Vector2>();
            /// <summary>Where each corner is in its own object, and which way it faces there (ink detail that follows the object).</summary>
            public readonly List<Vector3> ownPositions = new List<Vector3>();
            public readonly List<Vector3> ownNormals = new List<Vector3>();
            public readonly List<int> triangles = new List<int>();
        }

        readonly List<Object> made = new List<Object>();
        // One part's data, reused from part to part.
        readonly List<Vector3> vertices = new List<Vector3>();
        readonly List<Vector3> normals = new List<Vector3>();
        readonly List<Vector2> uvs = new List<Vector2>();
        readonly List<int> triangles = new List<int>();

        /// <summary>Used by the art pipelines.</summary>
        public void Set(Group[] all, Shader inkShape)
        {
            groups = all;
            shape = inkShape;
        }

        void Awake()
        {
            if (!Enabled || shape == null)
                return;
            foreach (var group in groups)
                if (group.under != null)
                    Merge(group);
        }

        void OnDestroy()
        {
            foreach (var o in made)
                Destroy(o);
        }

        /// <summary>Switched off in the scene, itself or something it hangs under.</summary>
        bool IsPutAway(Transform part)
        {
            for (var t = part; t != null && t != transform; t = t.parent)
                if (!t.gameObject.activeSelf)
                    return true;
            return false;
        }

        static bool IsCutout(Material m) => m.renderQueue >= (int)RenderQueue.AlphaTest;

        static bool FollowsObject(Material m) =>
            m.HasFloat(DetailMode) && Mathf.Approximately(m.GetFloat(DetailMode), 1f) && m.GetFloat(DetailStrength) > 0f;

        void Merge(Group group)
        {
            var colours = new Dictionary<Material, Piece>();
            var shapes = new Dictionary<float, Piece>();
            var toGroup = group.under.worldToLocalMatrix;
            foreach (var part in group.parts)
            {
                if (part == null || !part.enabled || part.isPartOfStaticBatch || !part.TryGetComponent<MeshFilter>(out var filter) || filter.sharedMesh == null || !filter.sharedMesh.isReadable ||
                    RoomCat.Moves(part.name) || WallClock.Moves(part.name) ||
                    part.GetComponentInParent<Interactable>(true) != null || part.GetComponentInParent<StoryProp>(true) != null || DeskPaper.IsPage(part) ||
                    group.under == transform && IsPutAway(part.transform))
                    continue;
                var mesh = filter.sharedMesh;
                var toPiece = toGroup * part.localToWorldMatrix;
                mesh.GetVertices(vertices);
                mesh.GetNormals(normals);
                mesh.GetUVs(0, uvs);
                var materials = part.sharedMaterials;
                for (int s = 0; s < mesh.subMeshCount && s < materials.Length; s++)
                {
                    var material = materials[s];
                    if (material == null)
                        continue;
                    mesh.GetTriangles(triangles, s);
                    if (!colours.TryGetValue(material, out var colour))
                        colours[material] = colour = new Piece();
                    Add(colour, toPiece, FollowsObject(material), null);
                    if (IsCutout(material))
                        continue;
                    float cull = material.HasFloat(Cull) ? material.GetFloat(Cull) : 2f;
                    if (!shapes.TryGetValue(cull, out var lines))
                        shapes[cull] = lines = new Piece();
                    Add(lines, toPiece, false, material.HasFloat(InkId) ? material.GetFloat(InkId) : 0f);
                }
                part.enabled = false;
            }
            var room = new Bounds();
            foreach (var piece in shapes.Values)
                foreach (var p in piece.positions)
                    room.Encapsulate(p);
            foreach (var pair in colours)
                BuildColour(group.under, pair.Key, pair.Value, room);
            foreach (var pair in shapes)
                BuildShape(group.under, pair.Key, pair.Value);
        }

        int[] placed = System.Array.Empty<int>();

        /// <summary>Appends the triangles just read to a piece; with an ink id, the id takes the place of the texture coordinates.</summary>
        void Add(Piece piece, Matrix4x4 toPiece, bool own, float? inkId)
        {
            if (placed.Length < vertices.Count)
                placed = new int[Mathf.NextPowerOfTwo(vertices.Count)];
            System.Array.Clear(placed, 0, vertices.Count);
            var normalToPiece = toPiece.inverse.transpose;
            // A mirrored part turns its triangles over.
            bool mirrored = toPiece.determinant < 0f;
            for (int t = 0; t < triangles.Count; t += 3)
                for (int k = 0; k < 3; k++)
                {
                    int v = triangles[t + (mirrored ? 2 - k : k)];
                    if (placed[v] == 0)
                    {
                        piece.positions.Add(toPiece.MultiplyPoint3x4(vertices[v]));
                        placed[v] = piece.positions.Count;
                        var n = v < normals.Count ? normals[v] : Vector3.up;
                        piece.normals.Add(normalToPiece.MultiplyVector(n).normalized);
                        piece.uvs.Add(inkId.HasValue ? new Vector2(inkId.Value, 0f) : v < uvs.Count ? uvs[v] : Vector2.zero);
                        if (own)
                        {
                            piece.ownPositions.Add(vertices[v]);
                            piece.ownNormals.Add(n);
                        }
                    }
                    piece.triangles.Add(placed[v] - 1);
                }
        }

        void BuildColour(Transform under, Material source, Piece piece, Bounds room)
        {
            var material = new Material(source) { name = source.name + " (merged)", hideFlags = HideFlags.DontSave };
            made.Add(material);
            bool cutout = IsCutout(source);
            if (!cutout)
                material.SetShaderPassEnabled("DepthNormals", false);
            if (piece.ownPositions.Count > 0)
                material.SetFloat(DetailBaked, 1f);
            var mesh = Build(source.name, piece);
            // Walls, floor and whatever else runs through the whole room go last: most of it is behind something by then.
            var size = mesh.bounds.size;
            if (size.x > room.size.x * 0.5f && size.z > room.size.z * 0.5f)
                material.renderQueue = source.renderQueue + 1;
            Show(under, source.name, mesh, material, cutout ? ShadowCastingMode.On : ShadowCastingMode.Off);
        }

        void BuildShape(Transform under, float cull, Piece piece)
        {
            var material = new Material(shape) { name = "InkShape", hideFlags = HideFlags.DontSave };
            made.Add(material);
            material.SetFloat(Cull, cull);
            Show(under, "shape", Build("shape", piece), material, ShadowCastingMode.On);
        }

        Mesh Build(string name, Piece piece)
        {
            var mesh = new Mesh { name = "Merged " + name, hideFlags = HideFlags.DontSave };
            made.Add(mesh);
            if (piece.positions.Count > 65535)
                mesh.indexFormat = IndexFormat.UInt32;
            mesh.SetVertices(piece.positions);
            mesh.SetNormals(piece.normals);
            mesh.SetUVs(0, piece.uvs);
            if (piece.ownPositions.Count > 0)
            {
                mesh.SetUVs(2, piece.ownPositions);
                mesh.SetUVs(3, piece.ownNormals);
            }
            mesh.SetTriangles(piece.triangles, 0);
            mesh.UploadMeshData(true);
            return mesh;
        }

        static void Show(Transform under, string name, Mesh mesh, Material material, ShadowCastingMode shadows)
        {
            var go = new GameObject("Merged " + name) { hideFlags = HideFlags.DontSave };
            go.transform.SetParent(under, false);
            go.layer = under.gameObject.layer;
            go.AddComponent<MeshFilter>().sharedMesh = mesh;
            var r = go.AddComponent<MeshRenderer>();
            r.sharedMaterial = material;
            r.shadowCastingMode = shadows;
            r.receiveShadows = true;
            r.lightProbeUsage = LightProbeUsage.Off;
            r.reflectionProbeUsage = ReflectionProbeUsage.Off;
        }
    }
}
