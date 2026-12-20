"""local/20261220-81: collect the build and PDF evidence into one log.
Inputs are literal paths: reproduced builds under /tmp/claude-501/l81, Writer PDFs in Writer home,
committed C PDF exported at 2f3767b55."""
import hashlib
import re
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).parent
OUT = HERE / 'evidence'
OUT.mkdir(exist_ok=True)
W = Path('/Users/wongdowling/Documents/agent_paper_B-workers/writer/.writer-20261220-28')
R = Path('/tmp/claude-501/l81')
CPDF = HERE / 'c/docs/r1/proposals/paperc_icml_outline_20261213/anonymous.pdf'
pairs = [
    ('B observed non-pass', W / 'nonpass/main.pdf', R / 'bb/np/main.pdf', R / 'bb/np/main.log', R / 'bb/np/main.blg'),
    ('B hypothetical pass', W / 'pass/main.pdf', R / 'bb/p/main.pdf', R / 'bb/p/main.log', R / 'bb/p/main.blg'),
    ('C integrated', CPDF, R / 'cb/main.pdf', R / 'cb/main.log', R / 'cb/main.blg'),
]
lines = []


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


for name, ref, rep, log, blg in pairs:
    a, b = ref.read_bytes(), rep.read_bytes()
    diffs = []
    i, n = 0, min(len(a), len(b))
    while i < n:
        if a[i] != b[i]:
            j = i
            while j < n and a[j] != b[j]:
                j += 1
            diffs.append((i, j))
            i = j
        else:
            i += 1
    # classify every differing run as inside /CreationDate, /ModDate or /ID
    meta_only = True
    for s, e in diffs:
        ctx = a[max(0, s - 80):e]
        if not re.search(rb'/(CreationDate|ModDate) \(D:\d*$|/ID \[<[0-9A-F]*$|/ID \[<[0-9A-F]+> <[0-9A-F]*$', ctx):
            meta_only = False
    L = log.read_text(errors='replace')
    pages = re.search(r'Output written on .*?\((\d+) pages', L, re.S)
    lines.append(f'== {name}')
    lines.append(f'  delivered  {ref}  sha256 {sha(ref)}  {len(a)} B')
    lines.append(f'  reproduced {rep}  sha256 {sha(rep)}  {len(b)} B')
    lines.append(f'  equal length {len(a) == len(b)}; differing runs {len(diffs)}; all inside CreationDate/ModDate/ID {meta_only}')
    lines.append(f'  pages {pages.group(1) if pages else "?"}; Overfull {L.count("Overfull")}; '
                 f'undefined refs/cites {len(re.findall(r"undefined", L))}; multiply defined {L.count("multiply defined")}; '
                 f'LaTeX Warning {L.count("LaTeX Warning")}; errors {len(re.findall(r"^!", L, re.M))}; '
                 f'BibTeX Warning-- {blg.read_text(errors="replace").count("Warning--")}')

r = subprocess.run([sys.executable, '-B', str(HERE / 'pdfcheck.py'), str(R / 'txt-final'),
                    str(R / 'bb/np/main.pdf'), str(R / 'bb/p/main.pdf'), str(CPDF)], capture_output=True, text=True)
lines.append('== pdfcheck.py (text, metadata, URIs, anonymity patterns, Impact Statement page index, TBD counts)')
lines.append(r.stdout.rstrip())
if r.returncode:
    lines.append('pdfcheck rc ' + str(r.returncode) + ' ' + r.stderr[-500:])
(OUT / 'checks.log').write_text('\n'.join(lines) + '\n')
print('\n'.join(lines))
