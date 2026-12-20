#!/usr/bin/env python3
"""Grava o áudio natural do site (voz neural Xiaoxiao do Azure) em MP3.

Uso:
    pip install azure-cognitiveservices-speech
    export AZURE_SPEECH_KEY=...        # chave do recurso Speech (nunca salve no repositório)
    export AZURE_SPEECH_REGION=eastus  # opcional, padrão eastus
    python gerar_audio.py              # grava tudo o que ainda falta
    python gerar_audio.py texto661     # só um capítulo
    python gerar_audio.py palavras     # só as palavras

Cada capítulo vira UMA requisição ao Azure; o script usa as marcas de tempo de
cada palavra (WordBoundary) para saber onde começa cada frase:
    site/audio/t/<textoNN>.mp3   (capítulo inteiro, tocado sem pausas)
    site/audio/t/<textoNN>.json  (segundo em que começa cada frase + fim do áudio)
    site/audio/w/<palavra>.mp3   (uma gravação por palavra)
No fim, regrava site/audio/audio.js, a lista do que tem gravação.
Precisa de ffmpeg no PATH. Plano gratuito (F0): 500 mil caracteres por mês,
e cada caractere chinês conta como 2.
"""
import json, os, re, subprocess, sys, tempfile, threading, time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from xml.sax.saxutils import escape

import azure.cognitiveservices.speech as sp

ROOT = Path(__file__).parent
SITE = ROOT / 'site'
AUD = SITE / 'audio'
VOICE = 'zh-CN-XiaoxiaoNeural'
HEAD = f'<speak version="1.0" xmlns="http://www.w3.org/2001/10/synthesis" xml:lang="zh-CN"><voice name="{VOICE}">'
BATCH_WORDS = 150

def load():
    s = (SITE / 'words.js').read_text(encoding='utf-8')
    W = json.loads(re.search(r'window\.WORDS = (.*);\n', s).group(1))
    T = json.loads(re.search(r'window\.TEXTS = (.*);\n', s).group(1))
    return W, T

_lock, _last = threading.Lock(), [0.0]
def pace():  # plano F0: no máximo 20 requisições por minuto
    with _lock:
        w = 3.2 - (time.time() - _last[0])
        if w > 0: time.sleep(w)
        _last[0] = time.time()

class QuotaError(Exception): pass

def synth(items, raw):
    body, offs, pos = '', [], len(HEAD)
    for it in items:
        e = escape(it)
        offs.append((pos, pos + len(e))); body += e + '\n'; pos += len(e) + 1
    ssml = HEAD + body + '</voice></speak>'
    for attempt in range(5):
        pace()
        cfg = sp.SpeechConfig(subscription=os.environ['AZURE_SPEECH_KEY'], region=os.environ.get('AZURE_SPEECH_REGION', 'eastus'))
        cfg.set_speech_synthesis_output_format(sp.SpeechSynthesisOutputFormat.Audio24Khz96KBitRateMonoMp3)
        syn = sp.SpeechSynthesizer(speech_config=cfg, audio_config=None)
        wb = []
        syn.synthesis_word_boundary.connect(lambda e: wb.append((e.text_offset, e.audio_offset / 1e7, e.duration.total_seconds())))
        r = syn.speak_ssml_async(ssml).get()
        if r.reason == sp.ResultReason.SynthesizingAudioCompleted:
            Path(raw).write_bytes(r.audio_data); return offs, wb
        msg = f'{r.cancellation_details.reason} {r.cancellation_details.error_details}'
        print('  erro:', msg[:200])
        if 'quota' in msg.lower() or '403' in msg or '401' in msg:
            raise QuotaError(msg)
        time.sleep(20 * (attempt + 1))
    raise RuntimeError('falhou depois de 5 tentativas')

