#!/usr/bin/env python3
"""Build an ayah card video. Usage: make_video.py config.json  (see SKILL.md for the config)."""
import json, os, pathlib, re, subprocess, sys, tempfile

c = json.load(open(sys.argv[1]))
FPS, LEAD, GAP, END, TAIL = 25, .5, 1.6, 1.0, 1.2
cache = pathlib.Path(os.path.expanduser('~/.cache/quran-ayah-video'))
cache.mkdir(parents=True, exist_ok=True)
F = cache / 'node_modules/@fontsource'
if not (F / 'amiri-quran').exists():
    subprocess.run(['npm', 'i', '--silent', '--prefix', str(cache), '@fontsource/amiri', '@fontsource/amiri-quran'], check=True)
num = str(c['ayah']).translate(str.maketrans('0123456789', '٠١٢٣٤٥٦٧٨٩'))


def fix(s):
    # Tanzil marks sequential tanween with a small meem that this font draws literally
    for a, b in (('\u064b', '\u08f0'), ('\u064c', '\u08f1'), ('\u064d', '\u08f2')):
        s = re.sub(a + '(\u0651?)\u06ed', b + r'\1', s)  # a shadda may sit between them
    s = re.sub(' (?=[\u06d6-\u06dc])', '', s)  # pause marks belong to the word before
    # give a dagger alef its own seat so it does not collide with neighbouring marks
    return re.sub('([بتثجحخسشصضطظعغفقكلمنهيئ]\u064e)\u0670(?=[\u0621-\u064a])', '\\1\u0640\u0670', s)


# timeline
items, t = [], LEAD


def put(d):
    global t
    s = t
    items.append((d['audio'], d['start'], d['end'], s))
    t += d['end'] - d['start']
    return s


b0 = put(c['basmala'])
b1 = t
t += .3
P = []
for i, p in enumerate(c['passes']):
    assert len(p['phrases']) == len(c['phrases']), 'each pass needs one time range per phrase'
    if i:
        t += GAP
    s = put(p)
    P.append(dict(s=s, e=t, label=p['label'], w=[[s + a - p['start'], s + b - p['start']] for a, b in p['phrases']]))
t += END
o = c['outro']
outro = put(o)
rel = lambda r: [outro + x - o['start'] for x in r]
T = dict(b=[b0, b1], P=P, name=rel(o['name']), sadaqa=rel(o['sadaqa'])[0], o=outro)
dur = round((t + TAIL) * FPS) / FPS

n = len(P)
W = (360 - 16 * (n - 1)) / n
bars = ''.join(f'<div class=bar style="width:{W}px;left:{720 - W - i * (W + 16)}px"><i></i></div>' for i in range(n))
ayah = ' '.join(f'<span class=p>{fix(x)}</span>' for x in c['phrases'])
html = f'''<!doctype html><html lang="ar" dir="rtl"><meta charset="utf-8"><style>
@font-face{{font-family:Q;src:url(file://{F}/amiri-quran/files/amiri-quran-arabic-400-normal.woff2)}}
@font-face{{font-family:A;font-weight:400;src:url(file://{F}/amiri/files/amiri-arabic-400-normal.woff2)}}
@font-face{{font-family:A;font-weight:700;src:url(file://{F}/amiri/files/amiri-arabic-700-normal.woff2)}}
*{{box-sizing:border-box;margin:0}}
body{{width:1080px;height:1350px;background:#103d3a;font-family:A;font-weight:700;color:#f8f0de;overflow:hidden;text-align:center}}
.f1,.f2{{position:absolute;inset:48px;border:3px solid #cfa75c;border-radius:30px}}
.f2{{inset:63px;border-width:1px;border-radius:16px}}
.r{{position:absolute;left:0;right:0}}
#t{{top:124px;font-size:52px;color:#e6c273}}
#b{{top:234px;font:400 50px/2.2 Q}}
#a{{position:absolute;top:360px;height:590px;left:125px;right:125px;display:flex;align-items:center;justify-content:center;font:400 80px/2.25 Q;text-wrap:balance}}
#n{{font-size:.8em;color:#e6c273;white-space:nowrap}}
#s{{top:966px;font-size:44px}}
.hr{{position:absolute;top:1066px;left:250px;right:250px;height:2px;background:#cfa75c}}
#u{{top:1076px;font-size:46px;color:#e6c273}}
#m{{top:1172px;font-size:34px;font-weight:400}}
.bar{{position:absolute;top:1244px;height:8px;border-radius:4px;background:#285c58;overflow:hidden}}
.bar i{{position:absolute;right:0;top:0;bottom:0;background:#e6c273}}
</style><div class=f1></div><div class=f2></div>
<div class=r id=t>آية اليوم للحفظ</div>
<div class=r id=b>بِسْمِ ٱللَّهِ ٱلرَّحْمَٰنِ ٱلرَّحِيمِ</div>
<div id=a><p>{ayah} <span id=n>﴿{num}﴾</span></p></div>
<div class=r id=s>صدق الله العظيم</div><div class=hr></div>
<div class=r id=u>سورة {c["surah"]} · الآية {num}</div><div class=r id=m></div>{bars}<script>
const T={json.dumps(T, ensure_ascii=False)},F=.25,cl=x=>Math.max(0,Math.min(1,x)),
on=(t,[a,b])=>Math.min(cl((t-a)/F),cl((b-t)/F)),$=q=>document.querySelector(q),$$=q=>[...document.querySelectorAll(q)],
mix=(a,b,k)=>`rgb(${{a.map((x,i)=>Math.round(x+(b[i]-x)*k))}})`,W=[248,240,222],G=[255,200,87],D=[230,194,115];
window.fit=()=>{{let z=80;while($('#a p').getBoundingClientRect().height>580&&z>30)$('#a').style.fontSize=--z+'px';return z}};
window.draw=t=>{{
$('#b').style.color=mix(W,G,on(t,T.b));
$$('.p').forEach((e,i)=>e.style.color=mix(W,G,Math.max(...T.P.map(p=>on(t,p.w[i])))));
$$('.bar i').forEach((e,i)=>e.style.width=100*cl((t-T.P[i].s)/(T.P[i].e-T.P[i].s))+'%');
const k=T.P.findLastIndex(p=>t>=p.s-.5);
$('#m').textContent=t>=T.o-.4?'اقرأها الآن من حفظك':T.P[Math.max(0,k)].label;
$('#u').style.color=mix(D,W,on(t,T.name));$('#s').style.opacity=cl((t-T.sadaqa)/F)}}</script>'''

