using DontCallMe.UI;
using UnityEngine;
using UnityEngine.UIElements;

namespace DontCallMe.Story
{
    /// <summary>
    /// Doyun's phone on the quilt beside him at night. Its screen shows the chat as it is on the phone in his hand,
    /// drawn again after each message. While he holds the phone up (Tab) it is gone from the quilt.
    /// </summary>
    public class NightPhone : MonoBehaviour
    {
        /// <summary>The picture's pixels for each point of the phone's screen: it lies close to the eyes.</summary>
        const float Sharpness = 2f;
        /// <summary>Everything on it is this much larger than on the phone in his hand: it is farther away, and to be read.</summary>
        const float Closer = 1.35f;
        /// <summary>Below 1, or the white of a bubble is no whiter than the screen behind it.</summary>
        const float Glow = 0.88f;

        static readonly int BaseMap = Shader.PropertyToID("_BaseMap");
        static readonly int BaseColor = Shader.PropertyToID("_BaseColor");
        static readonly int EmissionMap = Shader.PropertyToID("_EmissionMap");
        static readonly int EmissionColor = Shader.PropertyToID("_EmissionColor");

        StoryStage stage;
        UIManager ui;
        PanelSettings panel;
        Renderer screen;
        RenderTexture picture;
        int asked;

        /// <summary>The set's NIGHT_Phone, with its Phone_Screen and its lights under it.</summary>
        public static NightPhone On(StoryStage stage, UIManager ui)
        {
            var phone = stage.Find("NIGHT_Phone");
            var it = phone.TryGetComponent<NightPhone>(out var there) ? there : phone.gameObject.AddComponent<NightPhone>();
            if (it.ui != null)
                return it;
            it.stage = stage;
            it.ui = ui;
            it.panel = ui.GetComponent<UIDocument>().panelSettings;
            foreach (var r in phone.GetComponentsInChildren<Renderer>(true))
                if (r.name == "Phone_Screen")
                    it.screen = r;
            ui.PhoneView.UpChanged += it.InHand;
            it.InHand(ui.PhoneView.IsUp);
            return it;
        }

        void InHand(bool up)
        {
            // By day the set has put it away.
            if (stage.Place == StoryPlace.Night)
                gameObject.SetActive(!up);
        }

        /// <summary>Shows a chat with everything written in it so far.</summary>
        public void Show(string chatId)
        {
            int mine = ++asked;
            var chat = ui.PhoneView.App<ChatsApp>().Picture(chatId);
            int width = Mathf.RoundToInt(PhoneController.ScreenWidth / Closer), height = Mathf.RoundToInt(PhoneController.ScreenHeight / Closer);
            ViewPicture.Draw(chat, width, height, Sharpness * Closer, panel, drawn =>
            {
                // Another message came in while this one was drawn, or the chapter is over.
                if (this == null || mine != asked)
                    return;
                if (picture == null)
                    picture = new RenderTexture(drawn.width, drawn.height, 0, RenderTextureFormat.ARGB32)
                    {
                        useMipMap = true, autoGenerateMips = true, filterMode = FilterMode.Trilinear, anisoLevel = 8,
                    };
                Graphics.Blit(drawn, picture);
                var block = new MaterialPropertyBlock();
                screen.GetPropertyBlock(block);
                block.SetTexture(BaseMap, picture);
                // Its own light and nothing of the room's: the picture is the colour it is on the phone in his hand.
                block.SetColor(BaseColor, Color.black);
                block.SetTexture(EmissionMap, picture);
                block.SetColor(EmissionColor, Color.white * Glow);
                screen.SetPropertyBlock(block);
            });
        }

        void OnDestroy()
        {
            if (ui != null && ui.PhoneView != null)
                ui.PhoneView.UpChanged -= InHand;
            if (picture != null)
                picture.Release();
            Destroy(picture);
        }
    }
}
