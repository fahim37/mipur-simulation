// Third round of voice lines for the characters that exist: touched, hit, fighting back, a gun pointed at them. node tools/voice/round3.mjs writes docs/voice/round3/<name>.txt (to paste), index.html (the same with copy buttons) and round3.json (what each line is for).
import { writeFileSync, mkdirSync, readFileSync } from 'node:fs'; import path from 'node:path'; import { fileURLToPath } from 'node:url'; const here = path.dirname(fileURLToPath(import.meta.url)), D = path.join(here, '../../docs/voice/round3');
const P = [
['04_young_man', 'পাড়ার ভাই', 'Same voice as before', 1, `
shove|[annoyed] ওই ভাই! রাস্তা কি আপনের একলার?
shove|[sarcastic] আরে গায়ে পড়েন ক্যান? প্রেম করবেন নাকি?
punched|[angry] ওই! আমারে মারলি? জানোস আমি কার ছোট ভাই?
punched|[angry] আমার চুলের জেল নষ্ট করছোস! এইবার তুই শ্যাষ!
punched|[laughs] এইডা ঘুষি? মশা মারলি নাকি?
fight|[shouts] আয়! আইজকা তোরে মিরপুরের ম্যাপ দেখামু!
scared|[scared] ভাই ভাই! ঠান্ডা মাথা! আমি তো আপনের ফ্যান!`],
['01_rickshaw_mama', 'রিকশা মামা', 'Same voice as before', 1, `
shove|[annoyed] ওই মামা! রিকশা ছাড়াই ধাক্কা মারেন?
shove|আস্তে মামা! শইলডা পুরান, গ্যারান্টি নাই!
punched|[angry] ওই! মুখ থাকতে হাতে কথা কস ক্যান?
punched|[angry] আমারে মারলি? এই পায়ে দিনে চল্লিশ মাইল প্যাডেল মারি!
fight|[angry] আয়! এক লাত্থিতে গাবতলী পাঠামু, ভাড়া লাগবো না!
scared|[scared] মামা মামা! সিটের নিচে একশো ট্যাকা আছে, লন!`],
['05_old_chacha', 'পাড়ার চাচা', 'Same voice as before', 1, `
shove|[annoyed] ওই ছোকরা! মুরুব্বি চোখে পড়ে না?
shove|[sighs] আমাগো আমলে মানুষ সালাম দিতো, এখন ধাক্কা দেয়!
punched|[angry] মুরুব্বির গায়ে হাত! খাড়া, লাঠিটা লইয়া আহি!
punched|[crying] ও মা রে! আমার বাঁধানো দাঁত কই গেল?
fight|[angry] আয় দেখি! জোয়ানকালে কুস্তিতে সেকেন্ড হইছিলাম!
scared|[scared] বাবা, ওইটা নামাও! আমার প্রেশারের ওষুধ বাসায়!`],
['06_apa', 'আপা', 'Same voice as before', 1, `
shove|[annoyed] উফ! ইস্ত্রি করা জামা!
shove|[sarcastic] ধাক্কা না দিয়ে সালাম দিলেও চলতো!
punched|[angry] আমি কারাতে ব্রাউন বেল্ট! আজকে তোর পরীক্ষা!
punched|[shouts] এই! আমার ব্যাগে কিন্তু ইট আছে!
fight|[angry] আয়! আজকে অফিসের সব রাগ তোর উপর!
scared|[scared] প্লিজ! ব্যাগ নেন, শুধু চার্জারটা রাখেন!`],
['07_khala', 'খালা', 'Same voice as before', 1, `
shove|[angry] ওই! চোখ কি বাজারে থুইয়া আইছস?
shove|[annoyed] সর সর! হাতে গরম ডাইল!
punched|[angry] আমারে মারলি? সাত ভাইয়ের এক বইন আমি!
punched|[shouts] খুন্তি দে! কেউ একটা খুন্তি দে আমারে!
fight|[angry] আইজকা তোরে কাপড়ের মতন আছড়ামু!
scared|[scared] ওরে বাবা! নে নে, বাজারের ব্যাগ নে, ইলিশ আছে!`],
['08_rich_uncle', 'বড়লোক আঙ্কেল', 'Same voice as before', 1, `
shove|[annoyed] এক্সকিউজ মি! এই স্যুটের দাম জানো?
shove|[angry] ডোন্ট টাচ মি! আমার ড্রাইভার কই?
punched|[surprised] আমারে মারলা? আমারে? সবার সামনে?
punched|[shouts] আমার উকিলকে ফোন দাও! না, দুইজনকেই ফোন দাও!
fight|[angry] কলেজে বক্সিং করছি! একবার! টিভিতে দেখছি!
scared|[scared] ওকে ওকে! ক্যাশ না কার্ড? বিকাশ আছে!`],
['12_hero', 'হিরো (তুমি)', 'Same voice as before', 2, `
fight|[laughs] আস্তে ভাই, শার্টটা ধার করা!
fight|এইটা ওয়ার্ম আপ ছিল। এখন শুরু।
hurt|[groans] উফ! ওই, নাকে না!
loot|[laughs] ধন্যবাদ! রসিদ লাগবো না।
loot|[curious] এতটুকু? ভাই, তোমারও তো দিন খারাপ!
aim|[calm] হাত উপরে। আস্তে। আমিও নতুন।`],
['10_police', 'পুলিশ', 'Same voice as before', 2, `
gun|[shouts] ওই! ওইটা কি আসল? ফালা! ফালা বন্দুক!
shoot|[angry] খাড়া কইতাছি! আমার চশমা নাই, কিন্তু গুলি আছে!
punched|[angry] পুলিশের গায়ে হাত! এইটার আলাদা ফরম আছে!
chase|[breathing heavily] গাড়িতে ওঠ! ধাক্কা দে, স্টার্ট নেয় না!
chase|[angry] পালাবি কই? সামনে মিরপুর দশের জ্যাম!`],
];
mkdirSync(D, { recursive: true }); const old = JSON.parse(readFileSync(path.join(here, 'lines.json'), 'utf8')), next = {}; for (const l of old) next[l.file] = Math.max(next[l.file] || 0, l.n); const out = [], esc = (s) => s.replace(/&/g, '&amp;').replace(/</g, '&lt;'); let html = '', nr = 0;
const HEAD = { 1: 'People on the street', 2: 'You and the police' }; let part = 0;
for (const [file, bn, voice, pr, body] of [...P].sort((a, b) => a[3] - b[3])) {
  const L = body.trim().split('\n').map(l => { const i = l.indexOf('|'); return [l.slice(0, i), l.slice(i + 1)]; }), name = `${String(++nr).padStart(2, '0')}__${file}_3`, txt = L.map(l => l[1]).join('\n\n[long pause]\n\n'); let n = next[file] || 0;
  for (const [event, t] of L) out.push({ file, n: ++n, event, text: t.replace(/\[[^\]]*\]\s*/g, ''), take: 3 }); writeFileSync(path.join(D, name + '.txt'), txt + '\n');
  if (pr !== part) { part = pr; html += `<h2>${HEAD[pr]}</h2>`; } const isNew = voice.startsWith('NEW VOICE. '); html += `<section><header><div><b>${nr}. ${bn}</b>${isNew ? '<i>new voice</i>' : ''}<p>${esc(voice.replace('NEW VOICE. ', ''))}</p><p>${L.length} lines. Save the audio as <code>${file}_3.mp3</code></p></div><button>Copy</button></header><textarea readonly rows="8">${esc(txt)}</textarea></section>`;
}
writeFileSync(path.join(D, 'round3.json'), '[\n' + out.map(l => ' ' + JSON.stringify(l)).join(',\n') + '\n]\n');
writeFileSync(path.join(D, 'index.html'), `<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Gyanjam voices, round 3</title><style>body{font:16px/1.5 system-ui,"Noto Sans Bengali",sans-serif;max-width:820px;margin:0 auto;padding:24px 16px 80px;background:#f6f5f1;color:#1d211f}h1{font-size:26px;margin:0 0 8px}h2{font-size:19px;margin:36px 0 10px}ol{padding-left:22px}section{background:#fff;border:1px solid #dcd9d0;border-radius:8px;padding:14px;margin:12px 0}header{display:flex;gap:12px;justify-content:space-between;align-items:flex-start}header b{font-size:18px}header i{font-style:normal;font-size:13px;background:#0b6a4c;color:#fff;border-radius:4px;padding:2px 7px;margin-left:8px}p{margin:2px 0;color:#4b524e}textarea{width:100%;box-sizing:border-box;margin-top:10px;font:15px/1.6 "Noto Sans Bengali",system-ui,sans-serif;border:1px solid #dcd9d0;border-radius:6px;padding:10px;background:#fbfaf7;color:inherit}button{font:600 15px system-ui;min-width:92px;padding:10px 14px;border:0;border-radius:6px;background:#0b6a4c;color:#fff;cursor:pointer}button.ok{background:#4b524e}code{background:#efede6;padding:1px 5px;border-radius:4px}</style>
<h1>Gyanjam voices, round 3</h1><p>${out.length} new lines, ${nr} characters. They play when you bump into somebody, hit him or point a gun at him.</p>
<ol><li>ElevenLabs, model <b>Eleven v4</b>, language <b>Bengali</b>, stability low. Use the same voice as before for each character.</li><li>Press Copy, paste, generate. Keep every <code>[long pause]</code>: the lines are cut apart there. Keep the order.</li><li>Save the audio with the name shown and put it into <code>mirpur-city/assets/voice/raw/</code>.</li><li>If a tag like <code>[angry]</code> is spoken aloud, delete that tag and generate again. Change any word that sounds wrong.</li></ol>${html}
<script>document.querySelectorAll('section').forEach(function(s){var b=s.querySelector('button'),t=s.querySelector('textarea');b.onclick=function(){t.select();var ok=function(){b.textContent='Copied';b.className='ok'};if(navigator.clipboard&&window.isSecureContext)navigator.clipboard.writeText(t.value).then(ok,function(){document.execCommand('copy');ok()});else{document.execCommand('copy');ok()}}})</script></html>`);
console.log(nr, 'characters,', out.length, 'lines'); for (const [f, , , p, b] of P) console.log(p, f, b.trim().split('\n').length, 'lines', b.replace(/\[[^\]]*\]/g, '').length, 'letters');
