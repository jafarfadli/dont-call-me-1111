using DontCallMe.Audio;
using DontCallMe.UI;
using UnityEngine;

namespace DontCallMe.Story
{
    /// <summary>
    /// A person in the Story's rooms (Tools/ArtGen/blender/story_figures.py). They stand where the chapter puts them,
    /// turned to Doyun: they breathe, blink, glance aside, follow him with the head, and move the mouth with their
    /// voice, or while their line is written out. The face is a picture with four frames: still, eyes shut, two of talking.
    /// </summary>
    public class StoryActor : MonoBehaviour
    {
        [SerializeField] string key;
        [Tooltip("The whole model; it walks, breathes and sways inside this object, which stays on its mark.")]
        [SerializeField] Transform model;
        [Tooltip("An empty at the top of the neck, with the face and the hair under it.")]
        [SerializeField] Transform head;
        [Tooltip("The head's rotation when it looks straight ahead (the model brings Blender's axes).")]
        [SerializeField] Quaternion headAhead = Quaternion.identity;
        [SerializeField] Renderer face;
        [Tooltip("How high the face is, for the camera.")]
        [SerializeField] float faceHeight = 1.42f;
        [Tooltip("Where the still face, the shut eyes and the two open mouths lie on the picture.")]
        [SerializeField] Vector2[] frames = new Vector2[4];
        [Tooltip("How far the head turns from the body, in degrees.")]
        [SerializeField] float headTurn = 28f;
        [Tooltip("Where the eyes rest while someone else speaks: right and down, in degrees (Arin watches over Mom).")]
        [SerializeField] Vector2 rest;

        static readonly int BaseMapSt = Shader.PropertyToID("_BaseMap_ST");
        const float WalkSpeed = 1.65f;
        const float TurnSeconds = 0.75f;
        const float StrideRate = 4.2f;
        const int Still = 0, Shut = 1, Open = 2, Wide = 3;

        public string Key => key;
        public bool Here { get; private set; }
        public Vector3 Face => transform.position + Vector3.up * faceHeight;

        /// <summary>From now on they look at this (null: at Doyun again).</summary>
        public void Watch(Vector3? thing) => watched = thing;

        /// <summary>Hands full (Mom at the stove): the body goes along with the work.</summary>
        public bool Busy { get; set; }

        /// <summary>How loud their feet are while they walk; 0 leaves the steps to whoever wrote the scene.</summary>
        public float Footfall { get; set; }

        MaterialPropertyBlock block;
        Renderer[] parts;
        int frame = -1;
        float time;
        float blinkIn = 2f;
        bool talking;
        VoiceShape voice;
        float talkedFor;
        float mouthIn;
        int mouth;
        // Coming in: how far there is to walk, and the seconds since.
        Vector3 from;
        Vector3? corner;
        float entered, enterSeconds;
        float pace = 1f;
        float leftFor;
        int steps;
        float busy;
        Vector3? watched;
        float? seat;
        // Where the head points against the body, and what it is doing there.
        Vector2 look, lookSpeed, aim;
        float aimFor;
        float heading, headingSpeed;

        /// <summary>
        /// Comes into the scene. Without <paramref name="comingFrom"/> they were there all along and turn round to
        /// Doyun; with it they walk in from that side, and somebody who kneels here drops to the knees at the end.
        /// Somebody <paramref name="watching"/> a thing in the room does not know he is looking. At a
        /// <paramref name="hurry"/> above 1 they run in, bent forward. The way in bends at a <paramref name="round"/>
        /// given: past a door's frame, say, and not through it. Whoever sits is <paramref name="facing"/> the way the
        /// seat does (degrees about the up axis; at 0 they look along -Z), and only the head turns.
        /// </summary>
        public void Appear(Vector3 feet, bool instant = false, Vector3? comingFrom = null, float stand = 0f, Vector3? watching = null, float hurry = 1f, Vector3? round = null, float? facing = null)
        {
            pace = hurry;
            transform.position = feet;
            watched = watching;
            seat = facing;
            gameObject.SetActive(true);
            parts ??= GetComponentsInChildren<Renderer>(true);
            Here = true;
            leftFor = 0f;
            time = Random.Range(0f, 20f);
            blinkIn = Random.Range(1f, 3f);
            look = lookSpeed = aim = Vector2.zero;
            aimFor = 0f;
            heading = WantedHeading();
            headingSpeed = 0f;
            from = Vector3.zero;
            corner = round - feet;
            entered = 0f;
            enterSeconds = 0f;
            steps = 0;
            busy = 0f;
            Busy = false;
            Footfall = 0f;
            if (!instant)
            {
                if (comingFrom.HasValue)
                {
                    from = comingFrom.Value - feet;
                    from.y = 0f;
                }
                enterSeconds = Mathf.Max(TurnSeconds, 0.25f + from.magnitude / WalkSpeed) / pace;
                from.y = stand;
            }
            frame = -1;
            Show(Still);
            Place();
        }

