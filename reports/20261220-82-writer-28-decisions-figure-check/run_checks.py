"""local/20261220-82: compare reproduced builds of eef489279 with the Writer's delivered PDFs; logs; pdf checks;
Figure 4 page text and rendering. Literal paths only."""
import hashlib
import re
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, '/Users/wongdowling/Documents/agent_paper_B-workers/writer/.writer-20261217-12/lib')
import pymupdf

HERE = Path(__file__).parent
OUT = HERE / 'evidence'
OUT.mkdir(exist_ok=True)
W = Path('/Users/wongdowling/Documents/agent_paper_B-workers/writer/.writer-20261220-28/transfer')
R = Path('/tmp/claude-501/l82/bb')
pairs = [
    ('B observed non-pass', W / 'nonpass/main.pdf', R / 'np/main.pdf', R / 'np/main.log', R / 'np/main.blg',
     '07c30da137d2b7b6532f3443facb8b37b4142751cfd33cea71b10c91595bf1c8'),
    ('B hypothetical pass', W / 'pass/main.pdf', R / 'p/main.pdf', R / 'p/main.log', R / 'p/main.blg',
     '4212f4ee27d748052702145b03625c234249d06e5faeffa5a6a44aaeaaaeaa74'),
]
lines = []


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


for name, ref, rep, log, blg, reported in pairs:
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
    meta_only = True
    for s, e in diffs:
        ctx = a[max(0, s - 80):e]
        if not re.search(rb'/(CreationDate|ModDate) \(D:\d*$|/ID \[<[0-9A-F]*$|/ID \[<[0-9A-F]+> <[0-9A-F]*$', ctx):
            meta_only = False
    L = log.read_text(errors='replace')
    pages = re.search(r'Output written on .*?\((\d+) pages', L, re.S)
    lines.append(f'== {name}')
    lines.append(f'  delivered  {ref}  sha256 {sha(ref)}  {len(a)} B  (= report: {sha(ref) == reported})')
    lines.append(f'  reproduced {rep}  sha256 {sha(rep)}  {len(b)} B')
    lines.append(f'  equal length {len(a) == len(b)}; differing runs {len(diffs)}; all inside CreationDate/ModDate/ID {meta_only}')
    lines.append(f'  pages {pages.group(1) if pages else "?"}; Overfull {L.count("Overfull")}; '
                 f'undefined {len(re.findall(r"undefined", L))}; multiply defined {L.count("multiply defined")}; '
                 f'LaTeX Warning {L.count("LaTeX Warning")}; errors {len(re.findall(r"^!", L, re.M))}; '
                 f'BibTeX Warning-- {blg.read_text(errors="replace").count("Warning--")}')
    # Figure 4 page: text, fonts, Pending labels
    doc = pymupdf.open(rep)
    for k, p in enumerate(doc):
        t = p.get_text()
        if 'Kev-Decision minus Kev-Pred' in t:
            lines.append(f'  Figure 4 on page {k + 1}; Pending count on page {t.count("Pending")}; '
                         f'Pending in whole PDF {sum(q.get_text().count("Pending") for q in doc)}')
            s = t.find('Kev-Decision minus Kev-Pred')
            lines.append('  fig text: ' + t[s:s + 900].replace('\n', ' | '))
            fonts = sorted({f[3] for f in p.get_fonts()})
            lines.append(f'  fonts on page: {fonts}')
            pix = p.get_pixmap(dpi=150)
            png = OUT / f'fig4_{rep.parent.name}_p{k + 1}.png'
            pix.save(png)
            lines.append(f'  rendered {png}')
            # smallest font size inside figure region
            sizes = [sp['size'] for bl in p.get_text('dict')['blocks'] for ln in bl.get('lines', [])
                     for sp in ln['spans'] if any(x in sp['text'] for x in ('940', '2,141', 'GLiDE', 'D3-Ultra', 'Pending'))]
            lines.append(f'  font sizes of figure spans: {sorted(set(round(s, 2) for s in sizes))}')

r = subprocess.run([sys.executable, '-B', str(HERE / 'pdfcheck.py'), str(R / 'txt'),
                    str(R / 'np/main.pdf'), str(R / 'p/main.pdf')], capture_output=True, text=True)
lines.append('== pdfcheck.py (text, metadata, URIs, anonymity patterns, Impact Statement page index, TBD counts)')
lines.append(r.stdout.rstrip())
if r.returncode:
    lines.append('pdfcheck rc ' + str(r.returncode) + ' ' + r.stderr[-500:])
(OUT / 'checks.log').write_text('\n'.join(lines) + '\n')
print('\n'.join(lines))