def encode(src, dst, s0=None, dur=None):
    cmd = ['ffmpeg', '-v', 'error', '-y'] + (['-ss', f'{s0:.3f}', '-t', f'{dur:.3f}'] if s0 is not None else []) + ['-i', src]
    if s0 is not None: cmd += ['-af', f'afade=t=in:d=0.02,afade=t=out:st={max(0, dur - 0.05):.3f}:d=0.05']
    subprocess.run(cmd + ['-ac', '1', '-ar', '24000', '-c:a', 'libmp3lame', '-b:a', '32k', str(dst)], check=True)

def bounds_of(offs, wb):
    spans = []
    for a, b in offs:
        ws = [x for x in wb if a <= x[0] < b]
        if not ws: return None
        spans.append((ws[0][1], ws[-1][1] + ws[-1][2]))
    return [max(0, spans[0][0] - 0.15)] + [(spans[i][1] + spans[i + 1][0]) / 2 for i in range(len(spans) - 1)] + [spans[-1][1] + 0.35]

def cut(raw, offs, wb, outs):
    b = bounds_of(offs, wb)
    if not b: return False
    for i, o in enumerate(outs): encode(raw, o, b[i], b[i + 1] - b[i])
    return True

def do_text(t, tmp):
    lines = [l['h'].replace('*', '') for sec in t['sections'] for l in sec['lines']]
    (AUD / 't').mkdir(parents=True, exist_ok=True)
    mp3, js = AUD / 't' / f'{t["id"]}.mp3', AUD / 't' / f'{t["id"]}.json'
    if mp3.exists() and js.exists(): return
    raw = f'{tmp}/{t["id"]}.mp3'
    offs, wb = synth(lines, raw)
    b = bounds_of(offs, wb)
    if not b: print(t['id'], 'SEM MARCAS DE TEMPO'); return
    encode(raw, mp3, b[0], b[-1] - b[0])
    js.write_text(json.dumps([round(x - b[0], 3) for x in b]))
    print(t['id'], 'ok')

def do_words(batch, k, tmp):
    outs = [AUD / 'w' / f'{h}.mp3' for h in batch]
    if all(o.exists() for o in outs): return
    raw = f'{tmp}/w{k}.mp3'
    offs, wb = synth([h + '。' for h in batch], raw)
    print('palavras', k, 'ok' if cut(raw, offs, wb, outs) else 'SEM MARCAS DE TEMPO')

def manifest(W, T):
    t = {}
    for x in T:
        n = sum(len(s['lines']) for s in x['sections'])
        js = AUD / 't' / f'{x["id"]}.json'
        if n and js.exists() and (AUD / 't' / f'{x["id"]}.mp3').exists():
            tm = json.loads(js.read_text())
            if len(tm) == n + 1: t[x['id']] = tm
    w = [x['h'] for x in W if (AUD / 'w' / f'{x["h"]}.mp3').exists()]
    (AUD / 'audio.js').write_text('// Gerado por gerar_audio.py. Lista do áudio gravado (voz ' + VOICE + ').\n'
        f'window.AUDIO = {json.dumps({"voice": VOICE, "t": t, "w": "|".join(w)}, ensure_ascii=False)};\n', encoding='utf-8')
    print(f'audio.js: {len(t)} capítulos e {len(w)} palavras com gravação')

def main():
    W, T = load()
    arg = sys.argv[1] if len(sys.argv) > 1 else 'tudo'
    (AUD / 'w').mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory() as tmp, ThreadPoolExecutor(3) as ex:
        jobs = []
        if arg in ('tudo', 'palavras'):
            hs = [w['h'] for w in W if not (AUD / 'w' / f'{w["h"]}.mp3').exists()]
            jobs += [ex.submit(do_words, hs[i:i + BATCH_WORDS], i // BATCH_WORDS, tmp) for i in range(0, len(hs), BATCH_WORDS)]
        if arg != 'palavras':
            jobs += [ex.submit(do_text, t, tmp) for t in T if arg == 'tudo' or t['id'] == arg]
        try:
            for j in jobs: j.result()
        except QuotaError as e:
            print('Parei: cota esgotada ou chave recusada. Rode de novo no mês que vem (o script continua de onde parou).')
            for j in jobs: j.cancel()
    manifest(W, T)

if __name__ == '__main__':
    main()
