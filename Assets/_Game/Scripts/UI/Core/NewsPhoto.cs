using System;
using System.Collections.Generic;
using DontCallMe.Data;
using UnityEngine;
using UnityEngine.UIElements;

namespace DontCallMe.UI
{
    /// <summary>
    /// The Seoul Daily's press photos, one for every case (Tools/ArtGen/news_photos.py draws them). They lie in
    /// StreamingAssets/Photos, and a day needs two at most: yesterday's on the desk and its own the next morning.
    /// </summary>
    public static class NewsPhoto
    {
        const int Kept = 2;
        /// <summary>A photo that takes longer than this (milliseconds) has the standing one in its place until it arrives.</summary>
        const long Patience = 1200;

        class Photo
        {
            public string name;
            public Texture2D picture;
            public Action<Texture2D> waiting;
        }

        static readonly List<Photo> photos = new List<Photo>();

        /// <summary>Fetches a photo ahead of its page.</summary>
        public static void Want(string name) => Get(name, null);

        /// <summary>A photo in its frame, there as soon as it has arrived. Without a name, or when it cannot be had, the paper's standing one.</summary>
        public static VisualElement View(string name, params string[] classes)
        {
            var frame = UIKit.Div(classes);
            bool filled = false;
            void Fill(Texture2D picture)
            {
                filled = true;
                UIKit.SetImage(frame, picture != null ? picture : UISkin.Tex("news_photo"));
            }
            Get(name, Fill);
            if (!filled)
                frame.schedule.Execute(() =>
                {
                    if (!filled)
                        Fill(null);
                }).ExecuteLater(Patience);
            return frame;
        }

        static void Get(string name, Action<Texture2D> done)
        {
            if (string.IsNullOrEmpty(name))
            {
                done?.Invoke(null);
                return;
            }
            var photo = photos.Find(p => p.name == name);
            if (photo != null && photo.waiting == null && photo.picture != null)
            {
                // Used again: the last to go.
                photos.Remove(photo);
                photos.Add(photo);
                done?.Invoke(photo.picture);
                return;
            }
            if (photo != null && photo.waiting != null)
            {
                photo.waiting += done;
                return;
            }
            photos.Remove(photo);
            photo = new Photo { name = name, waiting = done ?? (_ => { }) };
            photos.Add(photo);
            Streamed.Picture($"Photos/{name}.png", picture =>
            {
                var waiting = photo.waiting;
                photo.waiting = null;
                photo.picture = picture;
                if (picture == null)
                    photos.Remove(photo);
                else
                {
                    picture.wrapMode = TextureWrapMode.Clamp;
                    picture.filterMode = FilterMode.Trilinear;
                }
                // The page of the one used longest ago is long gone.
                while (photos.Count > Kept && photos[0].waiting == null)
                {
                    UnityEngine.Object.Destroy(photos[0].picture);
                    photos.RemoveAt(0);
                }
                waiting?.Invoke(picture);
            });
        }
    }
}
