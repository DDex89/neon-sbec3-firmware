from cpu16 import decode
from pathlib import Path
im=Path('pack/stock/build/05032017AA.bin').read_bytes()
def show(a,b):
 while a<b:
  i=decode(im,a);print(i);a+=i.size if i else 2
if __name__=='__main__':
 for a in range(0,len(im)-6,2):
  if int.from_bytes(im[a+2:a+4],'big') in (0xa1e,0xa1f,0xa20,0xa21,0x9c1,0xa00):
   i=decode(im,a)
   if i and 'Z' in i.mode and 'gggg' in dict(i.vals):print(i)
