"""Independent PDF check for local/20261220-81. Usage: pdfcheck.py OUTDIR PDF [PDF...]
Writes OUTDIR/<stem>.txt (pages separated by form feed) and prints a summary."""
import re
import sys
import hashlib
from pathlib import Path
sys.path.insert(0, '/Users/wongdowling/Documents/agent_paper_B-workers/writer/.writer-20261217-12/lib')
import pymupdf

out = Path(sys.argv[1])
out.mkdir(parents=True, exist_ok=True)
PAT = re.compile(r'dowling|wong|worktree|agent_paper|paper_b_manuscript|/Users/|acknowledg|github|gitlab|tmux|deepthought|tasl|ada_server|anthropic|claude|@', re.I)
for i, f in enumerate(sys.argv[2:]):
    f = Path(f)
    doc = pymupdf.open(f)
    pages = [p.get_text() for p in doc]
    stem = f"{i}_{f.parent.name}"
    (out / f"{stem}.txt").write_text('\f'.join(pages))
    impact = [k for k, t in enumerate(pages) if 'Impact Statement' in t]
    refs = [k for k, t in enumerate(pages) if re.search(r'^References\s*$', t, re.M)]
    links = [l.get('uri') for p in doc for l in p.get_links() if l.get('uri')]
    text = '\n'.join(pages)
    print('==', f, hashlib.sha256(f.read_bytes()).hexdigest())
    print(' pages', len(doc), 'impact-start-index', impact[:2], 'references-index', refs[:2])
    print(' metadata', {k: v for k, v in doc.metadata.items() if v})
    print(' uris', sorted(set(links))[:20])
    print(' ?? count', text.count('??'), 'TBD total', text.count('TBD'),
          'TBD body', sum(p.count('TBD') for p in pages[:impact[0]]) if impact else 'n/a')
    print(' page0 head', pages[0][:300].replace('\n', ' | '))
    hits = sorted(set(m.group(0) for m in PAT.finditer(text)))
    print(' anonymity-pattern hits', hits)
    for m in PAT.finditer(text):
        s = max(0, m.start() - 60)
        print('   ctx:', text[s:m.end() + 60].replace('\n', ' '))