        /// <summary>Walks over to another spot from where they are.</summary>
        public void WalkTo(Vector3 feet, float hurry = 1f)
        {
            from = transform.position - feet;
            from.y = 0f;
            corner = null;
            pace = hurry;
            transform.position = feet;
            entered = 0f;
            steps = 0;
            enterSeconds = (0.25f + from.magnitude / WalkSpeed) / pace;
            Place();
        }

        /// <summary>Goes out of the scene, unseen: they stay until the camera has turned away from them.</summary>
        public void Leave(bool instant = false)
        {
            Here = false;
            talking = false;
            leftFor = 0f;
            if (instant || !gameObject.activeSelf)
                gameObject.SetActive(false);
        }

        /// <summary>A line without a voice takes a breath: the mouth is shut.</summary>
        public bool Resting { get; set; }

        /// <summary>Out of breath: they breathe deep and fast.</summary>
        public bool Winded { get; set; }

        /// <summary>The mouth moves: as <paramref name="shape"/> goes, the line's voice, or by itself while the line is being written out.</summary>
        public void Talk(bool on, VoiceShape shape = null)
        {
            talking = on;
            voice = shape;
            talkedFor = 0f;
            Resting = false;
            mouthIn = 0f;
            mouth = Still;
            // Whoever speaks looks at him.
            aimFor = on ? 0f : Random.Range(0.6f, 1.4f);
            if (on)
                aim = Vector2.zero;
        }

        void LateUpdate()
        {
            float dt = Time.deltaTime;
            time += dt;
            if (!Here)
            {
                leftFor += dt;
                if (!Seen() || leftFor > 3f)
                {
                    gameObject.SetActive(false);
                    return;
                }
            }
            entered += dt;
            busy = Mathf.MoveTowards(busy, Busy ? 1f : 0f, dt * 1.6f);
            Look(dt);
            Place();
            Mouth(dt);
            Step();
        }

        /// <summary>A foot comes down: heard, if their feet are.</summary>
        void Step()
        {
            if (Footfall <= 0f || entered >= enterSeconds - 0.15f)
                return;
            int now = 1 + Mathf.FloorToInt(entered * WalkSpeed * pace * StrideRate / Mathf.PI);
            if (now <= steps)
                return;
            steps = now;
            Sfx.Play(Sfx.Footstep, Footfall);
        }

        bool Seen()
        {
            var cam = Camera.main;
            if (cam == null)
                return false;
            var planes = GeometryUtility.CalculateFrustumPlanes(cam);
            foreach (var r in parts)
                if (GeometryUtility.TestPlanesAABB(planes, r.bounds))
                    return true;
            return false;
        }

        // ---------------------------------------------------------------- the head

        /// <summary>The head follows Doyun; while nobody listens to them they glance about.</summary>
        void Look(float dt)
        {
            aimFor -= dt;
            if (aimFor <= 0f && !talking)
            {
                bool away = aim == rest && rest == Vector2.zero;
                aim = away ? new Vector2(Random.Range(9f, 17f) * (Random.value < 0.5f ? -1f : 1f), Random.Range(-3f, 7f)) : rest;
                aimFor = away ? Random.Range(0.7f, 1.6f) : Random.Range(3.5f, 8f);
            }
            var to = aim + ToWatched();
            to.x = Mathf.Clamp(to.x, -headTurn, headTurn);
            to.y = Mathf.Clamp(to.y, -14f, LowestLook());
            look = Vector2.SmoothDamp(look, to, ref lookSpeed, talking ? 0.16f : 0.26f, 400f, Mathf.Max(0.0001f, dt));
        }

        /// <summary>
        /// How far down they may look. The neck turns with the head, about its top: seen from behind, a head bent over
        /// the stove would push the neck's foot out through the back of the clothes.
        /// </summary>
        float LowestLook()
        {
            var cam = Camera.main;
            if (cam == null)
                return 26f;
            var to = cam.transform.position - transform.position;
            float ahead = -Mathf.Cos(Mathf.DeltaAngle(heading, Mathf.Atan2(to.x, to.z) * Mathf.Rad2Deg) * Mathf.Deg2Rad);
            return Mathf.Lerp(4f, 26f, Mathf.InverseLerp(-0.35f, 0.25f, ahead));
        }

        /// <summary>What they turn to: the thing they are watching, else Doyun.</summary>
        bool Watched(out Vector3 at)
        {
            at = watched ?? Vector3.zero;
            if (watched.HasValue)
                return true;
            var cam = Camera.main;
            if (cam != null)
                at = cam.transform.position;
            return cam != null;
        }

        /// <summary>From straight ahead to what they turn to: right and down as they see it, in degrees.</summary>
        Vector2 ToWatched()
        {
            if (!Watched(out var at))
                return Vector2.zero;
            var to = at - Face;
            float yaw = Mathf.DeltaAngle(heading, Mathf.Atan2(-to.x, -to.z) * Mathf.Rad2Deg);
            float pitch = -Mathf.Atan2(to.y, new Vector2(to.x, to.z).magnitude) * Mathf.Rad2Deg;
            return new Vector2(yaw, pitch * 0.6f);
        }

        float WantedHeading()
        {
            if (seat.HasValue)
                return seat.Value;
            if (!Watched(out var at))
                return heading;
            var away = transform.position - at;
            return Mathf.Atan2(away.x, away.z) * Mathf.Rad2Deg;
        }

