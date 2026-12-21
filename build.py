#!/usr/bin/env python3
"""Gera site/words.js a partir dos arquivos vocab_*.tsv e textos/*.md.

Para cada texto novo: crie vocab_textoNN.tsv e textos/textoNN.md e rode este script.
"""
import csv, json, re
from pathlib import Path

root = Path(__file__).parent
words, seen = [], set()
groups = []
for f in sorted(root.glob('vocab_*.tsv'), key=lambda p: (0 if 'base' in p.stem else 1, int(re.sub(r'\D', '', p.stem) or 0))):
    group = f.stem.replace('vocab_', '')
    groups.append(group)
    for r in csv.DictReader(open(f, encoding='utf-8'), delimiter='\t'):
        h = r['hanzi'].strip()
        if not h or h in seen:
            continue
        seen.add(h)
        words.append({'h': h, 'p': r['pinyin'].strip(), 'm': r['significado'].strip(), 'g': group})

def parse_text(md_path):
    lines = md_path.read_text(encoding='utf-8').splitlines()
    title = lines[0].lstrip('# ').strip()
    sub = lines[1].strip() if len(lines) > 1 else ''
    han = lambda t: re.search(r'[\u4e00-\u9fff]', t) is not None
    sections, extra, cur, mode, i = [], [], None, 'head', 2
    while i < len(lines):
        ln = lines[i].rstrip()
        if ln.startswith('## '):
            h = ln[3:].strip()
            if h.startswith('生词'):
                mode = 'gloss'
            elif mode in ('head', 'body') and not any(ch.isascii() and ch.isalpha() for ch in h):
                mode = 'body'; cur = {'heading': h, 'lines': []}; sections.append(cur)
            else:
                mode = 'extra'; extra.append(ln)
            i += 1; continue
        if mode == 'body' and ln and han(ln) and not ln.startswith(('>', '|', '-')):
            pin = lines[i + 1].strip() if i + 1 < len(lines) else ''
            item = {'h': ln.strip(), 'p': pin}; i += 2
            if i < len(lines) and lines[i].startswith('> '):  # tradução logo abaixo do pinyin
                item['t'] = lines[i][2:].strip(); i += 1
            cur['lines'].append(item); continue
        if mode == 'gloss' and ln.startswith('**'):
            mode = 'extra'
        if mode == 'extra' and ln.strip() != '---':
            extra.append(ln)
        i += 1
    return title, sub, sections, '\n'.join(extra).strip()

texts = []
for g in groups:
    if g == 'base':
        continue
    md = root / 'textos' / f'{g}.md'
    t = {'id': g, 'title': g, 'sub': '', 'sections': [], 'extra': ''}
    if md.exists():
        t['title'], t['sub'], t['sections'], t['extra'] = parse_text(md)
    t['words'] = [w['h'] for w in words if w['g'] == g]
    texts.append(t)

# em quais capítulos cada palavra aparece (regra dos 10 capítulos)
def plain(t): return ''.join(l['h'] for sec in t['sections'] for l in sec['lines']).replace('*', '')
bodies = {t['id']: plain(t) for t in texts}
for w in words:
    w['t'] = [tid for tid, b in bodies.items() if w['h'] in b]

out = root / 'site' / 'words.js'
out.write_text('// Gerado por build.py. Não edite à mão.\n'
               f'window.WORDS = {json.dumps(words, ensure_ascii=False)};\n'
               f'window.TEXTS = {json.dumps(texts, ensure_ascii=False)};\n', encoding='utf-8')
print(f'{len(words)} palavras, {len(texts)} textos -> {out}')

# força o navegador a baixar o words.js novo (evita cópia antiga no cache)
import hashlib
ver = hashlib.md5(out.read_bytes()).hexdigest()[:8]
idx = root / 'site' / 'index.html'
h = idx.read_text(encoding='utf-8')
h2 = re.sub(r'src="words\.js(\?v=\w+)?"', f'src="words.js?v={ver}"', h)
if h2 != h:
    idx.write_text(h2, encoding='utf-8')
