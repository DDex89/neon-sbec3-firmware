import json, re

MAX_SAFE = 9007199254740991
KINDS = ('fixed','conditional_reference','parameterized_reference','entry_only_reference','restricted_source_order','restricted_iteration','not_applicable')
ROOT = 'schema_version scope units source_commit source_matrix_blob isa_blob reference_closure policy counts forms'.split()
ROW = 'bytes fixed_clt kind mnemonic mode reference'.split()
JS_WS = '\t\n\v\f\r \u00a0\u1680\u2000\u2001\u2002\u2003\u2004\u2005\u2006\u2007\u2008\u2009\u200a\u2028\u2029\u202f\u205f\u3000\ufeff'

def reject(message):
    raise ValueError(message)

def integer(token):
    if len(token)>16 or not re.fullmatch(r'0|[1-9][0-9]*',token):
        reject('Noncanonical numeric token')
    value=int(token)
    if value>MAX_SAFE:
        reject('Noncanonical numeric token')
    return value

def pairs(items):
    result={}
    for key,value in items:
        if key in result:
            reject('Duplicate object key')
        result[key]=value
    return result

def exact(value,fields):
    return type(value) is dict and set(value)==set(fields)

def validate_reference_document(source):
    if type(source) is not str:
        raise TypeError('Expected JSON text')
    doc=json.loads(source,object_pairs_hook=pairs,parse_int=integer,parse_float=integer,parse_constant=integer)
    if not exact(doc,ROOT): reject('Root shape')
    if type(doc['schema_version']) is not int or doc['schema_version']!=1 or doc['units']!='CPU16 system clocks (CLT)': reject('Schema version or units')
    for key in ('scope','reference_closure','policy'):
        if type(doc[key]) is not str or not doc[key].strip(JS_WS): reject('Metadata text')
    for key in ('source_commit','source_matrix_blob','isa_blob'):
        if type(doc[key]) is not str or not re.fullmatch('[0-9a-f]{40}',doc[key]): reject('Source identifier format')
    if not exact(doc['counts'],KINDS) or type(doc['forms']) is not dict: reject('Counts or forms shape')
    counts=dict.fromkeys(KINDS,0)
    subtotal=0
    for row in doc['forms'].values():
        if not exact(row,ROW): reject('Record shape')
        if any(type(row[k]) is not str for k in ('mnemonic','mode','reference')): reject('Record text')
        if type(row['bytes']) is not int or row['bytes']<1 or row['kind'] not in KINDS: reject('Record fields')
        scalar=row['fixed_clt']
        if row['kind']=='fixed':
            if type(scalar) is not int or scalar<=0 or scalar%2: reject('Fixed scalar')
            subtotal+=scalar
            if subtotal>MAX_SAFE: reject('Subtotal overflow')
        elif scalar is not None: reject('Nonfixed scalar')
        counts[row['kind']]+=1
    if any(type(doc['counts'][k]) is not int or doc['counts'][k]!=counts[k] for k in KINDS): reject('Count mismatch')
    n=len(doc['forms'])
    return dict(rows=n,fixedCount=counts['fixed'],nonfixedCount=n-counts['fixed'],fixedSubtotalClt=subtotal,totalClt=subtotal if n==counts['fixed'] else None)

if __name__=='__main__':
    import sys
    for source in json.load(sys.stdin):
        try:
            result=validate_reference_document(source)
        except (ValueError,TypeError):
            result=None
        print(json.dumps(result,separators=(',',':')))
