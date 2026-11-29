#!/usr/bin/env python3
"""Drops CSS selectors whose classes/ids appear in none of the given html files. usage: pruneCss.py out.css in.css page1.html ..."""
import re, sys
out, css, pages = sys.argv[1], sys.argv[2], sys.argv[3:]
text = ''.join(open(p, encoding='utf-8').read() for p in pages)
words = set(re.findall(r'[A-Za-z0-9_-]+', text))
def alive(sel):
    for m in re.finditer(r'[.#]([A-Za-z_][\w-]*)', re.sub(r'\[[^\]]*\]|:[\w-]+\([^)]*\)', '', sel)):
        if m.group(1) not in words: return False
    return True
def parse(s, i=0, depth=0):
    res = []
    buf = ''
    while i < len(s):
        c = s[i]
        if c == '/' and s[i:i+2] == '/*':
            j = s.index('*/', i) + 2; res.append(('c', s[i:j])); i = j; continue
        if c == '{':
            head = buf.strip(); buf = ''
            if head.startswith('@media') or head.startswith('@supports') or head.startswith('@keyframes') or head.startswith('@-webkit-keyframes'):
                inner, i = parse(s, i + 1, depth + 1)
                res.append(('at', head, inner))
            else:
                j = i + 1; d = 1
                while d:
                    d += (s[j] == '{') - (s[j] == '}'); j += 1
                res.append(('r', head, s[i+1:j-1])); i = j; continue
            continue
        if c == '}' and depth: return res, i + 1
        if c == ';' and depth == 0 and buf.strip().startswith('@'):
            res.append(('x', buf.strip() + ';')); buf = ''; i += 1; continue
        buf += c; i += 1
    return res, i
USED = set()
def emit(items, final=False):
    o = []
    for it in items:
        if it[0] == 'c': continue
        if it[0] == 'x': o.append(it[1]); continue
        if it[0] == 'r':
            sels = [x.strip() for x in it[1].split(',') if x.strip()]
            keep = [x for x in sels if alive(x)]
            if keep:
                o.append(', '.join(keep) + ' {' + it[2] + '}')
                USED.update(re.findall(r'[\w-]+', ' '.join(re.findall(r'animation[\w-]*\s*:[^;]*', it[2]))))
        elif it[0] == 'at':
            if 'keyframes' in it[1]:
                name = it[1].split()[-1]
                if final and name in USED: o.append(it[1] + ' {' + ''.join(x[1] + ' {' + x[2] + '}' for x in it[2] if x[0] == 'r') + '}')
            else:
                inner = emit(it[2], final)
                if inner.strip(): o.append(it[1] + ' {\n' + inner + '\n}')
    return '\n'.join(o)
items, _ = parse(open(css, encoding='utf-8').read())
n0 = len(open(css, encoding='utf-8').read())
emit(items)
res = emit(items, True)
open(out, 'w', encoding='utf-8').write(res + '\n')
print(css, n0, '->', len(res))
