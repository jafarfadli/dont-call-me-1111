using UnityEngine;

namespace DontCallMe.Story
{
    /// <summary>
    /// A person in the Story's rooms: a pixel-art cut-out standing on the floor that keeps turning to the
    /// camera, blinks, and moves the mouth while its line is written out. The picture has three frames side
    /// by side: still, talking, blinking (Tools/ArtGen/story_people.py).
    /// </summary>
    public class StoryActor : MonoBehaviour
    {
        [SerializeField] string key;
        [SerializeField] Renderer body;
        [Tooltip("How high the face is, for the camera.")]
        [SerializeField] float faceHeight = 1.42f;

        static readonly int BaseMapSt = Shader.PropertyToID("_BaseMap_ST");
        const float TurnSeconds = 0.28f;

        public string Key => key;
        public bool Here { get; private set; }
        public Vector3 Face => transform.position + Vector3.up * faceHeight;

        MaterialPropertyBlock block;
        float turn;
        float blinkIn = 2f;
        float mouth;
        bool talking;
        int frame = -1;

        /// <summary>Comes into the scene: the cut-out swings round to face the camera.</summary>
        public void Appear(Vector3 feet, bool instant = false)
        {
            transform.position = feet;
            gameObject.SetActive(true);
            if (!Here)
                turn = 0f;
            Here = true;
            if (instant)
                turn = 1f;
            blinkIn = Random.Range(1f, 3f);
            Place();
            Show(0);
        }

        public void Leave(bool instant = false)
        {
            Here = false;
            talking = false;
            if (instant || !gameObject.activeSelf)
            {
                turn = 0f;
                gameObject.SetActive(false);
            }
        }

        /// <summary>The mouth moves while the line is being written out.</summary>
        public void Talk(bool on)
        {
            talking = on;
            mouth = 0f;
        }

        void LateUpdate()
        {
            float dt = Time.deltaTime;
            turn = Mathf.MoveTowards(turn, Here ? 1f : 0f, dt / TurnSeconds);
            if (!Here && turn <= 0f)
            {
                gameObject.SetActive(false);
                return;
            }
            Place();
            blinkIn -= dt;
            if (blinkIn < -0.12f)
                blinkIn = Random.Range(1.8f, 4.6f);
            if (blinkIn < 0f && !talking)
            {
                Show(2);
                return;
            }
            if (!talking)
            {
                Show(0);
                return;
            }
            mouth += dt;
            Show(Mathf.Repeat(mouth, 0.26f) < 0.14f ? 1 : 0);
        }

        /// <summary>Faces the camera, less the part of the swing still to go.</summary>
        public void Place()
        {
            var cam = Camera.main;
            if (cam == null)
                return;
            Vector3 away = transform.position - cam.transform.position;
            away.y = 0f;
            if (away.sqrMagnitude < 0.0001f)
                return;
            float k = 1f - (1f - turn) * (1f - turn);
            transform.rotation = Quaternion.LookRotation(away.normalized, Vector3.up) * Quaternion.Euler(0f, (1f - k) * 88f, 0f);
        }

        void Show(int f)
        {
            if (f == frame || body == null)
                return;
            frame = f;
            block ??= new MaterialPropertyBlock();
            body.GetPropertyBlock(block);
            block.SetVector(BaseMapSt, new Vector4(1f / 3f, 1f, f / 3f, 0f));
            body.SetPropertyBlock(block);
        }

        void OnEnable() => frame = -1;
    }
}
