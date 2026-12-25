// Street voices: who says what and when. Recordings come from tools/voice/cut.mjs; a line without one shows as a subtitle only.
import LINES from '../../tools/voice/lines.json'; import { VOICE } from '../voicepack.js';
const WHO = { puller: '01_rickshaw_mama', man_tee: '04_young_man', man_shirt: '04_young_man', labourer: '04_young_man', man_panjabi: '05_old_chacha', old_man: '05_old_chacha', woman_salwar: '06_apa', woman_kurti: '06_apa', woman_sari: '07_khala', woman_burqa: '07_khala', office: '08_rich_uncle', police: '10_police', traffic_police: '10_police', tea_seller: '11_tea_mama', radio: '13_radio_jockey' }, CAR = { rickshaw: '01_rickshaw_mama', van: '01_rickshaw_mama', easybike: '03_cng_driver', cng: '03_cng_driver', bus: '02_bus_helper', doubledecker: '02_bus_helper', leguna: '02_bus_helper', motorbike: '09_bike_bhai', police: '10_police', sedan: '08_rich_uncle', suv: '08_rich_uncle', sports: '08_rich_uncle', micro: '08_rich_uncle' };
const NAME = { '01_rickshaw_mama': 'রিকশা মামা', '02_bus_helper': 'হেলপার', '03_cng_driver': 'ড্রাইভার', '04_young_man': 'ভাই', '05_old_chacha': 'চাচা', '06_apa': 'আপা', '07_khala': 'খালা', '08_rich_uncle': 'আঙ্কেল', '09_bike_bhai': 'বাইক ভাই', '10_police': 'পুলিশ', '11_tea_mama': 'চা মামা', '12_hero': 'আমি', '13_radio_jockey': 'রেডিও' };
// a character without a line for the first event uses the second; higher rank may cut in on lower; seconds before the same character says the same kind of thing again
const ALT = { bus_start: 'call', bus_stop: 'call', bus_full: 'call', bus_end: 'call', bus_rival: 'blocked', bus_stall: 'blocked', bus_brake: 'near_miss', bus_late: 'blocked', bag: 'punched', dive: 'near_miss', near_miss: 'bumped', bumped: 'near_miss', hit: 'flee', ride_ok: 'ride_no', ride_fast: 'ride_chat', ride_tip: 'ride_arrive', shove: 'near_miss', flee: 'hit', crash: 'bumped', steal_bus: 'steal', steal_police: 'steal', steal_rickshaw: 'steal' };
/** Talk nobody asked for. All of it together shares one pause (Voice.calm), so the street speaks up now and then instead of all the time; whoever is touched, hit or robbed answers at once. */
const SMALL = new Set(['idle', 'call', 'hawk', 'jam', 'flyover', 'broke']);
/** What somebody says when touched and there is no line of his own for it: the ones that also make sense on foot. */
const TOUCH = { '01_rickshaw_mama': ['bumped'], '04_young_man': ['near_miss'], '05_old_chacha': ['flee'], '07_khala': ['punched'], '08_rich_uncle': ['bumped', 'near_miss'], '02_bus_helper': ['bumped'], '03_cng_driver': ['bumped'], '09_bike_bhai': ['bumped'] };
/** What people say when something is done to them: the same words again within 40 s are worse than a plain shout. */
const HURT = new Set(['shove', 'punched', 'hit', 'bumped', 'near_miss', 'flee', 'fight', 'scared', 'crash']);
const RANK = { busted: 4, scared: 3, shoot: 3, gun: 3, hurt: 2, aim: 1, loot: 1, hit: 3, hit_ped: 3, shove: 2, bumped: 2, crash: 2, fight: 2, stolen: 3, ride_nopay: 3, punched: 3, wake: 3, win: 3, idle: 0, call: 0, hawk: 0, station: 0, traffic: 0, ad: 0, news: 0, tea_talk: 0, jam: 0, flyover: 0, ride: 0, metro: 0, broke: 0 }, AGAIN = { idle: 16, call: 14, hawk: 20, chase: 15, flee: 12, shove: 3, punched: 2, hit: 2, near_miss: 14, warn: 20, jam: 150, flyover: 240, ride: 90, metro: 120, broke: 240, fight: 9, scared: 4, hurt: 20, loot: 14, aim: 16, gun: 9, shoot: 7 }, RADIO = ['station', 'traffic', 'ad', 'news', 'call'];
/** Lines the game needs (work, passengers, tea, the law): never held back. Everything else shares one long pause (Voice.rest), longer at the wheel; whoever is hurt meanwhile only shouts. */
const MUST = /^(bus_|ride_(ok|no|arrive|tip|nopay)|tea_|busted|bag|win|wake)/, PAUSE = { foot: 13, drive: 26 };
export class Voice {
  constructor(g) { this.g = g; this.by = {}; for (const l of LINES) ((this.by[l.file] ??= {})[l.event] ??= []).push(l); this.idx = VOICE?.index || {}; this.bytes = VOICE?.data; this.last = new Map(); this.said = new Map(); this.when = new Map(); /* line -> when it was last heard */ this.buf = new Map(); this.busy = 0; this.rank = -1; this.live = null; this.tk = 0; this.idleT = 8; this.rjT = 9; this.rjN = 0; this.stars = 0; this.cop = null; this.was = ''; this.stT = 0; this.slowT = 0; this.meT = 60; this.calm = 40; this.rest = 0; this.pos = { model: 'police', x: 0, y: 0, z: 0 }; }
  /** Say something for an event. who: a person, a vehicle or the player. Returns the line, or null when it stays quiet. */
  say(ev, who, vt) {
    const g = this.g, P = g.player; if (!who) return null; const me = who === P, rj = who.model === 'radio', at = who.c || who; if (!me && !rj && (Math.hypot(at.x - P.x, at.z - P.z) > 26 || Math.abs((at.y ?? P.y) - P.y) > 6)) return null;
    if (SMALL.has(ev) && g.time < this.calm) return null; const f = me ? '12_hero' : vt ? CAR[vt] || '04_young_man' : who.type ? CAR[who.type] || '04_young_man' : WHO[who.model] || '04_young_man', E = this.by[f]; if (!E) return null; const L = E[ev] || ((ev === 'shove' || ev === 'punched') && TOUCH[f] ? TOUCH[f].flatMap(q => E[q] || []) : E[ALT[ev]]); if (!L?.length) return null;
    const r = RANK[ev] ?? (ev.startsWith('ride') || ev.startsWith('steal') ? 2 : 1), k = f + ev; if (this.busy > g.time && r <= this.rank && !(r === 3 && this.busy - g.time < 1)) return null; if ((this.last.get(k) || 0) > g.time) return null; const free = MUST.test(ev); if (!free && !rj && g.time < this.rest) return null;
    // recorded lines first, never the same one twice in a row
    const has = L.filter(l => this.idx[l.file + ':' + l.n]), S = has.length ? has : L; if (rj && !has.length) return null; const l = this.next(k, S, HURT.has(ev) && !me); if (!l) return null; const dur = 1.1 + l.text.length * 0.05; this.when.set(l, g.time); this.last.set(k, g.time + (AGAIN[ev] || (me ? 7 : 3)) * (L.length < 2 && (ev === 'shove' || ev === 'punched') ? 3 : 1)); this.busy = g.time + dur; this.rank = r; this.calm = SMALL.has(ev) ? g.time + dur + 80 + Math.random() * 60 : Math.max(this.calm, g.time + dur + 30); if (!free) this.rest = g.time + dur + (P.st === 'drive' ? PAUSE.drive : PAUSE.foot); g.lastLine = NAME[f] + ': ' + l.text; g.lastEvent = ev; this.play(l, me || rj ? null : at, rj, NAME[f], dur); return l;
  }
  /** All lines of a kind are heard once, in any order, before one comes back; then not the last one first. */
  next(k, S, hurt) { const T = this.g.time; if (hurt) { S = S.filter((l) => T - (this.when.get(l) ?? -99) > 40); if (!S.length) return null; } let u = this.said.get(k); if (!u) this.said.set(k, u = []); let F = S.filter((l) => !u.includes(l)); if (!F.length) { const last = u[u.length - 1]; u.length = 0; F = S.length > 1 ? S.filter((l) => l !== last) : S; } const l = F[(Math.random() * F.length) | 0]; u.push(l); return l; }
  async play(l, at, rj, name, dur) {
    const g = this.g, a = g.audio, key = l.file + ':' + l.n, r = this.idx[key], id = (this.id = (this.id || 0) + 1); let b = null;
    if (r && a?.voice && a.ctx) { b = this.buf.get(key); if (!b) try { b = await a.decode(this.bytes.subarray(r[0], r[0] + r[1])); this.buf.set(key, b); if (this.buf.size > (g.Q.low ? 12 : 30)) this.buf.delete(this.buf.keys().next().value); } catch { b = null; } if (id !== this.id) return; }
    if (this.live) { a.voiceEnd(this.live); this.live = null; } if (b) { dur = b.duration; this.live = a.voice(b, at, rj); if (this.live) { this.busy = g.time + dur + 0.25; this.live.until = this.busy; } } g.ui?.subtitle?.(name, l.text, Math.min(8, dur + 0.5));
  }
  /** Somebody is touched or hit: a line, or a short shout when his line was just used or another voice is more important. */
  touch(ev, p) { const g = this.g; if (this.say(ev, p)) return true; if (g.time > (this.ohT || 0)) { this.ohT = g.time + 0.9; g.sfx(p.woman ? 'shout_f' : 'shout_m', p.c, ev === 'shove' ? 0.4 : 0.8); } return false; }
  after(t, ev, who, vt) { this.g.after(t, () => this.say(ev, who, vt)); }
  /** Strangers are silent until the player touches them. What is left here: the police on duty, the radio host, the hero himself, and whoever is bumped into. */
  step(dt) {
    const g = this.g, P = g.player, T = g.time, S = g.police.stars; if (this.live) { if (T > this.live.until) this.live = null; else if (this.live.at) g.audio.voiceMove(this.live); } if ((this.tk -= dt) > 0) return; this.tk = 0.25; const quiet = this.busy < T, foot = P.st === 'foot', near = (o, r) => (o.x - P.x) ** 2 + (o.z - P.z) ** 2 < r * r;
    // the law
    if (S && !this.stars) this.after(2.6, 'police', P); if (!S && this.stars && !P.dead && !g.locked) { if (this.cop) { const q = this.pos; q.x = P.x + (this.cop.x - P.x) * 0.25; q.z = P.z + (this.cop.z - P.z) * 0.25; const d = Math.hypot(q.x - P.x, q.z - P.z); if (d > 20) { q.x = P.x + (q.x - P.x) * 20 / d; q.z = P.z + (q.z - P.z) * 20 / d; } this.say('lost', q); } this.after(3.4, 'escape', P); this.cop = null; } this.stars = S; if (P.dead || g.locked) return;
    if (S) { for (const m of g.police.men) if (m.st === 'cop') { this.cop = m.c; if (quiet && near(m.c, 16) && Math.random() < 0.3) this.say('chase', m); break; } if (!g.police.men.length && g.police.units[0]) { this.cop = g.police.units[0]; if (quiet && near(this.cop, 22) && Math.random() < 0.2) this.say('chase', this.cop); } }
    if (quiet && !S) this.hero(P);
    // the radio host, while the player sits in a car with the radio on
    const R = g.audio?.radio; if (P.st === 'drive' && R && R.current >= 0) { if ((this.rjT -= 0.25) < 0) { if (quiet && !S && this.say(RADIO[this.rjN++ % 5], RJ)) this.rjT = 260 + Math.random() * 120; else this.rjT = 4; } } else this.rjT = Math.max(this.rjT, 45);
    // whoever gets shoved turns round and says so, even if somebody else is chatting
    { const p = g.peds.touched; g.peds.touched = null; if (foot && p && !p.gone && p.st !== 'down' && p.st !== 'flee' && p.st !== 'fight' && !p.cop && !p.keep && (p.oiT || 0) < T) { p.oiT = T + 6; if (p.st === 'walk' || p.st === 'idle') { p.st = 'idle'; p.t = 2.2; p.c.clip = 'talk'; p.c.yaw = Math.atan2(-(P.x - p.c.x), -(P.z - p.c.z)); } if (this.touch('shove', p)) return; } }
    if (quiet && foot) this.tea(P);
  }
  /** The player's own remarks: in a jam, on the flyover, in the back of a rickshaw, on the metro, when broke. */
  hero(P) {
    if (P.st !== this.was) { this.was = P.st; this.stT = 0; } this.stT += 0.25; const v = Math.abs(P.speed || 0); this.slowT = P.st === 'drive' && v < 0.6 && this.g.cars.near(P.x - Math.sin(P.car.yaw) * 6, P.z - Math.cos(P.car.yaw) * 6, 4) ? this.slowT + 0.25 : 0;
    if (this.slowT > 9 && this.say('jam', P)) return; if (P.st === 'drive' && P.y > 4.5 && v > 13 && this.say('flyover', P)) return; if (P.st === 'ride' && this.stT === 6 && v > 2 && this.say('ride', P)) return; if (P.st === 'metro' && this.stT === 5 && this.say('metro', P)) return;
    if (P.st === 'foot' && (this.meT -= 0.25) < 0) { this.meT = 320 + Math.random() * 180; this.say(P.money < 20 ? 'broke' : 'idle', P); }
  }
  /** At the tea stall: served, some gossip, goodbye. */
  tea(P) { const t = this.stall; if (!t) return; if (Math.hypot(t.x - P.x, t.z - P.z) > 4.5) { this.stall = null; if (t.paid) this.say('tea_bye', t); } else if (!t.paid && P.money < t.money) { t.money = P.money; t.paid = true; this.say('tea_give', t); t.talk = this.g.time + 6; } else if (t.talk && t.talk < this.g.time) { t.talk = 0; this.say('tea_talk', t); } }
  sit(kind, x, z) { const who = { model: 'tea_seller', x, y: 0, z, money: this.g.player.money, paid: false, talk: 0 }; if (kind === 'tea') { this.stall = who; this.say('tea_ask', who); } }
}
const RJ = { model: 'radio', x: 0, z: 0 };
