"""Find released files containing each pattern. Usage: trace.py REF PATTERN... (git grep -E, excluding the C outline itself)."""
import subprocess
import sys

REPO = '/Users/wongdowling/Documents/agent_paper_B-workers/local'
ref = sys.argv[1]
for pat in sys.argv[2:]:
    r = subprocess.run(['git', '-C', REPO, 'grep', '-l', '-E', pat, ref, '--', 'docs', 'reports', 'results', 'canon'],
                       capture_output=True, text=True)
    hits = [h for h in r.stdout.splitlines() if 'paperc_icml_outline' not in h]
    print('##', pat, len(hits))
    for h in hits[:5]:
        print('  ', h)
