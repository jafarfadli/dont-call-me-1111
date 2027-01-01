using System.Collections.Generic;
using UnityEngine;

namespace DontCallMe.Story
{
    /// <summary>
    /// What chapter 4 brought to the stage: the lane before the Hanil Building, at dusk and at night with a van in it, and the
    /// office on its fourth floor, at work and cleared out.
    /// </summary>
    public partial class StoryStage
    {
        [SerializeField] GameObject floor;
        [SerializeField] GameObject lane;

        /// <summary>How the van pulls away, in metres per second and second, and how far it goes before nobody can see it any more.</summary>
        const float VanPull = 1.25f, VanGone = 5f;

        readonly List<(Transform t, Quaternion still, Vector3 at)> callers = new List<(Transform, Quaternion, Vector3)>();
        float callersTime;
        Transform van;
        Vector3 vanHome;
        float vanTime = -1f;

        /// <summary>Beside his seat in the bus, holding on to the rail.</summary>
        public Vector3 InTheAisle => new Vector3(Mark("eye_bus").x + 0.98f, 0f, 0.14f);

        /// <summary>Before the restaurant, on the kerb.</summary>
        public Vector3 BeforeThePasta => new Vector3(Mark("pasta_str").x + 0.1f, 0f, -2.75f);

        /// <summary>The van's number plate, and where one stoops to read it.</summary>
        public Vector3 VanPlate => Mark("van_str") + new Vector3(-1.48f, -0.86f, 0.07f);
        public Vector3 BeforeThePlate => VanPlate + new Vector3(-1.05f, 0.62f, -0.2f);

        /// <summary>In the next booth, beside the chair that turns round.</summary>
        public Vector3 BesideCha => new Vector3(0.35f, 1.5f, -2.35f);

        /// <summary>Before whoever stands between the empty booths.</summary>
        public Vector3 BeforeRyu => new Vector3(2.05f, 1.55f, -0.75f);

        bool OnTheFloor => Place is StoryPlace.Floor or StoryPlace.FloorEmpty or StoryPlace.FloorYear;

        void PrepareFloor()
        {
            foreach (char key in "abc")
                if (Find("Caller_" + key) is Transform t)
                    callers.Add((t, t.rotation, t.position));
            van = Find("NIGHT_Van");
            if (van != null)
                vanHome = van.position;
        }

        void ResetFloor()
        {
            vanTime = -1f;
            if (van != null)
                van.position = vanHome;
            foreach (string prop in new[] { "PROP_VoiceStick", "PROP_NameList", "PROP_OwnFile" })
                Find(prop)?.gameObject.SetActive(true);
        }

        /// <summary>The van pulls away towards the far end of the lane. Nobody may look when it gets there: that end is painted.</summary>
        public void DriveVan() => vanTime = 0f;

        /// <summary>It has been gone for an hour.</summary>
        public void HideVan()
        {
            vanTime = -1f;
            van?.gameObject.SetActive(false);
        }

        void TickFloor(float dt)
        {
            if (vanTime >= 0f && van != null)
            {
                vanTime += dt;
                float way = 0.5f * VanPull * vanTime * vanTime;
                van.position = vanHome + Vector3.right * way;
                if (way > VanGone)
                {
                    van.gameObject.SetActive(false);
                    vanTime = -1f;
                }
            }
            if (Place != StoryPlace.Floor || Frozen)
                return;
            // They talk: a nod for whoever is on the other end, a little to and fro on a chair that turns.
            callersTime += dt;
            for (int i = 0; i < callers.Count; i++)
            {
                var (t, still, at) = callers[i];
                float turn = (Mathf.PerlinNoise(callersTime * 0.18f, 1.7f + i * 5f) - 0.5f) * 15f;
                float nod = Mathf.Max(0f, Mathf.Sin(callersTime * (1.5f + i * 0.2f) + i * 2.1f)) * Mathf.PerlinNoise(callersTime * 0.5f, 8f + i) * 1.6f;
                t.SetPositionAndRotation(at, Quaternion.Euler(0f, turn, 0f) * still * Quaternion.AngleAxis(nod, Quaternion.Inverse(still) * Vector3.right));
            }
        }
    }
}