w = pathlib.Path(tempfile.mkdtemp(prefix='ayah-'))
(w / 'v.html').write_text(html)
N = round(dur * FPS)
(w / 'r.js').write_text('''const {chromium}=require('playwright'),fs=require('fs'),[,,d,N]=process.argv;
(async()=>{const K=4,b=await chromium.launch();
await Promise.all([...Array(K).keys()].map(async k=>{const p=await b.newPage({viewport:{width:1080,height:1350}});
await p.goto('file://'+d+'/v.html');await p.evaluate(()=>{draw(0);return document.fonts.ready});
const z=await p.evaluate(()=>fit());if(!k)console.log('font',z);
for(let i=k;i<+N;i+=K){await p.evaluate(t=>draw(t),i/25);
fs.writeFileSync(d+'/'+String(i).padStart(5,'0')+'.jpg',await p.screenshot({type:'jpeg',quality:97}))}}));
await b.close()})()''')
subprocess.run(['node', str(w / 'r.js'), str(w), str(N)], check=True)

# audio: one constant gain per clip, so reciter and own voice sound equally loud
inputs, fc, meas = [], [], []
for i, (a, s, e, at) in enumerate(items):
    d = e - s
    clip = str(w / f'clip{i}.wav')  # decode to one clean format first: reciter files differ in rate, channels and timestamps
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', a, '-map', '0:a:0', '-af', f'aresample=44100:async=1:first_pts=0,atrim={s}:{e},asetpts=N/SR/TB',
                    '-ac', '1', '-ar', '44100', clip], check=True)
    inputs += ['-i', clip]
    v = subprocess.run(['ffmpeg', '-hide_banner', '-i', clip, '-af', 'ebur128=peak=true', '-f', 'null', '-'],
                       capture_output=True, text=True).stderr
    loud = float(re.findall(r'I:\s+(-?[\d.]+) LUFS', v)[-1])
    peak = float(re.findall(r'Peak:\s+(-?[\d.]+) dBFS', v)[-1])
    meas.append((loud, peak, d, at))
target = min([-17] + [l - 1.2 - p for l, p, _, _ in meas])  # loudest level every clip can reach without clipping
for i, (loud, peak, d, at) in enumerate(meas):
    fc.append(f'[{i + 1}:a]volume={target - loud:.2f}dB,afade=t=in:d=0.03,afade=t=out:st={max(0, d - .06):.3f}:d=0.06,adelay={round(at * 1000)}[x{i}]')
fc.append(''.join(f'[x{i}]' for i in range(len(items))) + f'amix=inputs={len(items)}:normalize=0:duration=longest,apad=whole_dur={dur}[o]')
out = c['out']
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-framerate', '25', '-i', str(w / '%05d.jpg'), *inputs, '-filter_complex', ';'.join(fc),
                '-map', '0:v', '-map', '[o]', '-t', str(dur), '-vf', 'scale=out_color_matrix=bt709:out_range=tv,format=yuv420p',
                '-c:v', 'libx264', '-crf', '16', '-tune', 'animation', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709',
                '-c:a', 'aac', '-b:a', '160k', '-movflags', '+faststart', out], check=True)

heard = float(subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'a', '-show_entries', 'stream=duration', '-of', 'csv=p=0', out],
                             capture_output=True, text=True).stdout)
assert abs(heard - dur) < .2, f'audio is {heard}s but video is {dur}s'
mid = [(b0 + b1) / 2] + [(q[0] + q[1]) / 2 for p in P for q in p['w']] + [sum(T['name']) / 2, T['sadaqa'] + .6]
sel = '+'.join(f'eq(n,{round(x * FPS)})' for x in mid)
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', out, '-vf', f"select='{sel}',scale=540:-1,tile=4x{-(-len(mid) // 4)}", '-frames:v', '1',
                os.path.splitext(out)[0] + '-check.png'], check=True)
print(out, dur, 's; passes start at', [round(p['s'], 2) for p in P], 'outro at', round(outro, 2))
