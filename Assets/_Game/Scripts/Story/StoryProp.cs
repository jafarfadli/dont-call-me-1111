using DontCallMe.Rendering;
using UnityEngine;

namespace DontCallMe.Story
{
    /// <summary>
    /// Something in the Story's rooms that is picked up at its moment (the envelope, Dad's watch): it wears
    /// the glowing outline while it can be taken, and a warm wash under the cursor, like the bedroom's things.
    /// </summary>
    public class StoryProp : MonoBehaviour
    {
        static readonly int HighlightId = Shader.PropertyToID("_Highlight");
        static readonly Color Glow = new Color(1f, 0.74f, 0.3f);

        [SerializeField] Collider hit;

        Renderer[] renderers;
        MaterialPropertyBlock block;

        void Awake()
        {
            if (hit != null)
                hit.enabled = false;
        }

        void OnDisable() => Highlights.Wear(this, false);

        /// <summary>Whether it can be taken now (outlined, and in the way of the cursor's ray).</summary>
        public void Offer(bool on)
        {
            if (hit != null)
                hit.enabled = on;
            Wash(on, false);
        }

        public void Wash(bool outline, bool hover)
        {
            Highlights.Wear(this, outline);
            renderers ??= GetComponentsInChildren<Renderer>(true);
            block ??= new MaterialPropertyBlock();
            var colour = Glow * (hover ? 0.22f : outline ? 0.07f + 0.05f * Mathf.Sin(Time.time * 3.4f) : 0f);
            colour.a = outline ? 1f : 0f;
            foreach (var r in renderers)
            {
                r.GetPropertyBlock(block);
                block.SetColor(HighlightId, colour);
                r.SetPropertyBlock(block);
            }
        }

        /// <summary>The middle of the thing, wherever its own origin lies.</summary>
        public Vector3 Middle => hit is BoxCollider box ? transform.TransformPoint(box.center) : transform.position;

        public bool Under(Ray ray) => hit != null && hit.enabled && hit.Raycast(ray, out _, 20f);
    }
}
