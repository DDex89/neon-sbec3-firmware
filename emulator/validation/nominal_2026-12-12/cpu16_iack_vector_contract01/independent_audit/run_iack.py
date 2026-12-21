#!/usr/bin/env python3
"""CPU16RM logical IACK/vector contract; no bus timing or CPU dispatch."""
import argparse
import hashlib
import json
import sys
from dataclasses import dataclass, asdict
from pathlib import Path

ID = 'CPU16-G05-IACK-VECTOR-CONTRACT-01-20261212'

@dataclass(frozen=True)
class Choice:
    level: int
    response: str
    number: int
    address: int
    category: str
    space: str
    fetch_supported: bool


def category(n):
    if n < 4:
        return 'reset_words'
    if 4 <= n <= 8:
        return 'fixed_exception'
    if n == 0x0f:
        return 'uninitialized'
    if 0x11 <= n <= 0x17:
        return 'autovector'
    if n == 0x18:
        return 'spurious'
    if n >= 0x38:
        return 'user'
    return 'reserved'


def select(level, response, number=None):
    """Already accepted IRQ; mutually exclusive normalized response."""
    if type(level) is not int or not 1 <= level <= 7:
        raise ValueError('level')
    if response == 'device':
        if type(number) is not int or not 0 <= number <= 255:
            raise ValueError('vector byte')
        n = number
    elif response in ('avec', 'berr'):
        if number is not None:
            raise ValueError('unexpected vector byte')
        n = 0x10 + level if response == 'avec' else 0x18
    else:
        raise ValueError('unqualified response')
    kind = category(n)
    # Conservative host policy, not a claim of architectural rejection.
    supported = response != 'device' or kind in ('uninitialized', 'user')
    return Choice(level, response, n, n * 2, kind,
                  'program' if n < 4 else 'data', supported)


def fetch(choice, read_word):
    """One logical vector-table word read, never instruction execution."""
    if type(choice) is not Choice:
        raise ValueError('choice type')
    expected = select(choice.level, choice.response,
                      choice.number if choice.response == 'device' else None)
    if choice != expected or not choice.fetch_supported:
        raise ValueError('unsupported vector fetch')
    word = read_word(choice.space, choice.address, 2)
    if type(word) is not int or not 0 <= word <= 0xffff:
        raise ValueError('invalid word response')
    # Odd targets remain observable, but the host does not admit execution.
    return {'handler': word, 'handler_bank': 0, 'even_target': word % 2 == 0}


def qualify():
    counts = {}
    matrix = []
    def ck(ok, group):
        if not ok:
            raise AssertionError(group)
        counts[group] = counts.get(group, 0) + 1
    def rejects(fn, group):
        try:
            fn()
        except ValueError:
            ck(True, group)
        else:
            raise AssertionError(group)
    # Independent classification table, CPU16RM Table 9-1 (hex).
    table = (['reset_words'] * 4 + ['fixed_exception'] * 5 +
             ['reserved'] * 6 + ['uninitialized', 'reserved'] +
             ['autovector'] * 7 + ['spurious'] + ['reserved'] * 31 +
             ['user'] * 200)
    ck(len(table) == 256, 'oracle_size')
    for level in range(1, 8):
        inputs = [('device', n, n) for n in range(256)]
        inputs += [('avec', None, (0x11,0x12,0x13,0x14,0x15,0x16,0x17)[level-1]),
                   ('berr', None, 0x18)]
        for response, byte, n in inputs:
            q = select(level, response, byte)
            allowed = response != 'device' or n in {15, *range(56,256)}
            ck(asdict(q) == dict(level=level,response=response,number=n,
                address=n+n,category=table[n],space='program' if n<4 else 'data',
                fetch_supported=allowed), 'selection_' + response)
            if allowed:
                # A separate synthetic data-space table with distinct words.
                data = b''.join(((i*251+0x2400)&0xffff).to_bytes(2,'big')
                                for i in range(256))
                reads = []
                def read(space,address,width):
                    reads.append((space,address,width))
                    return int.from_bytes(data[address:address+width],'big')
                result = fetch(q,read)
                word = (n*251+0x2400)&0xffff
                ck(result == dict(handler=word,handler_bank=0,even_target=not(word&1)), 'table_word')
                ck(reads == [('data',n+n,2)], 'single_data_read')
                for word in (0,1,0xfffe,0xffff):
                    reads.clear()
                    def read_edge(space,address,width):
                        reads.append((space,address,width))
                        return word
                    ck(fetch(q,read_edge)==dict(handler=word,handler_bank=0,even_target=word in (0,0xfffe)), 'handler_edges')
                    ck(reads==[('data',n+n,2)], 'edge_read')
            else:
                def forbidden(*args):
                    raise AssertionError('unsupported vector performed read')
                rejects(lambda:fetch(q,forbidden),'unsupported_fetch')
            matrix.append(asdict(q))
    for level in (0,8,-1,True,None,1.0):
        rejects(lambda:select(level,'avec'),'invalid_level')
    for byte in (-1,256,True,None,1.0,'23'):
        rejects(lambda:select(7,'device',byte),'invalid_byte')
    for response in ('avec','berr'):
        rejects(lambda:select(7,response,0),'contradictory_response')
    for response in ('timeout','none','simultaneous',None):
        rejects(lambda:select(7,response),'unqualified_response')
    for word in (-1,65536,True,None,1.0):
        rejects(lambda:fetch(select(7,'avec'),lambda *args:word),'invalid_word')
    q=select(7,'avec')
    from dataclasses import replace
    for fake in (replace(q,address=0x30),replace(q,space='program'),
                 replace(q,number=0x18),replace(q,fetch_supported=False),None):
        rejects(lambda:fetch(fake,lambda *args:0),'invalid_choice')
    ck(len(matrix)==1806,'matrix_size')
    ck(sum(x['fetch_supported'] for x in matrix)==1421,'supported_size')
    return counts,matrix


def main():
    p=argparse.ArgumentParser()
    p.add_argument('--report',type=Path,required=True)
    a=p.parse_args()
    a.report.mkdir(parents=True,exist_ok=True)
    target=a.report/'unit.json'
    if target.exists():
        raise ValueError('refuse overwrite')
    counts,matrix=qualify()
    result=dict(id=ID,status='CONTRACT_UNIT_PASS',counts=counts,
        assertions=sum(counts.values()),matrix=matrix,
        runnerSha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
        python=sys.version,newCPUExecutions=0,newISAForms=0,physicalIackCount=0,
        irqEntryCount=0,nominalClt=None,observedClt=None,physicalClt=None,rom=None)
    target.write_text(json.dumps(result,indent=2)+'\n')
    print(ID,'PASS',json.dumps(counts,sort_keys=True),'assertions',result['assertions'])

if __name__=='__main__':
    main()
