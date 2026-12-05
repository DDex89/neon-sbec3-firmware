"""Synthetic regression for standalone read-only geometry comparator."""
import copy
from xml.etree import ElementTree as ET
from research_xdf_geometry_05269854 import compare


def g(addr,r,c,major=0,flags=0):
    return dict(address=f'{addr:04X}',elementBits=8,rows=r,cols=c,majorStrideBits=major,minorStrideBits=0,typeFlags=flags)


rows=[]
for i in range(347):
    a=0x300+i*40
    kind=i%4
    if kind==0: emb={'y':g(a+2,1,4,16),'z':g(a+3,4,1,16,1)}
    elif kind==1: emb={'x':g(a+3,1,3),'z':g(a+6,4,3,0,1)}
    elif kind==2: emb={'z':g(a+3,4,3)}
    else: emb={'z':g(a+1,1,3)}
    rows.append({'address':f'{a:04X}','sources':['curated'] if i<45 else ['delta'],'embedded':emb})
manifest={'tables':rows}


def xml(subset=False):
    root=ET.Element('XDFFORMAT')
    for r in rows[:45] if subset else rows:
        t=ET.SubElement(root,'XDFTABLE'); ET.SubElement(t,'title').text=r['address']; emb=r['embedded']
        for k in ['x','y','z']:
            ax=ET.SubElement(t,'XDFAXIS',id=k)
            if k in emb:
                v=emb[k]; ET.SubElement(ax,'EMBEDDEDDATA',mmedaddress='0x'+v['address'],mmedelementsizebits='8',mmedrowcount=str(v['rows']),mmedcolcount=str(v['cols']),mmedmajorstridebits=str(v['majorStrideBits']),mmedminorstridebits='0',mmedtypeflags=str(v['typeFlags']))
            if k!='z':
                count=emb['z']['cols' if k=='x' else 'rows'];ET.SubElement(ax,'indexcount').text=str(count)
                if k not in emb:
                    for n in range(count): ET.SubElement(ax,'LABEL',index=str(n),value=str(n))
    return root


def main():
    base=xml(); sub=xml(True)
    checks=[]
    def check(name,root,want,curated=False):
        result=compare(root,manifest,curated); assert result['pass']==want,(name,result); checks.append(name)
    def change(name,fn):
        r=copy.deepcopy(base);fn(r);check(name,r,False)
    check('full synthetic 347',base,True);check('curated synthetic 45',sub,True,True)
    r=copy.deepcopy(base);r[1].find("XDFAXIS[@id='x']/EMBEDDEDDATA").set('mmedmajorstridebits','8');check('equivalent explicit contiguous stride',r,True)
    change('missing table',lambda r:r.remove(r[0]));change('duplicate table',lambda r:r.append(copy.deepcopy(r[0])))
    change('unknown extra table',lambda r:r.append(ET.fromstring('<XDFTABLE><title>unknown</title><XDFAXIS id="x"/><XDFAXIS id="y"/><XDFAXIS id="z"><EMBEDDEDDATA mmedaddress="0x7777"/></XDFAXIS></XDFTABLE>')))
    change('duplicate axis',lambda r:r[0].append(copy.deepcopy(r[0].find("XDFAXIS[@id='x']"))))
    change('duplicate embedded node',lambda r:r[0].find("XDFAXIS[@id='z']").append(copy.deepcopy(r[0].find("XDFAXIS[@id='z']/EMBEDDEDDATA"))))
    for key,val in [('mmedaddress','0x7000'),('mmedelementsizebits','16'),('mmedrowcount','3'),('mmedcolcount','2'),('mmedmajorstridebits','8'),('mmedminorstridebits','3'),('mmedtypeflags','0')]:
        change('wrong '+key,lambda r,k=key,v=val:r[0].find("XDFAXIS[@id='z']/EMBEDDEDDATA").set(k,v))
    change('wrong x indexcount',lambda r:setattr(r[0].find("XDFAXIS[@id='x']/indexcount"),'text','2'))
    change('wrong label index',lambda r:r[0].find("XDFAXIS[@id='x']/LABEL").set('index','3'))
    change('unexpected embedded x',lambda r:ET.SubElement(r[0].find("XDFAXIS[@id='x']"),'EMBEDDEDDATA',mmedaddress='0x330'))
    check('partial not full',sub,False)
    print(f'{len(checks)}/{len(checks)} PASS')
    print('\n'.join(checks))


if __name__ == "__main__":
    main()
