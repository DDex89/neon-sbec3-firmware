"""Filesystem preflight checks using disposable text files, no ROM or seed required."""
import itertools
import json
import os
import tempfile
from pathlib import Path

from research_xdf_identity import distinct_publication_paths, publish


def main():
    checks = []
    with tempfile.TemporaryDirectory() as directory:
        d = Path(directory)
        paths = [d / name for name in ('scratch.xdf', 'result.xdf', 'ledger.json', 'seed.xdf')]
        for path in (paths[0], paths[3]):
            path.write_text('synthetic control', encoding='utf-8')
        distinct_publication_paths(*paths)
        checks.append('ordinary distinct paths accepted')
        def reject(name, values):
            before = {p.name: p.read_bytes() for p in d.iterdir() if p.is_file()}
            try:
                publish(*values, True)
            except ValueError as exc:
                assert str(exc) == 'publication paths must identify distinct files', (name, str(exc))
            else:
                raise AssertionError(name)
            assert before == {p.name: p.read_bytes() for p in d.iterdir() if p.is_file()}
            assert not any(p.name.endswith('.lock') for p in d.iterdir())
            checks.append(name)
        for a, b in itertools.combinations(range(4), 2):
            alias = paths.copy()
            alias[b] = alias[a]
            reject(f'equal roles {a}/{b}', alias)
        nested = d / 'nested'
        nested.mkdir()
        alias = paths.copy()
        alias[3] = nested / '..' / paths[0].name
        reject('equivalent relative path', alias)
        linked = d / 'hardlink.xdf'
        os.link(paths[0], linked)
        alias = paths.copy()
        alias[3] = linked
        reject('hardlink alias', alias)
        symbolic = d / 'symlink.xdf'
        symbolic.symlink_to(paths[0])
        alias[3] = symbolic
        reject('symlink alias', alias)
        try:
            publish(*paths, True)
        except ValueError as exc:
            assert str(exc) == 'curated seed hash mismatch'
        else:
            raise AssertionError('unverified seed accepted')
        assert not paths[1].exists() and not paths[2].exists()
        assert not any(p.name.endswith('.lock') for p in d.iterdir())
        checks.append('ordinary path still requires exact seed')
    print(json.dumps({'passed': len(checks), 'checks': checks}, sort_keys=True))


if __name__ == '__main__':
    main()
