# Writes dist/voices.html: every finished line with its own play button (original and fixed). Run after: node tools/voice/cut.mjs --keep
import base64, glob, html, json, os, subprocess
N = {'01': 'রিকশা মামা', '02': 'বাস হেল্পার', '03': 'সিএনজি মামা', '04': 'পাড়ার ভাই', '05': 'চাচা', '06': 'আপা', '07': 'খালা', '08': 'বড়লোক আঙ্কেল', '09': 'বাইক ভাই', '10': 'পুলিশ', '11': 'চা মামা', '12': 'হিরো', '13': 'রেডিও আরজে'}
def mp3(*a): return 'data:audio/mpeg;base64,' + base64.b64encode(subprocess.run(['ffmpeg', '-v', 'error', *a, '-ac', '1', '-b:a', '64k', '-f', 'mp3', '-'], capture_output=True, check=True).stdout).decode()
S = []
for p in sorted(glob.glob('tools/voice/plans/*.json')):
    P = json.load(open(p, encoding='utf8')); k = os.path.basename(p)[:-5]; R = ''
    for q in P['lines']:
        R += f'<li><span class="n">{q["n"]}</span><p>{html.escape(q["text"])}</p><button data-a="{mp3("-i", f"assets/voice/tmp/{k}/{q["n"]}.wav")}">নতুন</button><button class="o" data-a="{mp3("-ss", str(max(0, q["a"] - .05)), "-to", str(q["b"] + .12), "-i", "assets/voice/raw/" + P["raw"])}">আগের</button></li>'
    S.append(f'<section><h2>{N[k[:2]]}</h2><button class="all">সব শোনো</button><ol>{R}</ol></section>')
open('dist/voices.html', 'w', encoding='utf8').write('''<!doctype html><html lang="bn"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>ভয়েস যাচাই</title><style>
body{margin:0;background:#f4f1ea;color:#1d1b18;font:17px/1.5 "Nirmala UI","Noto Sans Bengali",sans-serif}main{max-width:780px;margin:auto;padding:28px 16px 80px}h1{margin:0 0 4px;font-size:28px}section{margin-top:34px;display:grid;grid-template-columns:1fr auto;align-items:center}h2{margin:0;font-size:21px}ol{grid-column:1/-1;list-style:none;margin:8px 0 0;padding:0;border-top:1px solid #cfc8b8}li{display:flex;gap:10px;align-items:center;padding:9px 0;border-bottom:1px solid #ddd6c7}p{flex:1;margin:0}.n{width:22px;color:#6d6658}button{font:inherit;font-size:15px;min-height:38px;padding:4px 14px;border:1px solid #14614a;border-radius:6px;background:#14614a;color:#fff;cursor:pointer}button.o,button.all{background:none;color:#14614a}button.on{background:#b3401f;border-color:#b3401f;color:#fff}button:focus-visible{outline:3px solid #e0a020}@media(max-width:560px){li{flex-wrap:wrap}p{flex:1 1 80%}}
</style><main><h1>ভয়েস যাচাই</h1><div>কোনো লাইন ঠিক না লাগলে চরিত্রের নাম আর নম্বরটা বলো, যেমন “চাচা ৩”।</div>''' + ''.join(S) + '''</main><script>
const A=new Audio();let on=null,Q=[];const play=b=>{on?.classList.remove('on');on=b;b.classList.add('on');A.src=b.dataset.a;A.play()};A.onended=()=>{on?.classList.remove('on');on=null;const n=Q.shift();if(n)setTimeout(()=>play(n),350)};
document.onclick=e=>{const b=e.target.closest('button');if(!b)return;if(b===on){A.pause();on.classList.remove('on');on=null;Q=[];return}if(b.classList.contains('all')){Q=[...b.parentNode.querySelectorAll('li button:not(.o)')];play(Q.shift())}else{Q=[];play(b)}};
</script></html>''')
print('dist/voices.html', os.path.getsize('dist/voices.html') // 1024, 'KB')
