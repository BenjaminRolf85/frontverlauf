/**
 * Eigene Geraeusche des Introfilms, die die Audio-Engine des Spiels nicht hat: Buchseite, Kreide, Fahnentuch, Wind,
 * Grillen, Schlagbaum, Donner, das Brausen des Sturzes, der Einschlag, Servos, Motoren, die Schlaege der Comicfelder
 * und der Titelschlag. Alles aus Rauschen und Oszillatoren, deterministisch (eigene Zufallsfolge). Wird nur beim
 * Rechnen der Tonspur in der Entwicklung benutzt (filmScore.ts); im Spiel steckt der Ton im Video.
 * The intro film's own sounds which the game's audio engine does not have: book page, chalk, flag cloth, wind,
 * crickets, barrier, thunder, the roar of the fall, the impact, servos, engines, the hits of the comic panels and the
 * title hit. All from noise and oscillators, deterministic (own random sequence). Only used when the soundtrack is
 * rendered in development (filmScore.ts); in the game the sound is part of the video.
 */

interface Env { a?: number; r?: number; curve?: 'lin' | 'exp' }
interface NoiseOpts extends Env { type?: BiquadFilterType; q?: number; to?: number }

export class FilmFx {
  private buf: AudioBuffer;

  constructor(private ctx: BaseAudioContext, private dest: AudioNode, private rnd: () => number) {
    // vier Sekunden weisses Rauschen, von allen Geraeuschen geteilt / four seconds of white noise shared by all sounds
    const n = Math.floor(ctx.sampleRate * 4);
    this.buf = ctx.createBuffer(1, n, ctx.sampleRate);
    const d = this.buf.getChannelData(0);
    for (let i = 0; i < n; i++) d[i] = rnd() * 2 - 1;
  }

  /** Huellkurve: Anstieg a, halten, Ausklang r bis t + dur / envelope: attack a, hold, release r until t + dur */
  private env(t: number, dur: number, vol: number, e: Env = {}): GainNode {
    const g = this.ctx.createGain();
    const a = Math.min(e.a ?? 0.005, dur * 0.5), r = Math.min(e.r ?? dur * 0.6, dur - a);
    g.gain.setValueAtTime(0.0001, t);
    g.gain.linearRampToValueAtTime(vol, t + a);
    g.gain.setValueAtTime(vol, t + dur - r);
    if (e.curve === 'lin') g.gain.linearRampToValueAtTime(0.0001, t + dur);
    else g.gain.exponentialRampToValueAtTime(0.0001, t + dur);
    g.connect(this.dest);
    return g;
  }

  /** Gefiltertes Rauschen; `to` zieht die Filterfrequenz bis zum Ende dorthin / filtered noise; `to` sweeps the filter frequency there */
  private noise(t: number, dur: number, vol: number, freq: number, o: NoiseOpts = {}): GainNode {
    const src = this.ctx.createBufferSource();
    src.buffer = this.buf; src.loop = true;
    const f = this.ctx.createBiquadFilter();
    f.type = o.type ?? 'lowpass'; f.Q.value = o.q ?? 0.7;
    f.frequency.setValueAtTime(freq, t);
    if (o.to) f.frequency.exponentialRampToValueAtTime(o.to, t + dur);
    const g = this.env(t, dur, vol, o);
    src.connect(f); f.connect(g);
    src.start(t, this.rnd() * 3); src.stop(t + dur + 0.05);
    return g;
  }

  private tone(t: number, dur: number, vol: number, freq: number, type: OscillatorType = 'sine', to?: number, e: Env = {}): GainNode {
    const o = this.ctx.createOscillator();
    o.type = type;
    o.frequency.setValueAtTime(freq, t);
    if (to) o.frequency.exponentialRampToValueAtTime(to, t + dur);
    const g = this.env(t, dur, vol, e);
    o.connect(g);
    o.start(t); o.stop(t + dur + 0.05);
    return g;
  }

  /** Lautstaerke eines Geraeuschs unregelmaessig zerhacken (Kreide, Tuch) / chop a sound's level irregularly (chalk, cloth) */
  private chop(g: GainNode, t: number, dur: number, rate: number, lo: number, hi: number) {
    const m = this.ctx.createGain();
    g.disconnect(); g.connect(m); m.connect(this.dest);
    let at = t;
    m.gain.setValueAtTime(lo, t);
    while (at < t + dur) {
      const step = (0.6 + this.rnd() * 0.8) / rate;
      m.gain.linearRampToValueAtTime(lo + (hi - lo) * this.rnd(), at + step * 0.5);
      m.gain.linearRampToValueAtTime(lo, at + step);
      at += step;
    }
  }

