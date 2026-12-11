#!/usr/bin/env python3
"""Acompanha a regra dos 10 capítulos e sugere as palavras do próximo capítulo.

Uso: python3 tracker.py [N]   (N = número do capítulo a planejar; padrão = próximo)
Uma palavra é considerada dominada quando aparece em 10 capítulos diferentes.
"""
import csv, re, sys, json
from pathlib import Path
root = Path(__file__).parent
REQ, NEW_PER = 10, 16

def body(md):
    s = md.read_text(encoding='utf-8').split('## 生词')[0]
    return ''.join(l for l in s.splitlines() if re.search(r'[一-鿿]', l) and not l.startswith(('>', '**D'))).replace('*', '')

chapters = sorted(root.glob('textos/texto*.md'), key=lambda p: int(re.sub(r'\D', '', p.stem)))
texts = {int(re.sub(r'\D', '', p.stem)): body(p) for p in chapters}
words = {}
for f in sorted(root.glob('vocab_*.tsv'), key=lambda p: (0 if 'base' in p.stem else 1, int(re.sub(r'\D', '', p.stem) or 0))):
    for r in csv.DictReader(open(f, encoding='utf-8'), delimiter='\t'):
        words.setdefault(r['hanzi'], f.stem.replace('vocab_', ''))
plan = list(csv.DictReader(open(root/'plano/plano_capitulos.tsv', encoding='utf-8'), delimiter='\t'))
for r in plan: words.setdefault(r['hanzi'], 'plano')

def apps(w): return [n for n, t in texts.items() if w in t]
stats = {w: apps(w) for w in words}
last = max(texts) if texts else 0
N = int(sys.argv[1]) if len(sys.argv) > 1 else last + 1

introduced = {w: a for w, a in stats.items() if a}
mastered = [w for w, a in introduced.items() if len(a) >= REQ]
learning = sorted(((w, a) for w, a in introduced.items() if len(a) < REQ and words[w].startswith('texto')), key=lambda x: (x[1][-1], len(x[1])))
new_in = {w: a for w, a in stats.items() if words[w].startswith('texto') and not a}
upcoming = [r for r in plan if words[r['hanzi']] == 'plano']
print(f'Capítulos escritos: {len(texts)} (último: {last})')
print(f'Palavras dominadas pela regra dos {REQ}: {len(mastered)} | em aprendizado: {len(learning)} | HSK 3.0 ainda não introduzidas: {len(upcoming)}')
print(f'\n== Capítulo {N}: {NEW_PER} palavras novas ==')
for r in upcoming[:NEW_PER]: print(f"  {r['hanzi']}\t{r['pinyin']}\tHSK{r['nivel']}\t{r['ingles']}")
print(f'\n== Revisão: palavras dos glossários com menos de {REQ} capítulos (nº de capítulos entre parênteses) ==')
print('  ' + '  '.join(f'{w}({len(a)})' for w, a in learning[:150]))
json.dump({'mastered_rule': mastered}, open(root/'plano/estado.json', 'w', encoding='utf-8'), ensure_ascii=False)
