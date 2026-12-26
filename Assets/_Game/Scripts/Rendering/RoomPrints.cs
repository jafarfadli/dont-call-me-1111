using System.Collections.Generic;
using DontCallMe.Data;
using UnityEngine;
using UnityEngine.SceneManagement;

namespace DontCallMe.Rendering
{
    /// <summary>
    /// What is written in the room, in the player's language: the papers on the cork board, the wall calendar, the
    /// timetable and the posters, the laptop's lock screen. The scenes hold these pictures in English. In Korean the
    /// same pictures in Korean are fetched, once, and take their place in every scene; so does the calendar of a day on
    /// which Jiwoo has moved an appointment. They are drawn by Tools/ArtGen/tex_prints.py (room_prints).
    /// </summary>
    public static class RoomPrints
    {
        const string Calendar = "T_Calendar";
        static readonly string[] Pictures = { "T_Notes_Atlas", "T_Labels_Atlas", "T_Posters_Atlas", Calendar };
        static readonly int BaseMap = Shader.PropertyToID("_BaseMap");

        /// <summary>Every print asked for so far; null until it arrives.</summary>
        static readonly Dictionary<string, Texture2D> prints = new Dictionary<string, Texture2D>();
        /// <summary>The scene's materials and the copies that wear a print instead.</summary>
        static readonly Dictionary<Material, Material> copies = new Dictionary<Material, Material>();
        static readonly List<(Renderer part, Material[] own)> changed = new List<(Renderer, Material[])>();
        static readonly List<Material> worn = new List<Material>();
        static readonly List<GameObject> roots = new List<GameObject>();
        static bool appointmentMoved;

        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.BeforeSceneLoad)]
        static void Watch()
        {
            SceneManager.sceneLoaded -= NewScene;
            SceneManager.sceneLoaded += NewScene;
            Loc.Changed -= Show;
            Loc.Changed += Show;
        }

        static void NewScene(Scene scene, LoadSceneMode mode)
        {
            appointmentMoved = false;
            Show();
        }

        /// <summary>The wall calendar like its close-up: with the appointment where it was, or moved.</summary>
        public static void ShowCalendar(Texture closeUp)
        {
            bool moved = closeUp != null && closeUp.name.Contains("_moved");
            if (moved == appointmentMoved)
                return;
            appointmentMoved = moved;
            Show();
        }

        /// <summary>The print that takes a picture's place now, or null when the scene's own is right.</summary>
        static string PrintFor(string picture)
        {
            string print = picture + (picture == Calendar && appointmentMoved ? "_moved" : "") + (Loc.Ko ? "_ko" : "");
            return print == picture ? null : print;
        }

        static void Show()
        {
            foreach (string picture in Pictures)
            {
                string print = PrintFor(picture);
                if (print == null || prints.ContainsKey(print))
                    continue;
                prints[print] = null;
                Streamed.Picture($"Room/{print}.jpg", texture =>
                {
                    if (texture == null)
                    {
                        // No connection: ask again in the next scene.
                        prints.Remove(print);
                        return;
                    }
                    texture.name = print;
                    texture.wrapMode = TextureWrapMode.Clamp;
                    texture.filterMode = FilterMode.Trilinear;
                    texture.anisoLevel = 4;
                    prints[print] = texture;
                    Lay();
                });
            }
            Lay();
        }

        /// <summary>Puts the prints that have arrived on everything in the scene that wears one of the pictures.</summary>
        static void Lay()
        {
            TakeOff();
            // By way of the hierarchy: a search for objects of a type leaves out the pieces MergeStatics has made.
            SceneManager.GetActiveScene().GetRootGameObjects(roots);
            foreach (var root in roots)
                foreach (var part in root.GetComponentsInChildren<MeshRenderer>(true))
                    Lay(part);
            roots.Clear();
        }

        static void Lay(Renderer part)
        {
            part.GetSharedMaterials(worn);
            Material[] own = null;
            for (int i = 0; i < worn.Count; i++)
            {
                var print = PrintOf(worn[i]);
                if (print == null)
                    continue;
                own ??= worn.ToArray();
                if (!copies.TryGetValue(own[i], out var copy))
                {
                    copy = new Material(own[i]) { name = print.name, hideFlags = HideFlags.DontSave };
                    copy.SetTexture(BaseMap, print);
                    copies[own[i]] = copy;
                }
                worn[i] = copy;
            }
            if (own != null)
            {
                changed.Add((part, own));
                part.SetSharedMaterials(worn);
            }
        }

        static Texture2D PrintOf(Material material)
        {
            if (material == null || !material.HasTexture(BaseMap))
                return null;
            var picture = material.GetTexture(BaseMap);
            if (picture == null || System.Array.IndexOf(Pictures, picture.name) < 0)
                return null;
            string print = PrintFor(picture.name);
            return print != null && prints.TryGetValue(print, out var texture) ? texture : null;
        }

        static void TakeOff()
        {
            foreach (var (part, own) in changed)
                if (part != null)
                    part.sharedMaterials = own;
            changed.Clear();
            foreach (var copy in copies.Values)
                Object.Destroy(copy);
            copies.Clear();
        }
    }
}
