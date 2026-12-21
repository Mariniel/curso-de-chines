#!/usr/bin/env python3
"""Tradução linha a linha dos capítulos.

python3 traduzir.py listar textoNN      -> mostra as frases numeradas (as que já têm tradução vêm marcadas)
python3 traduzir.py aplicar textoNN     -> lê traducoes/textoNN.txt (uma tradução por linha, na ordem)
                                           e coloca cada uma como "> tradução" logo abaixo do pinyin
"""
import re, sys
from pathlib import Path
root = Path(__file__).parent
han = lambda t: re.search(r'[\u4e00-\u9fff]', t) is not None

def slots(lines):
    """Índices das linhas de frase do corpo, com o mesmo critério do build.py."""
    out, mode, i = [], 'head', 2
    while i < len(lines):
        ln = lines[i].rstrip()
        if ln.startswith('## '):
            h = ln[3:].strip()
            if h.startswith('生词'): mode = 'gloss'
            elif mode in ('head', 'body') and not any(c.isascii() and c.isalpha() for c in h): mode = 'body'
            else: mode = 'extra'
            i += 1; continue
        if mode == 'body' and ln and han(ln) and not ln.startswith(('>', '|', '-')):
            has = i + 2 < len(lines) and lines[i + 2].startswith('> ')
            out.append((i, has)); i += 3 if has else 2; continue
        i += 1
    return out

def main():
    cmd, tid = sys.argv[1], sys.argv[2]
    md = root / 'textos' / f'{tid}.md'
    lines = md.read_text(encoding='utf-8').splitlines()
    sl = slots(lines)
    if cmd == 'listar':
        for k, (i, has) in enumerate(sl, 1):
            print(f"{k}{'*' if has else ''}\t{lines[i].replace('**', '')}")
        return
    tr = [l.strip() for l in (root / 'traducoes' / f'{tid}.txt').read_text(encoding='utf-8').splitlines() if l.strip()]
    tr = [re.sub(r'^\d+\t', '', t) for t in tr]
    if len(tr) != len(sl):
        sys.exit(f'{tid}: {len(tr)} traduções para {len(sl)} frases')
    for (i, has), t in reversed(list(zip(sl, tr))):
        if has: lines[i + 2] = '> ' + t
        else: lines.insert(i + 2, '> ' + t)
    md.write_text('\n'.join(lines) + '\n', encoding='utf-8')
    print(f'{tid}: {len(tr)} traduções aplicadas')

if __name__ == '__main__':
    main()
