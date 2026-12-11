#!/usr/bin/env python3
"""Confere cada capítulo: caracteres fora do vocabulário, palavras novas usadas, revisão, e preenche o glossário."""
import csv, re, sys
from pathlib import Path
root = Path(__file__).parent
def load(f): return list(csv.DictReader(open(f, encoding='utf-8'), delimiter='\t'))
known = {r['hanzi'] for r in load(root/'vocab_base.tsv')}
names = set('林风小月青云宗黑月宗陈林雪星石咚砰王大山张小花雨高飞冷心')
prev_new = set()
for tsv in sorted(root.glob('vocab_texto*.tsv'), key=lambda p: (0 if 'base' in p.stem else 1, int(re.sub(r'\D', '', p.stem) or 0))):
    n = tsv.stem.replace('vocab_', ''); md = root/'textos'/f'{n}.md'
    rows = load(tsv); new = [r['hanzi'] for r in rows]
    s = md.read_text(encoding='utf-8')
    body = s.split('## 生词')[0]
    zh = ''.join(l for l in body.splitlines() if re.search(r'[一-鿿]', l) and not l.startswith(('>', '#', '**D')))
    plain = zh.replace('*', '')
    han = [c for c in plain if '一' <= c <= '鿿']
    chars_known = set(''.join(known | set(new)))
    miss = sorted(set(han) - chars_known - names)
    unused = [w for w in new if w not in plain and w not in ('倒茶',)]
    review = sorted(w for w in prev_new if w in plain)
    print(f'{n}: {len(han)} caracteres | novas {len(new)} | fora do vocab: {miss} | não usadas: {unused} | revisão de capítulos anteriores: {len(review)}')
    if '<!--GLOSS-->' in s:
        tbl = '| Caractere | Pinyin | Significado |\n|---|---|---|\n' + '\n'.join(f"| {r['hanzi']} | {r['pinyin']} | {r['significado']} |" for r in rows)
        md.write_text(s.replace('<!--GLOSS-->', tbl), encoding='utf-8')
    known |= set(new); prev_new |= set(new)