  /** Eine Buchseite schlaegt um / a book page turns */
  page(t: number, vol = 1) {
    this.noise(t, 0.42, 0.11 * vol, 1800, { type: 'bandpass', q: 0.8, to: 5200, a: 0.16, r: 0.2 });
    this.noise(t + 0.34, 0.16, 0.09 * vol, 3200, { type: 'bandpass', q: 1.2, a: 0.004 });
    this.tone(t + 0.36, 0.09, 0.06 * vol, 140, 'sine', 70);
  }

  /** Feder oder Kreide zieht eine Linie / a quill or chalk draws a line */
  chalk(t: number, dur: number, vol = 1, pitch = 3400) {
    this.chop(this.noise(t, dur, 0.16 * vol, pitch, { type: 'bandpass', q: 2.2, a: 0.03, r: 0.08, curve: 'lin' }), t, dur, 17, 0.25, 1);
    this.noise(t, dur, 0.03 * vol, 900, { type: 'bandpass', q: 1, a: 0.05, r: 0.1, curve: 'lin' });
  }

  /** Ein Finger wischt ueber die Kreide / a finger smears the chalk */
  smear(t: number, dur: number, vol = 1) {
    this.noise(t, dur, 0.12 * vol, 700, { type: 'bandpass', q: 0.9, to: 1500, a: dur * 0.3, r: dur * 0.5, curve: 'lin' });
  }

  /** Fahnentuch schlaegt im Wind / flag cloth snaps in the wind */
  flag(t: number, dur: number, vol = 1) {
    this.chop(this.noise(t, dur, 0.2 * vol, 520, { type: 'bandpass', q: 0.7, a: 0.25, r: 0.5, curve: 'lin' }), t, dur, 6, 0.15, 1);
    this.chop(this.noise(t, dur, 0.05 * vol, 2600, { type: 'bandpass', q: 1.4, a: 0.25, r: 0.5, curve: 'lin' }), t, dur, 6, 0, 1);
  }

  /** Wind: zwei Baender, die langsam atmen / wind: two bands breathing slowly */
  wind(t: number, dur: number, vol = 1, freq = 420) {
    const fade = Math.min(1.2, dur * 0.35);
    this.chop(this.noise(t, dur, 0.13 * vol, freq, { type: 'bandpass', q: 1.1, to: freq * 1.25, a: fade, r: fade, curve: 'lin' }), t, dur, 0.7, 0.45, 1);
    this.chop(this.noise(t, dur, 0.035 * vol, freq * 3.1, { type: 'bandpass', q: 3, a: fade, r: fade, curve: 'lin' }), t, dur, 0.45, 0.1, 1);
  }

  /** Regen / rain */
  rain(t: number, dur: number, vol = 1) {
    const fade = Math.min(0.8, dur * 0.3);
    this.noise(t, dur, 0.07 * vol, 3800, { type: 'highpass', a: fade, r: fade, curve: 'lin' });
    this.noise(t, dur, 0.06 * vol, 900, { type: 'lowpass', a: fade, r: fade, curve: 'lin' });
  }

  /** Grillen: kurze Triller / crickets: short trills */
  crickets(t: number, dur: number, vol = 1) {
    for (let at = t + 0.1; at < t + dur - 0.4; at += 0.42 + this.rnd() * 0.35) {
      const f = 4300 + this.rnd() * 500, v = (0.018 + this.rnd() * 0.014) * vol;
      for (let k = 0; k < 5; k++) this.tone(at + k * 0.034, 0.022, v, f, 'sine', undefined, { a: 0.004, r: 0.012 });
    }
  }

  /** Menge: gedaempftes Murmeln / a crowd: a muffled murmur */
  crowd(t: number, dur: number, vol = 1) {
    const fade = Math.min(1, dur * 0.3);
    this.chop(this.noise(t, dur, 0.12 * vol, 330, { type: 'bandpass', q: 1.6, a: fade, r: fade, curve: 'lin' }), t, dur, 3.2, 0.4, 1);
    this.chop(this.noise(t, dur, 0.06 * vol, 760, { type: 'bandpass', q: 2.4, a: fade, r: fade, curve: 'lin' }), t, dur, 4.1, 0.2, 1);
  }

  /** Der Schlagbaum faellt in die Gabel, die Kette springt / the barrier drops into its fork, the chain jumps */
  slam(t: number, vol = 1) {
    this.tone(t, 0.5, 0.75 * vol, 120, 'sine', 38, { a: 0.002 });
    this.noise(t, 0.16, 0.6 * vol, 1500, { a: 0.001 });
    for (const [f, v, d] of [[183, 0.22, 1.3], [437, 0.14, 1.0], [811, 0.09, 0.8], [1290, 0.06, 0.6], [2105, 0.035, 0.4]] as const)
      this.tone(t, d, v * vol, f * (0.995 + this.rnd() * 0.01), 'sine', undefined, { a: 0.002, r: d * 0.95 });
    for (let k = 0; k < 9; k++) {
      const at = t + 0.07 + k * 0.06 + this.rnd() * 0.03;
      this.noise(at, 0.035, 0.1 * vol * (1 - k / 11), 5200 + this.rnd() * 2600, { type: 'bandpass', q: 5, a: 0.001 });
    }
  }

