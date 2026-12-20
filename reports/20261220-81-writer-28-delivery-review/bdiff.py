import sys
a = open(sys.argv[1], 'rb').read()
b = open(sys.argv[2], 'rb').read()
print(len(a), len(b))
i = 0
runs = []
n = min(len(a), len(b))
while i < n:
    if a[i] != b[i]:
        j = i
        while j < n and a[j] != b[j]:
            j += 1
        runs.append((i, j))
        i = j
    else:
        i += 1
print(len(runs), 'runs')
for s, e in runs[:12]:
    print(s, a[max(0, s - 30):e + 5], '|', b[max(0, s - 30):e + 5])
