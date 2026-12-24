// The radio's music as text: original tunes. Melodies are scale degrees: 1..7, ' up an octave, , down an octave, - hold, . rest, bars split by |.
// A bar has any number of equal steps (6, 8, 12, 16). Chords are one per bar, or two with a slash.
export const MODES = { maj: [0, 2, 4, 5, 7, 9, 11], min: [0, 2, 3, 5, 7, 8, 10], dor: [0, 2, 3, 5, 7, 9, 10], mix: [0, 2, 4, 5, 7, 9, 10], hij: [0, 1, 4, 5, 7, 8, 10] };
const ROOT = { C: 0, 'C#': 1, Db: 1, D: 2, Eb: 3, E: 4, F: 5, 'F#': 6, Gb: 6, G: 7, 'G#': 8, Ab: 8, A: 9, 'A#': 10, Bb: 10, B: 11 };
const Q = { '': [0, 4, 7], m: [0, 3, 7], 7: [0, 4, 7, 10], m7: [0, 3, 7, 10], maj7: [0, 4, 7, 11], maj9: [0, 4, 7, 11, 14], m9: [0, 3, 7, 10, 14], 9: [0, 4, 7, 10, 14], 13: [0, 4, 10, 14, 21], m7b5: [0, 3, 6, 10] };
export function chord(name) { const m = /^([A-G][b#]?)(.*)$/.exec(name); return { name, root: ROOT[m[1]], iv: Q[m[2]], pcs: Q[m[2]].map((i) => (ROOT[m[1]] + i) % 12) }; }

export const STATIONS = [
  { id: 'golli', name: 'Golli FM', bn: 'গলি এফএম', freq: '91.7', style: 'pop', about: 'Upbeat Bangla-pop dance', songs: [
    { name: 'Rodela Goli', bn: 'রোদেলা গলি', key: 62, mode: 'maj', bpm: 122, form: 'intro:8 v:16 pre:8 ch:16 link:4 v:16 pre:8 ch:16 br:8 ch:16 out:8',
      ch: { v: 'D A Bm G D A G A', pre: 'Em F#m G A', ch: 'G A F#m Bm G A D D', br: 'Bm G D A Bm G D A', link: 'D A Bm G' },
      mel: { v: '3 - 3 2 3 5 - 3|2 - 2 1 2 - - .|1 - 1 7, 1 3 - 1|6, - 1 - 4 - 3 2|3 - 3 2 3 5 - 6|5 - 5 3 2 - - .|1 - 2 1 6, - 1 2|2 - - 3 2 - . 5,',
        pre: '4 4 - 4 4 - 3 4|5 5 - 5 5 - 3 5|6 6 - 6 6 - 5 6|7 - 7 - 2\' - 7 5',
        ch: '6 - 6 5 6 1\' - 6|5 - 5 3 5 - 2 3|5 - 5 3 5 7 - 5|6 - 5 3 1 - 3 5|6 - 6 5 6 1\' - 2\'|2\' - 1\' 7 5 - 7 2\'|1\' - - 7 5 - 3 5|1\' - - - . . . .',
        br: '3\' - - - 1\' - 6 -|1\' - - - 6 - 4 -|5 - - - 3 - 5 -|2 - - - 5 - 7 -|1\' - - - 3\' - 1\' -|1\' - - 6 4 - 6 1\'|3\' - - 2\' 1\' - 5 -|2\' - - - - - . .',
        riff: '. . 5 6 1\' . 6 5|. . 3 5 2 . . .' } },
    { name: 'Raater Mela', bn: 'রাতের মেলা', key: 57, mode: 'min', bpm: 116, form: 'intro:8 v:16 pre:8 ch:16 link:4 v:16 pre:8 ch:16 br:8 ch:16 out:8',
      ch: { v: 'Am F C G Am F G Em', pre: 'Dm Em F G', ch: 'F G Am C F G Am Am', br: 'Dm Am F G Dm Am F G', link: 'Am F G Am' },
      mel: { v: '1 . 1 2 3 - 2 1|1 - 7, 6, 1 - - .|3 . 3 4 5 - 4 3|2 - 3 2 7, - - .|1 . 1 2 3 - 5 3|6 - 5 3 1 - 3 4|4 - 3 2 2 - 3 4|2 - - 1 7, - . .',
        pre: '4 - 4 3 4 6 - 4|5 - 5 4 5 7 - 5|6 - 6 5 6 1\' - 6|7 - 7 - 2\' - 4\' -',
        ch: '3\' - 3\' 1\' 6 - 1\' -|2\' - 2\' 7 4 - 7 -|1\' - 1\' 7 5 - 3 5|5 - 7 5 3 - 5 7|3\' - 3\' 1\' 6 1\' - 3\'|4\' - 3\' 2\' 7 - 2\' -|1\' - 2\' 1\' 5 - 7 -|1\' - - - - - . .',
        br: '6 - - 5 4 - - -|5 - - 3 1 - - -|6, - - 1 3 - 4 -|2 - - - 4 - 7 -|1\' - - 7 6 - 4 -|5 - - 4 3 - 1 -|3 - 4 - 6 - 1\' -|2\' - - - 7 - - -',
        riff: '. . 1\' 7 5 . 3 5|. . 6 5 4 . . .' } },
    { name: 'Neel Rickshaw', bn: 'নীল রিকশা', key: 55, mode: 'mix', bpm: 126, form: 'intro:8 v:16 pre:8 ch:16 link:4 v:16 pre:8 ch:16 br:8 ch:16 out:8',
      ch: { v: 'G F C G G F C C', pre: 'Am C F F', ch: 'C G Am F C G F G', br: 'Em C G F Em C G F', link: 'G F C G' },
      mel: { v: '5 3 5 6 5 - 3 2|4 - 2 - 4 - 3 2|1 - 1 2 4 - 3 1|3 - - 2 1 - . 5,|5 3 5 6 1\' - 6 5|7 - 6 5 4 - 2 4|6 - 5 4 1 - 2 4|4 - 3 2 1 - - .',
        pre: '2 - 4 - 6 - 4 6|1\' - 6 - 4 - 6 1\'|2\' - 7 - 4 - 7 2\'|4\' - 2\' - 7 - 2\' 4\'',
        ch: '1\' 1\' - 6 1\' - 2\' 1\'|5 5 - 3 5 - 6 5|6 6 - 4 6 - 1\' 6|7 - 6 5 4 - 5 6|1\' 1\' - 6 1\' - 2\' 3\'|5\' - 3\' 2\' 1\' - 6 5|7 - 6 4 2\' - 1\' 7|1\' - - - - - . .',
        br: '3 - - 5 6 - - -|6 - 5 4 1 - - -|3 - - 2 1 - 3 5|4 - - - 2 - - -|6 - - 5 3 - 6 -|1\' - - 6 4 - 6 -|5 - 6 5 3 - 5 -|7 - - - 4 - 5 6',
        riff: '. . 3 5 6 . 5 3|. . 2 3 1 . . .' } }] },
  { id: 'matir', name: 'Matir Tar', bn: 'মাটির তার', freq: '96.1', style: 'folk', about: 'Folk: ektara, dotara, bamboo flute, dhol', songs: [
    { name: 'Majhir Dupur', bn: 'মাঝির দুপুর', key: 62, mode: 'mix', bpm: 60, steps: 12, form: 'alap:4 a:16 b:8 a:8 dot:8 c:8 b:8 a:8 dot:8 c:8 b:8 a:16 out:4',
      ch: { a: 'D D G D C G D D', b: 'D D G D G C D D', c: 'Bm G D Am Bm G D D', alap: 'D D D D', dot: 'D D G D C G D D' },
      mel: { a: '1 - 2 3 - 5|5 - 6 5 - 3|6 - 1\' 6 - 5|5 - - - . .|7 - 6 4 - 5|6 - 5 4 - 2|3 - 2 1 - 2|1 - - - . .',
        b: '5 - 6 1\' - -|1\' - 2\' 3\' - 2\'|1\' - 2\' 1\' - 6|5 - - - . 5|6 - 1\' 6 - 4|7 - 6 4 - 2|3 - 5 3 2 -|1 - - - . .',
        c: '3\' - 2\' 1\' - 6|1\' - 6 4 - 6|5 - 3 5 - 6|7 - 5 2 - -|1 - 3 6 - 5|6 - 4 1 - 2|3 - 2 1 - -|1 - - - . .',
        alap: '5 - - - - 6|5 - - 3 - -|5 - 6 1\' - 7|1\' - - 5 - -' } },
    { name: 'Ektarar Poth', bn: 'একতারার পথ', key: 60, mode: 'maj', bpm: 104, form: 'alap:4 a:16 b:8 a:8 dot:8 b:8 a:8 dot:8 b:8 a:16 out:4',
      ch: { a: 'C C F C C Am G C', b: 'C Am F G C Am G C', dot: 'C C F C Am F G C', alap: 'C C C C' },
      mel: { a: '5 - 6 5 3 - 5 -|3 2 1 2 3 - - -|6 - 1\' 6 4 - 6 -|5 - - - . . 3 5|5 6 5 3 1\' - 6 5|6 - 5 3 1 - 2 3|2 - 3 2 5, - 6, 2|1 - - - - - . .',
        b: '1\' - 1\' 2\' 3\' - 2\' 1\'|6 - 1\' 6 3 - 5 6|1\' - 6 - 4 - 6 1\'|2\' - - 1\' 5 - 6 -|3\' - 2\' 1\' 5 - 6 1\'|6 - 5 3 6 - 5 3|2 - 3 5 2 - 1 2|1 - - - - - . .',
        dot: '1 1 3 5 3 5 6 5 3 . 5 3 2 3 1 .|3 3 5 6 1\' 6 5 6 5 . 3 5 3 2 1 .|4 4 6 1\' 6 1\' 2\' 1\' 6 . 1\' 6 5 6 4 .|5 . 3 . 5 6 5 3 1 - - - . . . .|6 6 1\' 6 5 6 5 3 6 . 5 3 2 3 1 .|1\' 6 1\' 6 4 6 4 2 1 2 4 6 1\' 6 5 6|5 . 2 . 5 6 5 3 2 3 2 7, 5, 7, 2 7,|1 . 1 . 3 2 1 2 1 - - - . . . .',
        alap: '5 - - - 6 - 5 -|3 - - - - - 2 3|5 - 6 - 1\' - - 6|5 - - - 3 - - -' } },
    { name: 'Kuashar Haat', bn: 'কুয়াশার হাট', key: 57, mode: 'dor', bpm: 92, form: 'alap:4 a:16 b:8 a:8 dot:8 b:8 a:8 dot:8 b:8 a:16 out:4',
      ch: { a: 'Am G Am Am D Am Em Am', b: 'C G Am Am D G Em Am', dot: 'Am Am D Am C G Em Am', alap: 'Am Am Am Am' },
      mel: { a: '1 - 2 3 5 - 4 3|2 - 3 2 7, - 2 -|1 - 3 5 3 - 2 3|5 - - - . . 5 6|6 - 1\' 6 4 - 6 -|5 - 4 3 1 - 3 -|2 - 3 2 5, - 7, -|1 - - - - - . .',
        b: '5 - 7 - 3\' - 2\' 1\'|2\' - 1\' 7 4 - 5 7|1\' - 7 5 3 - 5 -|5 - - - . . 5 7|1\' - 2\' 1\' 6 - 4 6|7 - 6 4 2 - 4 -|5 - 4 2 7, - 2 -|1 - - - - - . .',
        dot: '1 1 3 4 5 4 3 4 5 . 7 5 4 5 3 .|1\' . 7 5 4 5 3 4 3 . 1 3 4 3 1 .|4 4 6 1\' 6 5 4 5 6 . 1\' 6 4 6 1 .|5 . 3 . 5 4 3 2 1 - - - . . . .|3 3 5 7 5 7 1\' 7 5 . 7 5 3 5 3 .|2 . 4 . 7 6 4 6 2 4 7 4 2 4 7, .|5 . 7 . 5 4 2 4 5 4 2 7, 5, 7, 2 .|1 . 1 . 3 2 1 7, 1 - - - . . . .',
        alap: '1 - - - 3 - - 2|1 - - - 7, - - -|3 - 4 - 5 - - 7|5 - - - - - - -' } }] },
  { id: 'jonaki', name: 'Jonaki Raat', bn: 'জোনাকি রাত', freq: '101.3', style: 'lofi', about: 'Lo-fi hip hop for night driving', songs: [
    { name: 'Raat Barota Dosh', bn: 'রাত বারোটা দশ', key: 65, mode: 'maj', bpm: 76, swing: .2, form: 'intro:4 a:16 b:8 a:8 brk:4 b:8 a:16 out:4',
      ch: { a: 'Fmaj9 Em7/A7 Dm9 Cm7/F7 Bbmaj9 Am7 Gm9 C7', b: 'Bbmaj9 C7 Am7 Dm9 Gm9 C7 Fmaj9 Fmaj9', intro: 'Fmaj9 Dm9 Gm9 C7', brk: 'Bbmaj9 Am7 Gm9 C7', out: 'Bbmaj9 Am7 Gm9 Fmaj9' },
      mel: { a: '5 - - 3 - 2 1 .|2 - - 7, - . 6, 7,|1 - 3 - 5 - - 3|2 - - 4 3 - 1 .|6 - 5 3 1 - - .|5 - 3 2 3 - - .|4 - 3 2 1 - 2 3|2 - - - - . . .',
        b: '3 - - 5 6 - 5 3|2 - - 4 5 - 2 .|3 - 2 - 5 - - 3|1 - - 6, 5, - . .|2 - 4 - 6 - 4 2|7, - 2 - 5 - - .|3 - - 2 1 - - .|. . . . . . 5, 1' } },
    { name: 'Bheja Rasta', bn: 'ভেজা রাস্তা', key: 60, mode: 'min', bpm: 71, swing: .22, form: 'intro:4 a:16 b:8 a:8 brk:4 b:8 a:16 out:4',
      ch: { a: 'Abmaj7 Gm7 Cm9 Cm9 Fm9 Bb7 Ebmaj7 G7', b: 'Fm9 Bb7 Ebmaj7 Abmaj7 Dm7b5 G7 Cm9 Cm9', intro: 'Abmaj7 Gm7 Cm9 Cm9', brk: 'Fm9 Gm7 Abmaj7 G7', out: 'Abmaj7 Gm7 Cm9 Cm9' },
      mel: { a: '3 - - 5 3 - 1 .|2 - - 4 2 - 7, .|1 - 3 - 5 - - .|. . 7, 1 3 - 2 1|4 - - 3 1 - 6, .|2 - - 4 7, - . .|5 - 3 - 2 - - 3|2 - - - 5, - . .',
        b: '6 - 5 4 5 - 3 .|4 - - 2 7, - 2 -|3 - 5 - 7 - 5 .|5 - 3 1 3 - - .|4 - 3 2 6, - 1 -|2 - - . 5, - 2 4|3 - 2 - 1 - - .|. . . . . . . .' } },
    { name: 'Flyover-er Bati', bn: 'ফ্লাইওভারের বাতি', key: 62, mode: 'dor', bpm: 82, swing: .18, form: 'intro:4 a:16 b:8 a:8 brk:4 b:8 a:16 out:4',
      ch: { a: 'Dm9 G7 Dm9 G7 Fmaj7 Em7 Dm9 Am7', b: 'Fmaj7 G7 Am7 Am7 Fmaj7 Em7 Dm9 Dm9', intro: 'Dm9 G7 Dm9 G7', brk: 'Fmaj7 Em7 Dm9 Am7', out: 'Fmaj7 Em7 Dm9 Dm9' },
      mel: { a: '5 - - 7 5 - 3 2|3 - 4 - 6 - - .|5 - 3 2 1 - - .|. . 1 3 4 - 3 1|2 - - 3 5 - 7 -|6 - 4 2 4 - - .|3 - 2 1 7, - 1 -|2 - - - 5, - . .',
        b: '7 - 5 3 5 - - .|6 - 4 3 4 - - .|5 - - 7 2\' - 7 5|. . 5 4 2 - - .|3 - 5 - 7 - 2\' -|1\' - 6 4 2 - 4 -|3 - 2 1 5, - 7, -|1 - - - - - . .' } }] },
  { id: 'jhal', name: 'Jhal Mix', bn: 'ঝাল মিক্স', freq: '105.9', style: 'chase', about: 'Fast bhangra and electronic', songs: [
    { name: 'Dhawa', bn: 'ধাওয়া', key: 62, mode: 'hij', bpm: 148, swing: .1, form: 'intro:8 a:16 up:4 b:16 a:8 c:16 up:8 b:16 a:8 b:16 out:8',
      ch: { a: 'D D Eb D', b: 'D Cm Eb D', c: 'D Cm Eb D', up: 'D Eb Cm D' },
      mel: { a: '1 . 1 1 3 . 4 . 5 . 4 . 3 . 2 .|1 . 1 1 3 . 4 . 3 . 2 . 1 . . .|2 . 2 2 4 . 6 . 4 . 2 . 4 . 2 .|1 . 3 . 5 . 3 . 1 - - - . . . .',
        b: '5 . 5 5 6 . 5 . 5 . 4 . 3 . 4 .|4 . 4 4 5 . 4 . 2 . 4 . 2 . 7, .|2 . 4 . 6 . 4 . 2\' . 1\' . 6 . 4 .|5 - - 4 3 . 2 . 1 - - - . . . .',
        c: '1\' - - - - - 2\' - 1\' - - - 5 - - -|7 - - - - - 6 - 4 - - - 2 - - -|6 - - - 4 - - - 2 - - - 4 - 6 -|5 - - - - - - - 3 - - - 1 - - -' } },
    { name: 'Kalshir Jhor', bn: 'কালশীর ঝড়', key: 64, mode: 'min', bpm: 142, swing: .14, form: 'intro:8 a:16 up:4 b:16 a:8 c:16 up:8 b:16 a:8 b:16 out:8',
      ch: { a: 'Em Em C D', b: 'C D Em Bm', c: 'Am C G D', up: 'Am C D D' },
      mel: { a: '1 . 1 3 . 1 4 . 3 . 1 . 7, . 1 .|5 . 5 4 . 3 4 . 3 . 1 . 3 . 4 .|3 . 3 1 . 6, 1 . 3 . 4 . 3 . 1 .|2 . 2 3 . 2 7, . 2 - - - . . . .',
        b: '3\' - 1\' . 6 . 1\' . 3\' . 1\' . 6 . 3 .|4\' - 2\' . 7 . 2\' . 4\' . 2\' . 7 . 4 .|5\' - 3\' . 1\' . 3\' . 5\' . 3\' . 1\' . 5 .|2\' - 7 . 5 . 7 . 2\' - - - . . . .',
        c: '1\' - - - 6 - - - 4 - - - 6 - - -|3\' - - - 1\' - - - 6 - - - 3 - - -|5 - - - 7 - - - 3\' - - - 2\' - - -|2\' - - - - - - - 7 - - - 2 - - -' } },
    { name: 'Shesh Mor', bn: 'শেষ মোড়', key: 55, mode: 'dor', bpm: 156, swing: .08, form: 'intro:8 a:16 up:4 b:16 a:8 c:16 up:8 b:16 a:8 b:16 out:8',
      ch: { a: 'Gm C Gm F', b: 'Bb F C Gm', c: 'Gm Dm C Gm', up: 'C C F F' },
      mel: { a: '1 . 3 . 4 3 1 . 5 . 4 3 4 . 3 .|4 . 6 . 1\' 6 4 . 6 . 4 3 1 . 4 .|5 . 5 7 5 4 3 . 5 . 4 3 1 . 7, .|2 . 4 . 7 . 4 . 2 - - - . . . .',
        b: '7 . 5 . 3 . 5 . 7 . 2\' . 7 . 5 .|4 . 7 . 2\' . 7 . 4 . 2 . 4 . 7 .|6 . 4 . 1\' . 6 . 4\' - - 3\' 1\' . 6 .|5 - 3 . 1 . 3 . 5 - - - . . . .',
        c: '1\' - - - - - 7 - 5 - - - 3 - 4 -|5 - - - 7 - - - 2\' - - - 7 - 5 -|6 - - - 4 - - - 1\' - - - 6 - - -|5 - - - - - - - 1 - - - 3 - 4 -' } }] },
];
// short idents, degrees in D major: [step, degree, length]
export const JINGLES = { golli: [[0, "5"], [2, "6"], [4, "1'"], [6, "3'"], [8, "2'"], [11, "5'"]], matir: [[0, "3"], [3, "5"], [6, "6"], [9, "5"], [12, "1'"]], jonaki: [[0, "5"], [4, "3"], [7, "2"], [10, "6"], [14, "5"]], jhal: [[0, "1'"], [2, "1'"], [3, "3'"], [6, "2'"], [8, "1'"], [10, "5"], [12, "1'"]] };

export function degree(tok, key, mode) { const m = /^(\d)([',]*)$/.exec(tok), o = [...m[2]].reduce((a, c) => a + (c === "'" ? 12 : -12), 0); return key + MODES[mode][+m[1] - 1] + o; }
/** Melody text to notes: { t, d (in 16ths, from the start of the section), m midi, deg }. */
export function parseMelody(txt, key, mode, steps = 16) { const out = []; let last = null; txt.split('|').forEach((bar, b) => { const tk = bar.trim().split(/\s+/), w = steps / tk.length; tk.forEach((s, i) => { const t = b * steps + i * w; if (s === '-') { if (last) last.d = t + w - last.t; } else if (s === '.') last = null; else { last = { t, d: w, m: degree(s, key, mode), deg: s }; out.push(last); } }); }); return out; }
export function parseForm(f) { let bar = 0; const o = f.split(' ').map((s, i) => { const [n, k] = s.split(':'); const r = { name: n, bars: +k, at: bar, i }; bar += +k; return r; }), seen = {}; for (const s of o) { s.pass = seen[s.name] = (seen[s.name] ?? -1) + 1; } return { list: o, bars: bar }; }
export function parseChords(t) { return t.split(' ').map((b) => b.split('/').map(chord)); }
