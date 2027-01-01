using System.Collections.Generic;
using DontCallMe.Data;
using DontCallMe.Flow;
using UnityEngine;
using UnityEngine.SceneManagement;

namespace DontCallMe.Rendering
{
    /// <summary>
    /// What is written in a room, in the player's language: in Jiwoo's the papers on the cork board, the wall calendar,
    /// the timetable and the posters, the laptop's lock screen; in the Story's places the letter, the calendar, the
    /// boards at work, the notices on the bus, what hangs in the motel, the hospital, the station and the office on the fourth floor, the signs of its lane, and what lies in Ms. Seo's car. A scene holds these pictures in one language. In the other one the same
    /// pictures are fetched, once, and take their place; so does the calendar of a day on which Jiwoo has moved an
    /// appointment. They are drawn by Tools/ArtGen/tex_prints.py (room_prints) and tex_story.py (signs).
    /// </summary>
    public static class RoomPrints
    {
        const string Calendar = "T_Calendar", StorySigns = "T_St_Signs", MotelSigns = "T_St_Signs2", CarSigns = "T_St_CarSigns", StationSigns = "T_St_StationSigns",
            FloorSigns = "T_St_FlrSigns", StreetSigns = "T_St_StreetSigns",
            CentreSigns = "T_St_CtrSigns", CentreStreet = "T_St_CtrStreet", PastaSigns = "T_St_PasSigns", PastaLane = "T_St_PasLane", YearSigns = "T_St_FlrYear";
        /// <summary>The Story's.</summary>
        static readonly string[] AllSigns = { StorySigns, MotelSigns, CarSigns, StationSigns, FloorSigns, StreetSigns, CentreSigns, CentreStreet, PastaSigns, PastaLane, YearSigns };
        /// <summary>The pictures with words on them, and the language the scenes hold them in.</summary>
        static readonly Dictionary<string, Lang> Pictures = new Dictionary<string, Lang>
        {
            { "T_Notes_Atlas", Lang.En }, { "T_Labels_Atlas", Lang.En }, { "T_Posters_Atlas", Lang.En }, { Calendar, Lang.En },
            { StorySigns, Lang.Ko }, { MotelSigns, Lang.Ko }, { CarSigns, Lang.Ko }, { StationSigns, Lang.Ko },
            { FloorSigns, Lang.Ko }, { StreetSigns, Lang.Ko }, { CentreSigns, Lang.Ko }, { CentreStreet, Lang.Ko }, { PastaSigns, Lang.Ko }, { PastaLane, Lang.Ko },
            { YearSigns, Lang.Ko },
        };
        static readonly int BaseMap = Shader.PropertyToID("_BaseMap"), EmissionMap = Shader.PropertyToID("_EmissionMap");

        /// <summary>Every print asked for so far; null until it arrives.</summary>
        static readonly Dictionary<string, Texture2D> prints = new Dictionary<string, Texture2D>();
        /// <summary>The scene's materials and the copies that wear a print instead.</summary>
        static readonly Dictionary<Material, Material> copies = new Dictionary<Material, Material>();
        static readonly List<(Renderer part, Material[] own)> changed = new List<(Renderer, Material[])>();
        static readonly List<Material> worn = new List<Material>();
        static readonly List<GameObject> roots = new List<GameObject>();
        static readonly List<MeshRenderer> parts = new List<MeshRenderer>();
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
            // The Story's are as large as all of Jiwoo's together: they go when the Story is left.
            foreach (string signs in AllSigns)
                if (scene.name != SceneFlow.Story && prints.TryGetValue(signs + "_en", out var texture) && texture != null)
                {
                    Object.Destroy(texture);
                    prints.Remove(signs + "_en");
                }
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
            string print = picture + (picture == Calendar && appointmentMoved ? "_moved" : "") +
                           (Loc.Current == Pictures[picture] ? "" : Loc.Ko ? "_ko" : "_en");
            return print == picture ? null : print;
        }

        static void Show()
        {
            bool story = SceneManager.GetActiveScene().name == SceneFlow.Story;
            foreach (string picture in Pictures.Keys)
            {
                string print = PrintFor(picture);
                // Jiwoo's papers are asked for from the title on, to hang there when the room opens; the Story's in the Story.
                if (print == null || prints.ContainsKey(print) || System.Array.IndexOf(AllSigns, picture) >= 0 && !story)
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
            foreach (var part in Parts())
                Lay(part);
        }

        /// <summary>
        /// Everything in the scene, by way of the hierarchy: a search for objects of a type leaves out the pieces
        /// MergeStatics has made.
        /// </summary>
        static List<MeshRenderer> Parts()
        {
            parts.Clear();
            SceneManager.GetActiveScene().GetRootGameObjects(roots);
            foreach (var root in roots)
                parts.AddRange(root.GetComponentsInChildren<MeshRenderer>(true));
            roots.Clear();
            return parts;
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
                    // A sign that glows does so with its own picture.
                    if (copy.HasTexture(EmissionMap) && copy.GetTexture(EmissionMap) == copy.GetTexture(BaseMap))
                        copy.SetTexture(EmissionMap, print);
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
            var picture = material != null && material.HasTexture(BaseMap) ? material.GetTexture(BaseMap) : null;
            string print = picture != null && Pictures.ContainsKey(picture.name) ? PrintFor(picture.name) : null;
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
