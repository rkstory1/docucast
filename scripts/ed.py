"""ed.py : small framing edits. stdin lines:  shot id | fy=.. s=.. z=.. | tag=x,y[,size]   (applies to the S() line in film.py)"""
import re, sys
L = open('film.py').read().split('\n')
for r in sys.stdin:
    if not r.strip(): continue
    c = [x.strip() for x in r.split('|')]; i = [k for k, l in enumerate(L) if l.startswith(f"S('{c[0]}'")]
    assert len(i) == 1, (c[0], i); i = i[0]; l = L[i]
    for kv in re.findall(r'(fy|fx|s|z|x)=(\[[^\]]*\]|[-.\d]+)', c[1]):
        k, v = kv
        pat = rf"(, {k}=)(\[(?:[^\[\]]|\[[^\]]*\])*\]|[-.\d]+)(?=[,)])"
        m = list(re.finditer(pat, l))
        if m: m = m[-1]; l = l[:m.start(2)] + v + l[m.end(2):]
        else:
            j = l.rindex(')'); l = l[:j] + f', {k}={v}' + l[j:]
    if len(c) > 2 and c[2].startswith('tag='):
        v = ', '.join(c[2][4:].split(','))
        l = re.sub(r"tag=tagi\(('[^']*'|\"[^\"]*\"), ('[^']*')[^)]*\)", lambda m: f"tag=tagi({m[1]}, {m[2]}, {v})", l, count=1)
    L[i] = l
open('film.py', 'w').write('\n'.join(L))
