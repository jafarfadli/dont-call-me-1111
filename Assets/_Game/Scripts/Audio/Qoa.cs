namespace DontCallMe.Audio
{
    /// <summary>
    /// Decodes QOA, the "Quite OK Audio" format (qoaformat.org): a fifth of the size of plain PCM, close enough
    /// to it for a voice on a phone line, and simple enough to decode a whole line in a few milliseconds in a
    /// browser. Every line in a voice pack is one .qoa file. The encoder is QoaEncoder, in the editor.
    /// </summary>
    public static class Qoa
    {
        /// <summary>"qoaf" and the number of samples.</summary>
        public const int HeaderSize = 8;
        public const int SliceLength = 20;
        public const int SlicesPerFrame = 256;
        public const int FrameLength = SlicesPerFrame * SliceLength;
        /// <summary>A mono frame's header and predictor state, before its slices.</summary>
        public const int FrameHeadSize = 8 + 16;

        /// <summary>What a 3-bit residual stands for at each of the 16 scale factors (three quarters, two and a half, four and a half, seven).</summary>
        public static readonly int[] Dequant =
        {
            1, -1, 3, -3, 5, -5, 7, -7,
            5, -5, 18, -18, 32, -32, 49, -49,
            16, -16, 53, -53, 95, -95, 147, -147,
            34, -34, 113, -113, 203, -203, 315, -315,
            63, -63, 210, -210, 378, -378, 588, -588,
            104, -104, 345, -345, 621, -621, 966, -966,
            158, -158, 528, -528, 950, -950, 1477, -1477,
            228, -228, 760, -760, 1368, -1368, 2128, -2128,
            316, -316, 1053, -1053, 1895, -1895, 2947, -2947,
            422, -422, 1405, -1405, 2529, -2529, 3934, -3934,
            548, -548, 1828, -1828, 3290, -3290, 5117, -5117,
            696, -696, 2320, -2320, 4176, -4176, 6496, -6496,
            868, -868, 2893, -2893, 5207, -5207, 8099, -8099,
            1064, -1064, 3548, -3548, 6386, -6386, 9933, -9933,
            1286, -1286, 4288, -4288, 7718, -7718, 12005, -12005,
            1536, -1536, 5120, -5120, 9216, -9216, 14336, -14336,
        };

        /// <summary>The samples (-1 to 1) of the mono .qoa file that starts at <paramref name="start"/>, or null when it is not one.</summary>
        public static float[] Decode(byte[] data, int start, int size, out int rate)
        {
            rate = 0;
            int end = start + size;
            if (data == null || start < 0 || size < HeaderSize || end > data.Length ||
                data[start] != 'q' || data[start + 1] != 'o' || data[start + 2] != 'a' || data[start + 3] != 'f')
                return null;
            var samples = new float[(int)Read(data, start + 4, 4)];
            int p = start + HeaderSize, at = 0;
            while (at < samples.Length)
            {
                if (p + FrameHeadSize > end || data[p] != 1)
                    return null;
                rate = (int)Read(data, p + 1, 3);
                int count = (int)Read(data, p + 4, 2);
                p += 8;
                // The predictor: the last four samples and a weight for each.
                int h0 = Short(data, p), h1 = Short(data, p + 2), h2 = Short(data, p + 4), h3 = Short(data, p + 6);
                int w0 = Short(data, p + 8), w1 = Short(data, p + 10), w2 = Short(data, p + 12), w3 = Short(data, p + 14);
                p += 16;
                int slices = (count + SliceLength - 1) / SliceLength;
                if (count == 0 || at + count > samples.Length || p + slices * 8 > end)
                    return null;
                for (int s = 0; s < slices; s++, p += 8)
                {
                    ulong slice = Read(data, p, 8);
                    int scale = (int)(slice >> 60) * 8;
                    int n = System.Math.Min(SliceLength, count - s * SliceLength);
                    for (int i = 0, shift = 57; i < n; i++, shift -= 3)
                    {
                        int residual = Dequant[scale + (int)((slice >> shift) & 7)];
                        int sample = ((w0 * h0 + w1 * h1 + w2 * h2 + w3 * h3) >> 13) + residual;
                        sample = sample < -32768 ? -32768 : sample > 32767 ? 32767 : sample;
                        samples[at++] = sample * (1f / 32768f);
                        int delta = residual >> 4;
                        w0 += h0 < 0 ? -delta : delta;
                        w1 += h1 < 0 ? -delta : delta;
                        w2 += h2 < 0 ? -delta : delta;
                        w3 += h3 < 0 ? -delta : delta;
                        h0 = h1;
                        h1 = h2;
                        h2 = h3;
                        h3 = sample;
                    }
                }
            }
            return samples;
        }

        /// <summary>A big-endian number of up to eight bytes.</summary>
        static ulong Read(byte[] data, int at, int bytes)
        {
            ulong v = 0;
            for (int i = 0; i < bytes; i++)
                v = v << 8 | data[at + i];
            return v;
        }

        static int Short(byte[] data, int at) => (short)(data[at] << 8 | data[at + 1]);
    }
}
