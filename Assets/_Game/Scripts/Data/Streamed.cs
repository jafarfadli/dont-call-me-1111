using System;
using UnityEngine;
using UnityEngine.Networking;

namespace DontCallMe.Data
{
    /// <summary>
    /// Files that stay out of the first download: the voices and the newspaper prints are most of the game's
    /// size and a day needs only a few of them. They lie in StreamingAssets, next to the build, and are fetched
    /// from the web page's server (or read from disk on the desktop) when they are about to be needed.
    /// </summary>
    public static class Streamed
    {
        /// <summary>A lost connection is tried again after these pauses (seconds) before the file is given up.</summary>
        static readonly float[] Pauses = { 0.5f, 1.5f, 4f };
        /// <summary>
        /// A connection is lost when nothing more arrives for so long (seconds). Until the first bytes the wait
        /// is longer: a server that does not tell a file's size gives no sign of them before the end.
        /// </summary>
        const float Quiet = 15f, QuietAtFirst = 40f;

        /// <summary>Fetches a file; <paramref name="done"/> gets its bytes, or null when it could not be had.</summary>
        public static void Bytes(string path, Action<byte[]> done) =>
            Fetch(path, UnityWebRequest.Get, r => r.downloadHandler.data, done);

        /// <summary>Fetches a picture with mip levels, ready to lie on something in the room; null when it could not be had.</summary>
        public static void Picture(string path, Action<Texture2D> done)
        {
            var form = DownloadedTextureParams.Default;
            form.readable = false;
            form.mipmapChain = true;
            Fetch(path, url => UnityWebRequestTexture.GetTexture(url, form), DownloadHandlerTexture.GetContent, done);
        }

        static async void Fetch<T>(string path, Func<string, UnityWebRequest> ask, Func<UnityWebRequest, T> read, Action<T> done) where T : class
        {
            T result = null;
            string error = "";
            for (int attempt = 0; attempt <= Pauses.Length && result == null; attempt++)
            {
                try
                {
                    if (attempt > 0)
                        await Awaitable.WaitForSecondsAsync(Pauses[attempt - 1]);
                    using (var request = ask(Url(path)))
                    {
                        await Sent(request);
                        if (request.result == UnityWebRequest.Result.Success)
                            result = read(request);
                        else
                            error = request.error;
                    }
                }
                catch (OperationCanceledException)
                {
                    // Play mode ended.
                    return;
                }
                catch (Exception e)
                {
                    error = e.Message;
                }
            }
            if (result == null)
                Debug.LogWarning($"[Streamed] {path}: {error}");
            done(result);
        }

        /// <summary>Until the request is answered, or given up because nothing arrives any more.</summary>
        static async Awaitable Sent(UnityWebRequest request)
        {
            var sending = request.SendWebRequest();
            ulong arrived = 0;
            float quiet = 0f;
            while (!sending.isDone)
            {
                await Awaitable.NextFrameAsync();
                if (request.downloadedBytes != arrived)
                {
                    arrived = request.downloadedBytes;
                    quiet = 0f;
                    continue;
                }
                // A tab that was in the background comes back with one long frame: that was not the connection.
                quiet += Mathf.Min(Time.unscaledDeltaTime, 0.25f);
                if (quiet > (arrived > 0 ? Quiet : QuietAtFirst))
                {
                    request.Abort();
                    return;
                }
            }
        }

        /// <summary>In a browser StreamingAssets is already an address; on a desktop it is a folder.</summary>
        static string Url(string path)
        {
            string full = Application.streamingAssetsPath + "/" + path;
            return full.Contains("://") ? full : new Uri(full).AbsoluteUri;
        }
    }
}