  /** Donner: Knall und langes Rollen / thunder: a crack and a long roll */
  thunder(t: number, vol = 1) {
    this.noise(t, 0.3, 0.6 * vol, 5200, { type: 'lowpass', to: 600, a: 0.002 });
    this.chop(this.noise(t + 0.03, 3.2, 0.55 * vol, 240, { type: 'lowpass', to: 70, a: 0.03, r: 2.6 }), t, 3.2, 7, 0.45, 1);
    this.tone(t, 1.6, 0.4 * vol, 62, 'sine', 30, { a: 0.004 });
  }

  /** Brausen, das bis zum harten Ende anschwillt (Sturz des Schiffs) / a roar swelling to a hard end (the ship's fall) */
  roar(t: number, dur: number, vol = 1) {
    this.noise(t, dur, 0.34 * vol, 260, { type: 'bandpass', q: 0.8, to: 2600, a: dur - 0.02, r: 0.02, curve: 'lin' });
    this.noise(t, dur, 0.22 * vol, 90, { type: 'lowpass', to: 260, a: dur - 0.02, r: 0.02, curve: 'lin' });
    this.tone(t, dur, 0.1 * vol, 70, 'sawtooth', 310, { a: dur - 0.02, r: 0.02, curve: 'lin' });
  }

  /** Einschlag: tiefer Schlag, Druckwelle, Geroell / impact: a deep hit, the pressure wave, rubble */
  impact(t: number, vol = 1) {
    this.tone(t, 2.8, 1.0 * vol, 96, 'sine', 26, { a: 0.002, r: 2.6 });
    this.tone(t, 0.9, 0.5 * vol, 190, 'triangle', 40, { a: 0.002 });
    this.noise(t, 0.5, 0.9 * vol, 3200, { type: 'lowpass', to: 300, a: 0.001 });
    this.chop(this.noise(t + 0.05, 3.4, 0.5 * vol, 520, { type: 'lowpass', to: 90, a: 0.05, r: 3.0 }), t, 3.4, 9, 0.5, 1);
    this.noise(t + 0.35, 1.6, 0.16 * vol, 900, { type: 'bandpass', q: 0.6, to: 3800, a: 0.5, r: 1.0 });
    for (let k = 0; k < 14; k++) {
      const at = t + 0.5 + this.rnd() * 2.2;
      this.noise(at, 0.07, 0.08 * vol, 600 + this.rnd() * 1800, { type: 'bandpass', q: 3, a: 0.002 });
    }
  }

  /** Servo: kurzes Surren mit Tonhoehenbogen / servo: a short whirr with a pitch arc */
  servo(t: number, dur = 0.5, vol = 1, f = 320) {
    this.tone(t, dur, 0.05 * vol, f, 'sawtooth', f * 2.4, { a: 0.03, r: dur * 0.3 });
    this.tone(t, dur, 0.03 * vol, f * 2.01, 'square', f * 4.7, { a: 0.03, r: dur * 0.3 });
    this.noise(t, dur, 0.03 * vol, 3000, { type: 'bandpass', q: 6, to: 5200, a: 0.03, r: dur * 0.3 });
  }

  /** Summen: zwei verstimmte Toene, die schweben / a hum: two detuned tones that beat */
  hum(t: number, dur: number, vol = 1, f = 110, type: OscillatorType = 'sawtooth') {
    const fade = Math.min(1, dur * 0.35);
    const lp = this.ctx.createBiquadFilter();
    lp.type = 'lowpass'; lp.frequency.value = f * 5; lp.connect(this.dest);
    const keep = this.dest;
    this.dest = lp;
    this.tone(t, dur, 0.07 * vol, f, type, undefined, { a: fade, r: fade, curve: 'lin' });
    this.tone(t, dur, 0.07 * vol, f * 1.012, type, undefined, { a: fade, r: fade, curve: 'lin' });
    this.tone(t, dur, 0.04 * vol, f * 1.498, 'sine', undefined, { a: fade, r: fade, curve: 'lin' });
    this.dest = keep;
  }

  /** Ventil zischt / a valve hisses */
  hiss(t: number, dur = 0.6, vol = 1) {
    this.noise(t, dur, 0.14 * vol, 5200, { type: 'highpass', a: 0.02, r: dur * 0.8 });
  }

