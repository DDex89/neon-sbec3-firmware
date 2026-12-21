import canonical_run_iack as canonical
import run_iack as independent
from collections import Counter
c=Counter()
for level in range(1,8):
    for kind,n in [('device',i) for i in range(256)]+[('avec',None),('berr',None)]:
        q=independent.select(level,kind,n)
        a=canonical.acknowledge(canonical.begin(level),kind,n)
        assert (a.vector,a.address,a.level,a.source)==(q.number,q.address,q.level,q.response)
        assert canonical.vector_class(a.vector).replace('other_exception','fixed_exception')==q.category
        assert (a.phase=='await_fetch')==q.fetch_supported
        c['selection_equivalence']+=1
        if q.fetch_supported:
            for w in (0,1,0xfffe,0xffff,(q.number*251+0x2400)&0xffff):
                i=independent.fetch(q,lambda *args:w)
                b=canonical.fetch(a,space=q.space,address=q.address,width=2,outcome='word',word=w)
                assert (b.phase=='ready')==i['even_target']
                assert b.handler==(i['handler'] if i['even_target'] else None)
                assert b.logical_iack==b.logical_fetch==1
                c['fetch_equivalence']+=1
        else:
            c['blocked_equivalence']+=1
print(dict(c))
print('PASS total grouped comparisons',sum(c.values()))
