// The radio's music as text: original tunes. Melodies are scale degrees: 1..7, ' up an octave, , down an octave, - hold, . rest, bars split by |.
// A bar has any number of equal steps (6, 8, 12, 16). Chords are one per bar, or two with a slash.
export const MODES = { maj: [0, 2, 4, 5, 7, 9, 11], min: [0, 2, 3, 5, 7, 8, 10], dor: [0, 2, 3, 5, 7, 9, 10], mix: [0, 2, 4, 5, 7, 9, 10], hij: [0, 1, 4, 5, 7, 8, 10] };
const ROOT = { C: 0, 'C#': 1, Db: 1, D: 2, Eb: 3, E: 4, F: 5, 'F#': 6, Gb: 6, G: 7, 'G#': 8, Ab: 8, A: 9, 'A#': 10, Bb: 10, B: 11 };
const Q = { '': [0, 4, 7], m: [0, 3, 7], 6: [0, 4, 7, 9], m6: [0, 3, 7, 9], add9: [0, 4, 7, 14], 7: [0, 4, 7, 10], m7: [0, 3, 7, 10], maj7: [0, 4, 7, 11], maj9: [0, 4, 7, 11, 14], m9: [0, 3, 7, 10, 14], m11: [0, 3, 10, 14, 17], 9: [0, 4, 7, 10, 14], '9sus': [0, 5, 7, 10, 14], 13: [0, 4, 10, 14, 21], '7b9': [0, 4, 7, 10, 13], m7b5: [0, 3, 6, 10] };
export function chord(name) { const m = /^([A-G][b#]?)(.*)$/.exec(name); return { name, root: ROOT[m[1]], iv: Q[m[2]], pcs: Q[m[2]].map((i) => (ROOT[m[1]] + i) % 12) }; }


// style: the arranger in music.js. feel: its variant. trim: dB, measured, so that all songs are equally loud.
// lead: who plays the tune in each section, instrument:semitones:level; a2 = the second time round.
export const STATIONS = [
  { id: 'megh', name: 'Shanto Megh', bn: 'শান্ত মেঘ', freq: '88.4', style: 'lofi', about: 'Slow, soft, for long roads', songs: [
    { name: 'Dupurer Khata', bn: 'দুপুরের খাতা', style: 'dust', feel: 'hop', trim: 1.4, key: 63, mode: 'maj', bpm: 76, swing: .2, form: 'intro:4 a:8 b:8 a:8 c:8 b:8 a:8 out:4',
      lead: { a: 'gtr:0:.85', a2: 'gtr:0:.75 kal:12:.35', b: 'kal:0:.9', b2: 'kal:0:.8 flute:0:.5', c: 'vib:0:.7' },
      ch: { a: 'Abmaj9 Gm7 Fm9 Ebmaj9 Abmaj9 Dbmaj9 Cm9 Bb9sus', b: 'Fm9 Bb13 Gm7 Cm9 Fm9 Abm6 Ebmaj9 Ebmaj9', c: 'Ebmaj9 Gbmaj9 Abmaj9 Bb9sus Ebmaj9 Gbmaj9 Abmaj9 Bb9sus', intro: 'Abmaj9 Gm7 Fm9 Bb9sus', out: 'Abmaj9 Abm6 Ebmaj9 Ebmaj9' },
      mel: { a: '5 - - 3 1 - . .|2 - 3 5 7 - 5 .|6 - - 5 3 - 2 1|2 - - - . . 5, 1|3 - 5 - 1\' - 5 3|4 - - 2 6 - . .|5 - 3 1 3 - - 2|1 - - - . . . .',
        b: '1\' - - 6 3 - 5 6|7 - 6 - 4 - - .|5 - 3 2 7, - 2 3|5 - - - 3 - . .|6 - 4 3 1 - 3 4|1\' - - - 2\' - 1\' .|7 - 5 3 2 - - .|. . . . . . 5, 1',
        c: '. . 5 - 3 - . .|. . 5 - 2 - . .|. . 1\' - 5 - 3 -|2 - - - . . . .|. . 3 5 7 - 5 -|1\' - - - 5 - . .|3\' - 1\' - 5 - 3 1|2 - - - 5, - . .' } },
    { name: 'Janalar Jol', bn: 'জানালার জল', style: 'dust', feel: 'jazz', trim: 0.5, key: 65, mode: 'maj', bpm: 84, swing: .28, form: 'intro:4 a:8 b:8 a:8 c:8 b:8 a:8 out:4',
      lead: { a: 'vib:0:.85', a2: 'gtr:0:.8 vib:12:.25', b: 'gtr:0:.85', b2: 'vib:0:.8', c: 'vib:0:.85' },
      ch: { a: 'Gm9 C13 Am7 D7b9 Gm9 Bbm6 Fmaj9 Fmaj9', b: 'Bbmaj9 Am7 Abmaj7 Gm9 C9sus Fmaj9 Em7b5/A7b9 Dm9', c: 'Gm9 C13 Am7 D7b9 Gm9 Bbm6 Fmaj9 Fmaj9', intro: 'Gm9 C13 Fmaj9 Dm9', out: 'Gm9 Bbm6 Fmaj9 Fmaj9' },
      mel: { a: '. . 6, 1 3 - 4 3|6 - 5 3 4 - . .|5 - - 3 7, - 1 2|3 - - - . . 5 6|1\' - 6 4 3 - 2 1|2 - - 1 4 - - .|5 - 3 1 7, - 1 2|3 - - - . . . .',
        b: '1\' - - 6 5 - 4 3|2 - 3 5 7 - - .|5 - - 2 5 - - .|6 - 4 3 1 - . .|2\' - 1\' 6 4 - 6 -|5 - - 3 2 - - .|4 - 2 - 7, - 2 4|3 - - - . . . .',
        c: '4 3 4 6 1\' - 6 .|3\' - 1\' 6 5 - 3 .|2 3 5 7 5 - . .|6 - 5 3 . . 3 5|1\' 6 4 3 2 - 1 .|4 - 1 2 4 - . .|7 - 5 3 2 - 1 .|3 - - - . . . .' } },
    { name: 'Chhader Haowa', bn: 'ছাদের হাওয়া', style: 'drift', trim: 1.4, key: 62, mode: 'maj', bpm: 66, form: 'intro:4 a:8 b:8 a:8 c:8 b:8 out:4',
      lead: { a: 'koto:0:.9', a2: 'koto:0:.75 flute:12:.55', b: 'koto:0:.85', b2: 'flute:0:.8 kal:12:.3' },
      ch: { a: 'Dmaj9 Dmaj9 Bm11 Bm11 Gmaj9 Gmaj9 A9sus A9sus', b: 'Gmaj9 Gm6 F#m7 Bm9 Em9 Bbmaj7 Dmaj9 Dmaj9', c: 'Gmaj9 A9sus F#m7 Bm9 Gmaj9 Gm6 Dmaj9 Dmaj9', intro: 'Dmaj9 Dmaj9 Gmaj9 A9sus', out: 'Gmaj9 Gm6 Dmaj9 Dmaj9' },
      mel: { a: '5 - - - 3 - 2 -|1 - - - - - . .|2 - - - 3 - 5 -|6, - - - - - . .|6 - - - 5 - 3 -|1 - - 2 3 - - -|2 - - - 1 - 6, -|5, - - - . . . .',
        b: '1\' - - 6 5 - - -|2\' - - - 1\' - - -|7 - - 5 3 - 5 -|6 - - - - - . .|4 - - 6 1\' - 6 -|5 - - - 1\' - - -|3\' - 2\' - 5 - - -|. . . . . . . .' } },
    { name: 'Dheere Cholo', bn: 'ধীরে চলো', style: 'dust', feel: 'slow', trim: 2, key: 69, mode: 'min', bpm: 72, swing: .16, form: 'intro:4 a:8 b:8 a:8 c:4 b:8 a:8 out:4',
      lead: { a: 'gtr:0:.9', a2: 'flute:0:.75 gtr:-12:.35', b: 'kal:0:.85', b2: 'koto:0:.8 kal:0:.3' },
      ch: { a: 'Fmaj9 G6 Em7 Am9 Dm9 G13 Cmaj9 E7b9', b: 'Dm9 Em7 Fmaj9 Abmaj7 Am9 D9 Fmaj9 E7b9', c: 'Fmaj9 Em7 Dm9 E7b9', intro: 'Fmaj9 Em7 Dm9 E7b9', out: 'Fmaj9 E7b9 Am9 Am9' },
      mel: { a: '5 - 3 1 3 - - .|4 - 2 - 5 - - .|7 - 5 4 2 - 4 -|3 - - - . . 1 2|3 - 4 5 6 - 5 3|5 - - 2 1 - - .|2 - 3 5 4 - 3 2|2 - - - . . . .',
        b: '1\' - 7 5 6 - 5 4|5 - - 7 2\' - 7 .|1\' - - 7 5 - 3 .|7 - - - 3 - - .|2\' - 1\' 7 5 - - .|4 - 5 - 1\' - 5 .|7 - 5 3 1 - 3 .|4 - 2 - 5 - . .' } }] },
  { id: 'neon', name: 'Neon Shohor', bn: 'নিয়ন শহর', freq: '94.2', style: 'lofi', about: 'Night drive and city pop', songs: [
    { name: 'Neon Nodi', bn: 'নিয়ন নদী', style: 'city', trim: -0.2, key: 69, mode: 'maj', bpm: 104, swing: .06, form: 'intro:8 a:16 b:8 a:8 b:8 c:8 b:8 out:8',
      lead: { a: 'gtr:0:.85', a2: 'vib:0:.8 gtr:-12:.3', b: 'saw:0:.75 vib:0:.45', b2: 'saw:0:.75 vib:0:.45', c: 'vib:0:.8' },
      ch: { a: 'Dmaj9 E9 C#m7 F#m9 Bm9 E13 Amaj9 A9', b: 'Bm9 C#m7 Dmaj9 Dm6 C#m7 F#7b9 Bm9/E13 Amaj9', c: 'Fmaj9 G6 Amaj9 Amaj9', intro: 'Dmaj9 E9 C#m7 F#m9 Dmaj9 E9 Amaj9 A9', out: 'Dmaj9 Dm6 C#m7 F#7b9 Dmaj9 Dm6 Amaj9 Amaj9' },
      mel: { a: '. 5 5 6 5 - 3 1|2 - . 2 4 - 3 2|3 - - 5 7 - 5 -|6 - 5 3 . . 1 2|3 - 3 4 3 - 1 6,|7, - . 3 4 - 3 2|3 - - 2 1 - - -|- - . . . . 3 4',
        b: '1\' - 7 6 4 - 6 -|5 - 3 5 7 - 2\' -|1\' - - 6 5 - 6 1\'|2\' - - 1\' 1\' - - .|7 - 5 3 2 - 3 5|6 - - 5 3 - - .|4 - 3 2 4 - 6 7|1\' - - - . . . .',
        c: '1\' - - 5 1\' - - .|2\' - - 5 4 - - .|3\' - - 2\' 7 - 5 -|3 - - - - - . .' } },
    { name: 'Raat Ekta Bish', bn: 'রাত একটা বিশ', style: 'drive', trim: 0, key: 66, mode: 'min', bpm: 88, form: 'intro:8 a:16 b:8 c:8 a:8 b:8 out:8',
      lead: { a: 'saw:0:.8', a2: 'saw:0:.7 bel:12:.3', b: 'saw:0:.85', b2: 'saw:0:.8 bel:12:.35' },
      ch: { a: 'F#m9 F#m9 Dmaj9 Dmaj9 Bm9 E9sus F#m9 C#m7', b: 'Dmaj9 E6 C#m7 F#m9 Bm9 Gmaj7 Dmaj9 E9sus', c: 'Bm9 C#m7 Dmaj9 E9sus', intro: 'F#m9 F#m9 Dmaj9 Dmaj9', out: 'Dmaj9 E9sus F#m9 F#m9' },
      mel: { a: '5 - - - 3 - 2 1|2 - - - - - . .|3 - - - 5 - 7 5|3 - - - . . 1 3|4 - - - 5 - 3 1|4 - - 3 1 - - -|2 - 1 - 7, - 1 -|2 - - - . . . .',
        b: '1\' - - 7 5 - - -|7 - - - 5 - 4 -|2\' - - - 7 - 5 -|3\' - 2\' - 1\' - - .|5 - - 6 1\' - - -|6 - - - 4 - 1 -|3 - - 5 7 - - -|1\' - - - . . . .' } },
    { name: 'Kacher Lift', bn: 'কাচের লিফট', style: 'city', feel: 'soul', trim: -0.2, key: 68, mode: 'maj', bpm: 94, swing: .14, form: 'intro:4 a:16 b:8 a:8 c:8 b:8 a:8 out:4',
      lead: { a: 'vib:0:.85', a2: 'gtr:0:.85', b: 'gtr:0:.8 kal:12:.3', b2: 'saw:0:.6 vib:0:.5', c: 'kal:0:.8' },
      ch: { a: 'Dbmaj9 C7b9 Fm9 Ebm9/Ab13 Dbmaj9 Dbm6 Cm7/F7b9 Bbm9/Eb13', b: 'Bbm9 Cm7 Dbmaj9 Eb9sus Cm7 Fm9 Bbm9 Emaj9', c: 'Dbmaj9 Eb9sus Cm7 Fm9', intro: 'Dbmaj9 C7b9 Fm9 Eb9sus', out: 'Dbmaj9 Dbm6 Abmaj9 Abmaj9' },
      mel: { a: '3 - 5 3 1 - . 6,|2 - - 3 4 - 3 2|1 - - 6, 5, - - .|. . 5, 6, 1 - 2 3|5 - 3 1 3 - - 4|2 - - 1 4 - - .|3 - 2 7, 5, - 6, -|1 - - 2 3 - . .',
        b: '1\' - 6 4 6 - - .|7 - 5 3 5 - - .|1\' - - 7 5 - 6 1\'|2\' - - - 1\' - 6 .|7 - 5 - 2 - 3 5|6 - - 5 3 - 1 .|4 - 3 - 1 - 3 4|5 - - - 1 - - -',
        c: '1\' - 5 3 5 - . .|. . 4 5 1\' - - .|7 - 5 3 2 - . .|3 - - - . . . .' } },
    { name: 'Flyover-er Bati', bn: 'ফ্লাইওভারের বাতি', trim: -1, key: 62, mode: 'dor', bpm: 82, swing: .18, form: 'intro:4 a:16 b:8 a:8 brk:4 b:8 a:16 out:4',
      ch: { a: 'Dm9 G7 Dm9 G7 Fmaj7 Em7 Dm9 Am7', b: 'Fmaj7 G7 Am7 Am7 Fmaj7 Em7 Dm9 Dm9', intro: 'Dm9 G7 Dm9 G7', brk: 'Fmaj7 Em7 Dm9 Am7', out: 'Fmaj7 Em7 Dm9 Dm9' },
      mel: { a: '5 - - 7 5 - 3 2|3 - 4 - 6 - - .|5 - 3 2 1 - - .|. . 1 3 4 - 3 1|2 - - 3 5 - 7 -|6 - 4 2 4 - - .|3 - 2 1 7, - 1 -|2 - - - 5, - . .',
        b: '7 - 5 3 5 - - .|6 - 4 3 4 - - .|5 - - 7 2\' - 7 5|. . 5 4 2 - - .|3 - 5 - 7 - 2\' -|1\' - 6 4 2 - 4 -|3 - 2 1 5, - 7, -|1 - - - - - . .' } }] },
  { id: 'jonaki', name: 'Jonaki Raat', bn: 'জোনাকি রাত', freq: '101.3', style: 'lofi', about: 'Quiet Bangla tunes after dark', songs: [
    { name: 'Raat Barota Dosh', bn: 'রাত বারোটা দশ', key: 65, mode: 'maj', bpm: 76, swing: .2, form: 'intro:4 a:16 b:8 a:8 brk:4 b:8 a:16 out:4',
      ch: { a: 'Fmaj9 Em7/A7 Dm9 Cm7/F7 Bbmaj9 Am7 Gm9 C7', b: 'Bbmaj9 C7 Am7 Dm9 Gm9 C7 Fmaj9 Fmaj9', intro: 'Fmaj9 Dm9 Gm9 C7', brk: 'Bbmaj9 Am7 Gm9 C7', out: 'Bbmaj9 Am7 Gm9 Fmaj9' },
      mel: { a: '5 - - 3 - 2 1 .|2 - - 7, - . 6, 7,|1 - 3 - 5 - - 3|2 - - 4 3 - 1 .|6 - 5 3 1 - - .|5 - 3 2 3 - - .|4 - 3 2 1 - 2 3|2 - - - - . . .',
        b: '3 - - 5 6 - 5 3|2 - - 4 5 - 2 .|3 - 2 - 5 - - 3|1 - - 6, 5, - . .|2 - 4 - 6 - 4 2|7, - 2 - 5 - - .|3 - - 2 1 - - .|. . . . . . 5, 1' } },
    { name: 'Bheja Rasta', bn: 'ভেজা রাস্তা', key: 60, mode: 'min', bpm: 71, swing: .22, form: 'intro:4 a:16 b:8 a:8 brk:4 b:8 a:16 out:4',
      ch: { a: 'Abmaj7 Gm7 Cm9 Cm9 Fm9 Bb7 Ebmaj7 G7', b: 'Fm9 Bb7 Ebmaj7 Abmaj7 Dm7b5 G7 Cm9 Cm9', intro: 'Abmaj7 Gm7 Cm9 Cm9', brk: 'Fm9 Gm7 Abmaj7 G7', out: 'Abmaj7 Gm7 Cm9 Cm9' },
      mel: { a: '3 - - 5 3 - 1 .|2 - - 4 2 - 7, .|1 - 3 - 5 - - .|. . 7, 1 3 - 2 1|4 - - 3 1 - 6, .|2 - - 4 7, - . .|5 - 3 - 2 - - 3|2 - - - 5, - . .',
        b: '6 - 5 4 5 - 3 .|4 - - 2 7, - 2 -|3 - 5 - 7 - 5 .|5 - 3 1 3 - - .|4 - 3 2 6, - 1 -|2 - - . 5, - 2 4|3 - 2 - 1 - - .|. . . . . . . .' } },
    { name: 'Majhir Dupur', bn: 'মাঝির দুপুর', style: 'mati', trim: 0.8, key: 62, mode: 'mix', bpm: 60, steps: 12, form: 'intro:4 a:8 b:8 a:8 c:8 b:8 a:16 out:4',
      lead: { a: 'flute:0:.85', a2: 'gtr:0:.85', b: 'flute:0:.8', b2: 'flute:0:.8 kal:0:.35', c: 'gtr:0:.7 kal:0:.4' },
      ch: { a: 'Dadd9 Dadd9 Gmaj9 Dadd9 Cmaj9 Gmaj9 Dadd9 Dadd9', b: 'Dadd9 Gmaj9 Dadd9 Gmaj9 Cmaj9 D9sus Dadd9 Dadd9', c: 'Bm9 Gmaj9 Dadd9 Am9 Bm9 Gmaj9 Dadd9 Dadd9', intro: 'Dadd9 Gmaj9 Dadd9 Gmaj9', out: 'Cmaj9 Gmaj9 Dadd9 Dadd9' },
      mel: { a: '1 - 2 3 - 5|5 - 6 5 - 3|6 - 1\' 6 - 5|5 - - - . .|7 - 6 4 - 5|6 - 5 4 - 2|3 - 2 1 - 2|1 - - - . .',
        b: '5 - 6 1\' - -|1\' - 2\' 3\' - 2\'|1\' - 2\' 1\' - 6|5 - - - . 5|6 - 1\' 6 - 4|7 - 6 4 - 2|3 - 5 3 2 -|1 - - - . .',
        c: '3\' - 2\' 1\' - 6|1\' - 6 4 - 6|5 - 3 5 - 6|7 - 5 2 - -|1 - 3 6 - 5|6 - 4 1 - 2|3 - 2 1 - -|1 - - - . .' } },
    { name: 'Kuashar Haat', bn: 'কুয়াশার হাট', style: 'mati', trim: 1.8, key: 69, mode: 'dor', bpm: 80, swing: .12, form: 'intro:4 a:8 b:8 a:8 b:8 a:8 out:4',
      lead: { a: 'gtr:0:.85', a2: 'flute:0:.8 gtr:-12:.35', b: 'flute:0:.8', b2: 'kal:0:.85' },
      ch: { a: 'Am9 G6 Am9 Am9 D9 Am9 Em7 Am9', b: 'Cmaj9 G6 Am9 Am9 D9 G6 Em7 Am9', intro: 'Am9 Am9 D9 Am9', out: 'D9 Em7 Am9 Am9' },
      mel: { a: '1 - 2 3 5 - 4 3|2 - 3 2 7, - 2 -|1 - 3 5 3 - 2 3|5 - - - . . 5 6|6 - 1\' 6 4 - 6 -|5 - 4 3 1 - 3 -|2 - 3 2 5, - 7, -|1 - - - - - . .',
        b: '5 - 7 - 3\' - 2\' 1\'|2\' - 1\' 7 4 - 5 7|1\' - 7 5 3 - 5 -|5 - - - . . 5 7|1\' - 2\' 1\' 6 - 4 6|7 - 6 4 2 - 4 -|5 - 4 2 7, - 2 -|1 - - - - - . .' } }] },
];
// short idents, degrees in D major: [step, degree]
export const JINGLES = { megh: [[2, "5"], [6, "6"], [10, "2'"]], neon: [[0, "3"], [3, "5"], [6, "2'"], [11, "1'"]], jonaki: [[0, "5"], [4, "3"], [7, "2"], [10, "6"], [14, "5"]] };

export function degree(tok, key, mode) { const m = /^(\d)([',]*)$/.exec(tok), o = [...m[2]].reduce((a, c) => a + (c === "'" ? 12 : -12), 0); return key + MODES[mode][+m[1] - 1] + o; }
/** Melody text to notes: { t, d (in 16ths, from the start of the section), m midi, deg }. */
export function parseMelody(txt, key, mode, steps = 16) { const out = []; let last = null; txt.split('|').forEach((bar, b) => { const tk = bar.trim().split(/\s+/), w = steps / tk.length; tk.forEach((s, i) => { const t = b * steps + i * w; if (s === '-') { if (last) last.d = t + w - last.t; } else if (s === '.') last = null; else { last = { t, d: w, m: degree(s, key, mode), deg: s }; out.push(last); } }); }); return out; }
export function parseForm(f) { let bar = 0; const o = f.split(' ').map((s, i) => { const [n, k] = s.split(':'); const r = { name: n, bars: +k, at: bar, i }; bar += +k; return r; }), seen = {}; for (const s of o) { s.pass = seen[s.name] = (seen[s.name] ?? -1) + 1; } return { list: o, bars: bar }; }
export function parseChords(t) { return t.split(' ').map((b) => b.split('/').map(chord)); }
