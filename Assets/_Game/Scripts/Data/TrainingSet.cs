using System;
using System.Collections.Generic;
using UnityEngine;

namespace DontCallMe.Data
{
    /// <summary>
    /// The calls of a Training session, in order. A slot with a twin plays one of its two calls at random
    /// each run (a call that is a scam one time and real the next), so a second run is not a repeat.
    /// Kept in Resources as "TrainingSet" (English) and "TrainingSet_ko" (Korean); written by
    /// Tools → Don't Call Me → Content → Build Training Calls.
    /// </summary>
    [CreateAssetMenu(menuName = "Don't Call Me/Training Set")]
    public class TrainingSet : ScriptableObject
    {
        public const string ResourceName = "TrainingSet";

        public List<TrainingSlot> slots = new List<TrainingSlot>();

        /// <summary>The set in the current language (English when there is no Korean one).</summary>
        public static TrainingSet Load() =>
            (Loc.Ko ? Resources.Load<TrainingSet>(ResourceName + "_ko") : null) ?? Resources.Load<TrainingSet>(ResourceName);

        /// <summary>This run's calls: each slot's call, or one of its two at random.</summary>
        public List<ConversationData> Pick(System.Random random)
        {
            var calls = new List<ConversationData>();
            foreach (var slot in slots)
            {
                if (slot == null || slot.call == null)
                    continue;
                calls.Add(slot.twin != null && random.Next(2) == 1 ? slot.twin : slot.call);
            }
            return calls;
        }
    }

    [Serializable]
    public class TrainingSlot
    {
        public ConversationData call;
        [Tooltip("Optional: the same call's other truth; each run plays one of the two.")]
        public ConversationData twin;
    }
}
