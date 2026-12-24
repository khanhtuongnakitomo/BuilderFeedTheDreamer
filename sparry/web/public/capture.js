// Microphone → 50 ms frames of 16 kHz PCM16, plus the loudness of the last 20 ms.
class Capture extends AudioWorkletProcessor {
  constructor() { super(); this.buf = new Int16Array(800); this.n = 0; this.sum = 0; }
  process([input]) {
    const ch = input[0];
    if (!ch) return true;
    for (const x of ch) {
      const v = Math.max(-1, Math.min(1, x));
      this.buf[this.n++] = v * 32767;
      if (this.n > 480) this.sum += v * v;
      if (this.n === 800) {
        const pcm = this.buf.buffer;
        this.port.postMessage({ pcm, rms: Math.sqrt(this.sum / 320) }, [pcm]);
        this.buf = new Int16Array(800); this.n = 0; this.sum = 0;
      }
    }
    return true;
  }
}
registerProcessor("capture", Capture);