  /** Klinge: heller, langer Stahlklang / a blade: a bright, long ring of steel */
  blade(t: number, vol = 1) {
    this.noise(t, 0.3, 0.1 * vol, 2500, { type: 'bandpass', q: 3, to: 7500, a: 0.1, r: 0.15 });
    for (const [f, v] of [[2637, 0.06], [3951, 0.045], [5274, 0.03], [7040, 0.018]] as const)
      this.tone(t + 0.22, 1.3, v * vol, f, 'sine', undefined, { a: 0.004, r: 1.25 });
  }

  /** Eine Muenze klingt / a coin rings */
  coin(t: number, vol = 1) {
    for (const [f, v] of [[4186, 0.07], [6272, 0.04], [9100, 0.02]] as const) this.tone(t, 0.7, v * vol, f, 'sine', undefined, { a: 0.002, r: 0.68 });
  }

  /** Eine Spielfigur wird auf den Tisch gesetzt / a game piece is set on the table */
  tap(t: number, vol = 1) {
    this.tone(t, 0.09, 0.3 * vol, 260, 'sine', 150, { a: 0.001 });
    this.noise(t, 0.03, 0.12 * vol, 1800, { type: 'bandpass', q: 1.5, a: 0.001 });
  }

  /** Ferner Ton, hoch und rein (ein Kind, ein Stueck Kreide) / a far tone, high and pure (a child, a piece of chalk) */
  ping(t: number, dur: number, vol = 1, f = 880) {
    this.tone(t, dur, 0.06 * vol, f, 'sine', undefined, { a: 0.4, r: dur * 0.7 });
    this.tone(t, dur, 0.025 * vol, f * 2, 'sine', undefined, { a: 0.6, r: dur * 0.7 });
  }

  /** Schlag eines Comicfelds: Trommel und Zischen / the hit of a comic panel: a drum and a swish */
  hit(t: number, vol = 1, f = 118) {
    this.noise(t - 0.09, 0.1, 0.12 * vol, 900, { type: 'bandpass', q: 0.8, to: 4200, a: 0.085, r: 0.012, curve: 'lin' });
    this.tone(t, 0.42, 0.85 * vol, f, 'sine', f * 0.36, { a: 0.002 });
    this.noise(t, 0.09, 0.4 * vol, 2400, { a: 0.001 });
    this.noise(t, 0.3, 0.1 * vol, 5200, { type: 'highpass', a: 0.002 });
  }

  /** Motoren einer Kolonne: Brummen im Takt der Zylinder, Kettenrasseln / engines of a column: a rumble in the rhythm of the cylinders, track clatter */
  engines(t: number, dur: number, vol = 1) {
    const fade = Math.min(0.9, dur * 0.3);
    const lp = this.ctx.createBiquadFilter();
    lp.type = 'lowpass'; lp.frequency.value = 340; lp.connect(this.dest);
    const keep = this.dest;
    this.dest = lp;
    for (const f of [41, 61.5, 82.6]) this.chop(this.tone(t, dur, 0.2 * vol, f, 'sawtooth', f * 1.18, { a: fade, r: fade, curve: 'lin' }), t, dur, 13, 0.55, 1);
    this.dest = keep;
    this.chop(this.noise(t, dur, 0.1 * vol, 1700, { type: 'bandpass', q: 1.3, a: fade, r: fade, curve: 'lin' }), t, dur, 15, 0.1, 1);
    this.noise(t, dur, 0.1 * vol, 150, { type: 'lowpass', a: fade, r: fade, curve: 'lin' });
  }

  /** Titelschlag: Anflug, tiefer Schlag, Becken, Nachhall / title hit: the approach, a deep hit, cymbal, tail */
  titleHit(t: number, vol = 1) {
    this.noise(t - 0.2, 0.21, 0.2 * vol, 500, { type: 'bandpass', q: 0.7, to: 5200, a: 0.19, r: 0.015, curve: 'lin' });
    this.tone(t, 2.4, 1.0 * vol, 82, 'sine', 30, { a: 0.002, r: 2.2 });
    this.tone(t, 0.5, 0.5 * vol, 164, 'triangle', 55, { a: 0.002 });
    this.noise(t, 0.2, 0.7 * vol, 2800, { a: 0.001 });
    this.noise(t, 2.6, 0.22 * vol, 6500, { type: 'highpass', a: 0.002, r: 2.5 });
    this.noise(t, 1.2, 0.2 * vol, 3200, { type: 'bandpass', q: 0.5, a: 0.002, r: 1.1 });
    this.chop(this.noise(t + 0.08, 2.2, 0.3 * vol, 300, { type: 'lowpass', to: 80, a: 0.05, r: 2.0 }), t, 2.2, 8, 0.5, 1);
  }
}
