using DontCallMe.UI;
using UnityEngine;
using UnityEngine.SceneManagement;

namespace DontCallMe.Gameplay
{
    /// <summary>
    /// Mandu, asleep on the bed wherever the room is shown: the flank rises and falls, now and then an ear twitches.
    /// Petted (<see cref="RoomThings"/>), the cat purrs and breathes deeper for a while.
    /// </summary>
    public class RoomCat : MonoBehaviour
    {
        /// <summary>One breath of a sleeping cat, in seconds.</summary>
        const float Breath = 2.8f;
        /// <summary>How long one purr goes on (the recordings are a little longer).</summary>
        const float Purring = 4f;

        Transform flank;
        Transform[] ears;
        Vector3 alongNose;
        float breath, depth = 1f, purrUntil = -1f;
        float twitchAt, twitch = 1f;
        int twitching;

        /// <summary>The parts of the model that move, so they are not joined with the furniture (MergeStatics).</summary>
        public static bool Moves(string part) => part.StartsWith("Cat_Body") || part.StartsWith("Cat_Haunch") || part.StartsWith("Cat_Ear");

        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.BeforeSceneLoad)]
        static void Watch()
        {
            SceneManager.sceneLoaded -= Find;
            SceneManager.sceneLoaded += Find;
        }

        static void Find(Scene scene, LoadSceneMode mode)
        {
            foreach (var root in scene.GetRootGameObjects())
                foreach (var t in root.GetComponentsInChildren<Transform>())
                    if (t.name == "Cat" && t.GetComponent<RoomCat>() == null)
                        t.gameObject.AddComponent<RoomCat>();
        }

        void Awake()
        {
            Transform skull = transform, muzzle = transform;
            foreach (var t in GetComponentsInChildren<Transform>())
            {
                if (t.name == "Cat_Skull")
                    skull = t;
                else if (t.name == "Cat_Muzzle")
                    muzzle = t;
            }
            alongNose = muzzle.position - skull.position;
            // It lies on the bed: what moves turns and swells about where it rests, straight up whatever way the cat lies.
            flank = Joint("Cat_Body Cat_Haunch");
            ears = new[] { Joint("Cat_Ear-1 Cat_EarIn-1"), Joint("Cat_Ear1 Cat_EarIn1") };
            twitchAt = Time.time + Random.Range(2f, 6f);
        }

        /// <summary>Hangs some parts under a new joint at the middle of their lower edge.</summary>
        Transform Joint(string names)
        {
            var parts = new System.Collections.Generic.List<Renderer>();
            foreach (var r in GetComponentsInChildren<Renderer>())
                if (System.Array.IndexOf(names.Split(' '), r.name) >= 0)
                    parts.Add(r);
            if (parts.Count == 0)
                return null;
            var box = parts[0].bounds;
            foreach (var r in parts)
                box.Encapsulate(r.bounds);
            var joint = new GameObject("Joint").transform;
            joint.position = new Vector3(box.center.x, box.min.y, box.center.z);
            joint.SetParent(transform, true);
            joint.rotation = Quaternion.identity;
            foreach (var r in parts)
                r.transform.SetParent(joint, true);
            return joint;
        }

        /// <summary>A stroke: an ear answers, and Mandu purrs.</summary>
        public void Pet()
        {
            Sfx.Stop(Sfx.Purr);
            Sfx.Play(Sfx.Purr, 0.8f);
            purrUntil = Time.time + Purring;
            twitchAt = Time.time + 0.15f;
        }

        void Update()
        {
            bool purrs = Time.time < purrUntil;
            depth = Mathf.MoveTowards(depth, purrs ? 1.6f : 1f, Time.deltaTime * 0.8f);
            breath = (breath + Time.deltaTime / (purrs ? Breath * 0.75f : Breath)) % 1f;
            if (flank != null)
            {
                // In, out a little slower, and a rest before the next one.
                float air = breath < 0.4f ? Mathf.SmoothStep(0f, 1f, breath / 0.4f) : Mathf.SmoothStep(1f, 0f, (breath - 0.4f) / 0.45f);
                flank.localScale = new Vector3(1f + 0.012f * depth * air, 1f + 0.05f * depth * air, 1f + 0.012f * depth * air);
            }
            if (twitch >= 1f && Time.time >= twitchAt)
            {
                twitch = 0f;
                twitching = Random.Range(0, ears.Length);
                twitchAt = Time.time + Random.Range(6f, 15f);
            }
            if (twitch < 1f && ears[twitching] != null)
            {
                // Two quick flicks.
                twitch = Mathf.Min(1f, twitch + Time.deltaTime / 0.42f);
                float angle = 16f * Mathf.Abs(Mathf.Sin(twitch * 2f * Mathf.PI)) * (1f - 0.4f * twitch);
                ears[twitching].rotation = Quaternion.AngleAxis(twitching == 0 ? angle : -angle, alongNose);
            }
        }
    }
}
