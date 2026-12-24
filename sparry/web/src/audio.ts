/** Microphone capture and Sparry's voice, both running at once. */

export class Mic {
  private constructor(private ctx: AudioContext, private stream: MediaStream) {}

  static async open(onFrame: (pcm: ArrayBuffer, rms: number) => void): Promise<Mic> {
    const stream = await navigator.mediaDevices.getUserMedia({
      audio: { echoCancellation: true, noiseSuppression: true, autoGainControl: true, channelCount: 1 },
    });
    const ctx = new AudioContext({ sampleRate: 16000 });
    await ctx.audioWorklet.addModule("/capture.js");
    const node = new AudioWorkletNode(ctx, "capture", { numberOfOutputs: 0 });
    node.port.onmessage = (e) => onFrame(e.data.pcm, e.data.rms);
    ctx.createMediaStreamSource(stream).connect(node);
    return new Mic(ctx, stream);
  }

  close() {
    this.stream.getTracks().forEach((t) => t.stop());
    void this.ctx.close();
  }
}

type Clip = { epoch: number; startAt: number; endAt: number; complete: boolean; started: boolean };
type Report = (msg: { type: "played"; utt?: number; event: string; ms?: number }) => void;

export class Player {
  private ctx = new AudioContext({ sampleRate: 24000 });
  private gain = this.ctx.createGain();
  private clips = new Map<number, Clip>();
  private sources = new Set<AudioBufferSourceNode>();
  private freeAt = 0;
  private timer: number;
  private loud = 0;
  private loudSince = 0;
  private quiet = 0;
  private floor = 0.004;
  private held: "no" | "ducked" | "paused" = "no";
  epoch = 0;

  constructor(private report: Report, private onSpeaking: (on: boolean) => void) {
    this.gain.connect(this.ctx.destination);
    this.timer = window.setInterval(() => this.check(), 20);
  }

  resume() { return this.ctx.resume(); }
  get speaking() { return this.clips.size > 0; }

  begin(utt: number, epoch: number) {
    if (epoch < this.epoch || this.clips.has(utt)) return;
    this.clips.set(utt, { epoch, startAt: -1, endAt: -1, complete: false, started: false });
    this.onSpeaking(true);
  }

  push(data: ArrayBuffer) {
    const [utt, epoch] = new Uint32Array(data, 0, 2);
    const clip = this.clips.get(utt);
    if (epoch < this.epoch || !clip) return; // late audio from a cancelled reply
    const pcm = new Int16Array(data, 8);
    const buf = this.ctx.createBuffer(1, pcm.length, 24000);
    const out = buf.getChannelData(0);
    for (let i = 0; i < pcm.length; i++) out[i] = pcm[i] / 32768;
    const src = this.ctx.createBufferSource();
    src.buffer = buf;
    src.connect(this.gain);
    const at = Math.max(this.ctx.currentTime + 0.02, this.freeAt);
    src.start(at);
    this.sources.add(src);
    src.onended = () => this.sources.delete(src);
    if (clip.startAt < 0) clip.startAt = at;
    clip.endAt = this.freeAt = at + buf.duration;
  }

  /** The server has sent everything for this utterance. */
  complete(utt: number, text: string) {
    const clip = this.clips.get(utt);
    if (!clip) return;
    clip.complete = true;
    if (clip.endAt < 0) { // no voice available: leave time to read
      clip.startAt = this.ctx.currentTime;
      clip.endAt = clip.startAt + Math.min(8, 0.8 + text.length * 0.045);
    }
  }

  stop(epoch: number) {
    this.epoch = Math.max(this.epoch, epoch);
    const now = this.ctx.currentTime;
    for (const [utt, c] of this.clips) {
      if (c.startAt >= 0) this.report({ type: "played", utt, event: "stopped", ms: Math.round(Math.max(0, now - c.startAt) * 1000) });
    }
    this.sources.forEach((s) => { s.onended = null; s.stop(); });
    this.sources.clear();
    this.clips.clear();
    this.freeAt = 0;
    this.release();
    this.onSpeaking(false);
  }

  /** Called for every mic frame. Quietens Sparry the moment the student makes a sound, before the server decides. */
  hear(rms: number) {
    const voice = rms > Math.max(0.012, this.floor * 3.5);
    if (!voice) this.floor = 0.95 * this.floor + 0.05 * Math.max(rms, 0.001);
    if (!this.speaking) { this.loud = 0; return; }
    // Each frame holds 50 ms of sound, so the student began up to 50 ms before it arrived.
    if (voice) { if (this.loud++ === 0) this.loudSince = performance.now() - 50; this.quiet = 0; } else { this.quiet++; if (this.quiet > 3) this.loud = 0; }
    if (this.loud === 2 && this.held === "no") {
      this.held = "ducked";
      this.gain.gain.setTargetAtTime(0.12, this.ctx.currentTime, 0.012);
      this.report({ type: "played", event: "ducked", ms: Math.round(performance.now() - this.loudSince) });
    } else if (this.loud === 6 && this.held === "ducked") {
      this.held = "paused";
      void this.ctx.suspend();
    }
    if (this.held !== "no" && this.quiet > 14) this.release(); // only a cough or a "dạ": carry on
  }

  private release() {
    this.held = "no";
    this.loud = this.quiet = 0;
    this.gain.gain.setTargetAtTime(1, this.ctx.currentTime, 0.03);
    if (this.ctx.state === "suspended") void this.ctx.resume();
  }

  private check() {
    const now = this.ctx.currentTime;
    for (const [utt, c] of this.clips) {
      if (!c.started && c.startAt >= 0 && now >= c.startAt) {
        c.started = true;
        this.report({ type: "played", utt, event: "first" });
      }
      if (c.complete && now >= c.endAt) {
        this.clips.delete(utt);
        this.report({ type: "played", utt, event: "end" });
        if (!this.clips.size) this.onSpeaking(false);
      }
    }
  }

  close() { clearInterval(this.timer); void this.ctx.close(); }
}
