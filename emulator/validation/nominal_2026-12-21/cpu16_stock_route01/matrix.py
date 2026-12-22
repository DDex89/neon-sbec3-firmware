import concurrent.futures, subprocess, pathlib, sys, re
def run(path):
    mode,d=re.fullmatch(r'(warm|cold)(-\d+)',path.stem).groups()
    return subprocess.check_output([sys.executable,'scheduled.py',mode,d],text=True).strip()
with concurrent.futures.ThreadPoolExecutor(4) as pool:
    rows=list(pool.map(run,sorted(pathlib.Path('g').glob('*.json'))))
assert len(rows)==44
print('\n'.join(rows))
print([sum(int(r.split()[i]) for r in rows) for i in (2,3,4)])
