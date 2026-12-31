#!/usr/bin/env python3
"""Independent local check. Usage: transcribe.py audio_or_video [start-end ...]
Prints duration, pauses and the recognised words. It cannot judge diacritics or tajweed."""
import importlib.util, os, pathlib, re, subprocess, sys

if not importlib.util.find_spec('sherpa_onnx'):
    subprocess.run([sys.executable, '-m', 'pip', 'install', '-q', 'sherpa-onnx', 'numpy'], check=True)
import numpy as np
import sherpa_onnx

cache = pathlib.Path(os.path.expanduser('~/.cache/quran-ayah-video'))
cache.mkdir(parents=True, exist_ok=True)
M = cache / 'sherpa-onnx-whisper-small'
if not (M / 'small-tokens.txt').exists():
    tar = cache / 'whisper-small.tar.bz2'
    subprocess.run(['curl', '-sSfL', '-o', str(tar), 'https://github.com/k2-fsa/sherpa-onnx/releases/download/asr-models/sherpa-onnx-whisper-small.tar.bz2'], check=True)
    subprocess.run(['tar', 'xjf', str(tar), '-C', str(cache)], check=True)
f = sys.argv[1]
raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', f, '-f', 's16le', '-ar', '16000', '-ac', '1', '-'], capture_output=True, check=True).stdout
x = np.frombuffer(raw, np.int16).astype('float32') / 32768
total = len(x) / 16000
e = subprocess.run(['ffmpeg', '-hide_banner', '-i', f, '-vn', '-af', 'silencedetect=-35dB:d=0.2', '-f', 'null', '-'], capture_output=True, text=True).stderr
print('duration', round(total, 2))
print('pauses', list(zip(re.findall(r'silence_start: (-?[\d.]+)', e), re.findall(r'silence_end: ([\d.]+)', e))))
r = sherpa_onnx.OfflineRecognizer.from_whisper(encoder=str(M / 'small-encoder.int8.onnx'), decoder=str(M / 'small-decoder.int8.onnx'),
                                               tokens=str(M / 'small-tokens.txt'), language='ar', num_threads=4)
for a in sys.argv[2:] or [f'{i}-{min(i + 28, total):.2f}' for i in range(0, int(total) + 1, 28)]:
    p, q = map(float, a.split('-'))
    st = r.create_stream()
    st.accept_waveform(16000, x[int(p * 16000):int(q * 16000)])
    r.decode_stream(st)
    print(a, st.result.text.strip())