        // ---------------------------------------------------------------- the body

        /// <summary>Puts the body and the head where this moment has them.</summary>
        public void Place()
        {
            // The camera has moved on: the body turns after it, slower than the head.
            float wanted = WantedHeading();
            if (Here && Mathf.Abs(Mathf.DeltaAngle(heading, wanted)) > 12f || Mathf.Abs(headingSpeed) > 2f)
                heading = Mathf.SmoothDampAngle(heading, wanted, ref headingSpeed, 0.35f, 220f, Mathf.Max(0.0001f, Time.deltaTime));

            float walk = enterSeconds > 0f ? Mathf.Clamp01(entered / enterSeconds) : 1f;
            float left = 1f - walk;
            var flat = new Vector3(from.x, 0f, from.z);
            float way = flat.magnitude;
            // An even pace that settles in the last steps.
            float far = left * (way > 0f ? Mathf.Lerp(1f, left, walk) : 0f);
            var place = corner.HasValue ? flat * (far * far) + corner.Value * (2f * far * (1f - far)) : flat * far;
            // Kneeling somebody comes in upright and goes down at the end.
            place.y = from.y * (1f - Mathf.SmoothStep(0f, 1f, Mathf.InverseLerp(0.45f, 0.95f, walk)));
            float stride = Mathf.Clamp01(left * 4f) * (way > 0.3f ? 1f : 0f);
            float foot = Mathf.Sin(entered * WalkSpeed * pace * StrideRate);
            place.y -= Mathf.Abs(foot) * 0.026f * pace * stride;
            // Turned the way they walk, or to what they were doing, until they face him.
            float turned = 0f;
            if (walk < 1f)
            {
                float at = way > 0.3f ? Mathf.DeltaAngle(heading, Mathf.Atan2(flat.x, flat.z) * Mathf.Rad2Deg) * 0.72f : 104f * (heading > 0f ? 1f : -1f);
                turned = at * (1f - Mathf.SmoothStep(0f, 1f, Mathf.InverseLerp(way > 0.3f ? 0.35f : 0f, 1f, walk)));
            }

            float breath = Mathf.Sin(time * (Winded ? 5.2f : 1.7f)) * (Winded ? 3.2f : 1f);
            float sway = (Mathf.Sin(time * 0.53f) + 0.6f * Mathf.Sin(time * 0.91f + 1.3f)) * (seat.HasValue ? 0.4f : 1f);
            transform.rotation = Quaternion.identity;
            model.localPosition = place;
            // Stirring, reaching for the next thing.
            float work = busy * (Mathf.Sin(time * 2.6f) * 1.1f + Mathf.Sin(time * 0.7f) * 5f);
            // The model looks along -Z, so leaning forward is a turn below zero.
            float lean = Mathf.Max(0f, pace - 1f) * -5f * stride + (Winded ? breath * 0.22f : 0f) - busy * (2.2f + 0.6f * Mathf.Sin(time * 2.6f));
            model.localRotation = Quaternion.Euler(lean, heading + turned + work + sway * 0.7f, sway * 0.22f + foot * 1.3f * stride);
            model.localScale = new Vector3(1f + breath * 0.0012f, 1f + breath * 0.0022f, 1f + breath * 0.0030f);
            float nod = talking ? 2.2f * Mathf.Sin(time * 6.1f) * Mathf.PerlinNoise(time * 1.4f, 0.7f) + 1.2f : 0f;
            head.rotation = model.rotation * Quaternion.Euler(-look.y - nod, look.x - turned * 0.35f, sway * 0.5f) * headAhead;
        }

        // ---------------------------------------------------------------- the face

        void Mouth(float dt)
        {
            blinkIn -= dt;
            if (blinkIn < -0.11f)
                blinkIn = Random.Range(1.8f, 4.6f);
            mouthIn -= dt;
            if (talking && voice != null)
            {
                talkedFor += dt;
                int lips = voice.Lips(talkedFor) switch { 0 => Still, 1 => Open, _ => Wide };
                if (lips != mouth && mouthIn <= 0f)
                {
                    mouth = lips;
                    mouthIn = 0.06f;
                }
            }
            else if (talking)
            {
                if (Resting)
                {
                    mouth = Still;
                }
                else if (mouthIn <= 0f)
                {
                    // Syllables: open, wider, now and then shut.
                    mouth = mouth == Still ? (Random.value < 0.6f ? Open : Wide) : Random.value < 0.45f ? Still : mouth == Open ? Wide : Open;
                    mouthIn = Random.Range(0.07f, 0.13f);
                }
            }
            Show(blinkIn < 0f && (!talking || mouth == Still) ? Shut : talking ? mouth : Still);
        }

        void Show(int f)
        {
            if (f == frame || face == null)
                return;
            frame = f;
            block ??= new MaterialPropertyBlock();
            face.GetPropertyBlock(block);
            block.SetVector(BaseMapSt, new Vector4(1f, 1f, frames[f].x, frames[f].y));
            face.SetPropertyBlock(block);
        }

        void OnEnable() => frame = -1;
    }
}
