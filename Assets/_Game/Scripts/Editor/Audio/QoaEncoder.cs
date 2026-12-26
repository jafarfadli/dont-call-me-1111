using System;
using DontCallMe.Audio;

namespace DontCallMe.Editor.Audio
{
    /// <summary>
    /// Writes mono QOA files (qoaformat.org, the format <see cref="Qoa"/> reads): every slice of 20 samples is
    /// tried at all 16 scale factors and keeps the one closest to the sound. `ffmpeg` can play the result.
    /// </summary>
    public static class QoaEncoder
    {
        static readonly int[] Reciprocal = { 65536, 9363, 3121, 1457, 781, 475, 311, 216, 156, 117, 90, 71, 57, 47, 39, 32 };

        /// <summary>The 3-bit code of a scaled residual from -8 to 8.</summary>
        static readonly int[] Quant = { 7, 7, 7, 5, 5, 3, 3, 1, 0, 0, 2, 2, 4, 4, 6, 6, 6 };

        struct Predictor
        {
            public int h0, h1, h2, h3, w0, w1, w2, w3;

            public int Predict() => (w0 * h0 + w1 * h1 + w2 * h2 + w3 * h3) >> 13;

            public void Update(int sample, int residual)
            {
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

            /// <summary>Weights that have run away cost something, so a slice that would click later loses to one that would not.</summary>
            public long Penalty()
            {
                long p = ((long)w0 * w0 + (long)w1 * w1 + (long)w2 * w2 + (long)w3 * w3 >> 18) - 0x8ff;
                return p < 0 ? 0 : p * p;
            }
        }

        public static byte[] Encode(short[] samples, int rate)
        {
            int frames = (samples.Length + Qoa.FrameLength - 1) / Qoa.FrameLength;
            int slices = (samples.Length + Qoa.SliceLength - 1) / Qoa.SliceLength;
            var data = new byte[Qoa.HeaderSize + frames * Qoa.FrameHeadSize + slices * 8];
            int p = 0;
            Write(data, ref p, (ulong)'q' << 24 | (ulong)'o' << 16 | (ulong)'a' << 8 | 'f', 4);
            Write(data, ref p, (ulong)samples.Length, 4);
            var state = new Predictor { w2 = -(1 << 13), w3 = 1 << 14 };
            int lastScale = 0;
            for (int at = 0; at < samples.Length; at += Qoa.FrameLength)
            {
                int count = Math.Min(Qoa.FrameLength, samples.Length - at);
                int frameSlices = (count + Qoa.SliceLength - 1) / Qoa.SliceLength;
                Write(data, ref p, 1, 1);
                Write(data, ref p, (ulong)rate, 3);
                Write(data, ref p, (ulong)count, 2);
                Write(data, ref p, (ulong)(Qoa.FrameHeadSize + frameSlices * 8), 2);
                foreach (int v in new[] { state.h0, state.h1, state.h2, state.h3, state.w0, state.w1, state.w2, state.w3 })
                    Write(data, ref p, (ulong)(v & 0xffff), 2);
                for (int s = 0; s < count; s += Qoa.SliceLength)
                    Write(data, ref p, Slice(samples, at + s, Math.Min(Qoa.SliceLength, count - s), ref state, ref lastScale), 8);
            }
            return data;
        }

        static ulong Slice(short[] samples, int start, int length, ref Predictor state, ref int lastScale)
        {
            long best = long.MaxValue;
            ulong bestSlice = 0;
            var bestState = state;
            int bestScale = lastScale;
            for (int i = 0; i < 16; i++)
            {
                // Neighbouring slices tend to share a scale factor: starting with the last one ends the others early.
                int scale = (i + lastScale) & 15;
                var now = state;
                ulong slice = (ulong)scale;
                long error = 0;
                for (int n = 0; n < length && error < best; n++)
                {
                    int sample = samples[start + n];
                    int predicted = now.Predict();
                    int scaled = Divide(sample - predicted, scale);
                    int code = Quant[(scaled < -8 ? -8 : scaled > 8 ? 8 : scaled) + 8];
                    int residual = Qoa.Dequant[scale * 8 + code];
                    int heard = predicted + residual;
                    heard = heard < -32768 ? -32768 : heard > 32767 ? 32767 : heard;
                    long off = sample - heard;
                    error += off * off + now.Penalty();
                    now.Update(heard, residual);
                    slice = slice << 3 | (uint)code;
                }
                if (error >= best)
                    continue;
                best = error;
                bestSlice = slice << (Qoa.SliceLength - length) * 3;
                bestState = now;
                bestScale = scale;
            }
            state = bestState;
            lastScale = bestScale;
            return bestSlice;
        }

        /// <summary>Division by the scale factor, rounded away from zero.</summary>
        static int Divide(int v, int scale)
        {
            int n = (int)((long)v * Reciprocal[scale] + (1 << 15) >> 16);
            return n + Math.Sign(v) - Math.Sign(n);
        }

        static void Write(byte[] data, ref int p, ulong value, int bytes)
        {
            for (int i = bytes - 1; i >= 0; i--)
                data[p++] = (byte)(value >> i * 8);
        }
    }
}
