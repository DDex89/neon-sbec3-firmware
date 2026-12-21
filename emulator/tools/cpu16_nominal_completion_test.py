"""Native synthetic qualification of the fixed-form completion collector."""
import itertools
import json
import sys
from cpu16_nominal_completion import CompletionCollector

forms={'A':{'kind':'fixed','fixed_clt':2},'B':{'kind':'fixed','fixed_clt':4},'C':{'kind':'fixed','fixed_clt':6},'D':{'kind':'conditional','fixed_clt':None}}
checks=0; histories=0; rejects=0
for n in range(7):
 for seq in itertools.product('ABC',repeat=n):
  c=CompletionCollector(forms)
  for key in seq:c.record(key,forms[key]['fixed_clt'])
  total=sum(forms[k]['fixed_clt'] for k in seq)
  expected=[{'formId':k,'completed':seq.count(k),'nominalClt':seq.count(k)*forms[k]['fixed_clt']} for k in 'ABC' if k in seq]
  assert c.finish(n,total)==expected;checks+=1;histories+=1
  for f in (lambda:c.record('A',2),lambda:c.finish(n,total)):
   try:f()
   except RuntimeError:rejects+=1;checks+=1
   else:raise AssertionError('sealed')
for k,v in [('A',4),('A',True),('B',4.0),('D',2),('X',2)]:
 c=CompletionCollector(forms)
 try:c.record(k,v)
 except ValueError:rejects+=1;checks+=1
 else:raise AssertionError('accepted')
 assert c.finish(0,0)==[];checks+=1
for n,v in [(0,2),(1,4),(True,2),(1,2.0)]:
 c=CompletionCollector(forms);c.record('A',2)
 try:c.finish(n,v)
 except ValueError:rejects+=1;checks+=1
 else:raise AssertionError('accepted')
 assert c.finish(1,2)==[{'formId':'A','completed':1,'nominalClt':2}];checks+=1
for value in [0,-1,True,2.0,None]:
 try:CompletionCollector({'A':{'kind':'fixed','fixed_clt':value}})
 except ValueError:rejects+=1;checks+=1
 else:raise AssertionError('accepted')
print(json.dumps({'status':'PASS','python':sys.version.split()[0],'histories':histories,'checks':checks,'rejections':rejects}))
