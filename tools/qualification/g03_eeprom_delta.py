"""Run twice in separate processes. Arguments: ReCore root, ROM directory, old|new, output JSON.
ReCore 4a426d6b0c7ed3193f4f6c0f95e2f3a85dce7e2b. For new, replace only tools/cpu16sim.py in an isolated copy.
"""
import json, sys
from pathlib import Path
import run_b01_eeprom_15d01 as d

def main():
    if not __debug__:
        raise RuntimeError("Assertions required")
    root, images, mode, output = sys.argv[1:]
    root = Path(root).resolve()
    assert mode in ('old','new')
    pins = dict(d.PINS)
    if mode == 'new':
        pins['tools/cpu16sim.py'] = 'fc1b15e450d526cf81a9bdaf00ff4718e1f61e0f'
    for path, oid in pins.items():
        assert d.blob((root/path).read_bytes()) == oid, path
    sys.path[:0] = [str(root/'patches/spark/v2'),str(root/'tools')]
    import stock_vss_eeprom_audit as f
    assert Path(sys.modules['cpu16sim'].__file__).resolve() == root/'tools/cpu16sim.py'
    found = {}
    for path in Path(images).rglob('*'):
        if path.is_file() and path.stat().st_size == 131072:
            data = path.read_bytes()
            found[d.sha(data)] = data
    rows = []
    for pn,(family,digest) in d.ROMS.items():
        image = found[digest]
        layout = f.LAYOUTS[family]
        for cut in d.CUTS:
            raw, mirror, prefix = d.cut_prefix(f,image,layout,cut)
            suffixes = {m:d.recover(f,image,layout,family,raw,mirror,m) for m in ('cleared','retained')}
            rows.append(dict(rom=pn,cut=cut,prefix=prefix,suffixes=suffixes))
    assert len(rows)==36
    with open(output,'x') as stream:
        json.dump(rows,stream,sort_keys=True)
    print(mode,'36 prefixes, 72 suffixes PASS')
if __name__=='__main__':
    main()
