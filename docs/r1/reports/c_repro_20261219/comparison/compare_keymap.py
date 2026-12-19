#!/usr/bin/env python3
"""Coordinator comparison of Local's paperc_repro outputs with reference v3 through KEY_MAP v3.
Every entry is evaluated; any missing path, parse error or mismatch is a failure."""
import json, sys, hashlib
from fractions import Fraction as F
from decimal import Decimal, getcontext, ROUND_HALF_EVEN, localcontext

km_p, loc_p, ref_p, out_p = sys.argv[1:5]
def sha(p): return hashlib.sha256(open(p,'rb').read()).hexdigest()
KM=json.load(open(km_p)); LOC=json.load(open(loc_p)); REF=json.load(open(ref_p))

class Missing(Exception): pass
def get(doc, path):
    o=doc; parts=path.split('/')
    for i,k in enumerate(parts):
        if k=='[s]':
            rest='/'.join(parts[i+1:])
            if not isinstance(o,list): raise Missing(path+' (not a list at [s])')
            return [get(x,rest) if rest else x for x in o]
        if isinstance(o,dict) and k in o: o=o[k]
        else: raise Missing(path)
    return o
def fr(v):
    if isinstance(v,bool): raise ValueError('boolean where number expected')
    if isinstance(v,int): return F(v)
    if isinstance(v,str):
        if '/' in v:
            p,q=v.split('/'); 
            if int(q)<=0: raise ValueError('bad denominator '+v)
            return F(int(p),int(q))
        return F(int(v))
    raise ValueError('cannot parse %r'%(v,))
def sig9(x):
    with localcontext() as c:
        c.prec=60
        d=Decimal(x) if not isinstance(x,Decimal) else x
        if d==0: return '0'
        return format(d.quantize(Decimal(1).scaleb(d.adjusted()-8), rounding=ROUND_HALF_EVEN),'E')
def frac_dec(f):
    with localcontext() as c:
        c.prec=60; return Decimal(f.numerator)/Decimal(f.denominator)
def var31(xs):
    xs=[fr(x) for x in xs]
    if len(xs)!=32: raise ValueError('expected 32 values, got %d'%len(xs))
    m=sum(xs)/32; return sum((x-m)**2 for x in xs)/31
def lpath_of_ref_G(rp):  # levels/L/rules/R/groups/all/G -> levels/L/rules/R/all/G
    return rp.replace('/groups/','/')
def as_list(x): return x if isinstance(x,list) else [x]

results=[]
for idx,e in enumerate(KM['entries']):
    c=e['compare']; lp=e['local']; rp=e['reference']; ok=False; detail=''
    try:
        if c=='exact':
            a=fr(get(LOC,lp)); b=fr(get(REF,rp)); ok=(a==b); detail=f'{a} vs {b}' if not ok else ''
        elif c=='exact_sum':
            a=sum(fr(get(LOC,p)) for p in lp); b=fr(get(REF,rp)); ok=a==b; detail='' if ok else f'{a} vs {b}'
        elif c=='exact_difference':
            a=fr(get(LOC,lp[0]))-fr(get(LOC,lp[1])); b=fr(get(REF,rp)); ok=a==b; detail='' if ok else f'{a} vs {b}'
        elif c=='exact_sum_reference':
            a=fr(get(LOC,lp)); b=sum(fr(get(REF,p)) for p in rp); ok=a==b; detail='' if ok else f'{a} vs {b}'
        elif c in ('exact_elementwise_32','exact_sum_elementwise_32','exact_difference_elementwise_32'):
            if c=='exact_elementwise_32': A=[fr(x) for x in get(LOC,lp)]
            elif c=='exact_sum_elementwise_32':
                cols=[get(LOC,p) for p in lp]; A=[sum(fr(v) for v in t) for t in zip(*cols)]
                if any(len(col)!=32 for col in cols): raise ValueError('length')
            else:
                x0=get(LOC,lp[0]); x1=get(LOC,lp[1]); A=[fr(a)-fr(b) for a,b in zip(x0,x1)]
                if len(x0)!=32 or len(x1)!=32: raise ValueError('length')
            B=[fr(x) for x in get(REF,rp)]
            if len(A)!=32 or len(B)!=32: raise ValueError(f'length {len(A)} vs {len(B)}')
            bad=[i for i in range(32) if A[i]!=B[i]]; ok=not bad; detail='' if ok else f'seeds differ: {bad[:8]}'
        elif c=='sig9':
            a=sig9(get(LOC,lp)); b=sig9(get(REF,rp)); ok=a==b; detail='' if ok else f'{a} vs {b}'
        elif c=='sqrt_then_sig9':
            v=frac_dec(fr(get(LOC,lp)))
            with localcontext() as cx: cx.prec=60; s=v.sqrt()
            a=sig9(s); b=sig9(get(REF,rp)); ok=a==b; detail='' if ok else f'{a} vs {b}'
        elif c=='label':
            a=get(LOC,lp); b=get(REF,rp); eq=e.get('equivalences',{})
            if a in eq: ok=(eq[a]==b)
            else: ok=fr(a)==fr(b)
            detail='' if ok else f'{a} vs {b}'
        elif c=='ratio_or_undefined':
            dr=fr(get(REF,e['denominator_reference'])); dl=fr(get(LOC,e['denominator_local']))
            a=get(LOC,lp); b=get(REF,rp)
            if dr!=dl: ok=False; detail=f'denominators differ {dl} vs {dr}'
            elif dr<=0: ok=(a=='undefined' and b=='undefined'); detail='' if ok else f'expected undefined: {a} / {b}'
            else: ok=(a!='undefined' and b!='undefined' and fr(a)==fr(b)); detail='' if ok else f'{a} vs {b}'
        elif c=='exact_variance_recomputed_local':
            a=fr(get(LOC,lp)); b=var31(get(LOC,rp)); ok=a==b; detail='' if ok else f'stored {a} vs recomputed {b}'
        elif c=='exact_variance_recomputed_reference':
            a=fr(get(REF,lp)); b=var31(get(REF,rp)); ok=a==b; detail='' if ok else f'stored {a} vs recomputed {b}'
        elif c=='boolean_recomputed':
            lb=get(LOC,lp); 
            if not isinstance(lb,bool): raise ValueError('local not boolean')
            x,y=[fr(get(REF,p)) for p in rp]
            want = (x>=y) if 'G_full >= G_obs' in e['rule'] else (x>=max(F(0),y))
            ok=(lb==want); detail='' if ok else f'local {lb} vs recomputed {want}'
        elif c=='must_hold':
            def ev(vals):
                r=e['rule']
                if r.startswith('G_full >= G_obs'): return vals[0]>=vals[1]
                if r.startswith('G_obs >= max(0, G_fit)'): return vals[0]>=max(F(0),vals[1])
                if 'nondecreasing' in r: return all(vals[i]<=vals[i+1] for i in range(len(vals)-1))
                raise ValueError('unknown rule')
            rv=[fr(get(REF,p)) for p in rp]; lv=[fr(get(LOC,lpath_of_ref_G(p))) for p in rp]
            ok=ev(rv) and ev(lv) and rv==lv; detail='' if ok else f'ref {ev(rv)} local {ev(lv)} equal {rv==lv}'
        elif c=='must_be_true':
            v=get(LOC,lp); ok=(v is True); detail='' if ok else f'{v}'
        else:
            raise ValueError('unknown comparator '+c)
    except Missing as m:
        ok=False; detail='MISSING '+str(m)
    except Exception as x:
        ok=False; detail='ERROR '+type(x).__name__+': '+str(x)
    results.append({'i':idx,'compare':c,'local':lp,'reference':rp,'pass':bool(ok),'detail':detail})

n=len(results); p=sum(r['pass'] for r in results)
from collections import Counter
byc=Counter((r['compare'],r['pass']) for r in results)
out={'key_map_sha256':sha(km_p),'local_outputs_sha256':sha(loc_p),'reference_sha256':sha(ref_p),
     'entries':n,'passed':p,'failed':n-p,'by_comparator':{f'{k[0]}|{"pass" if k[1] else "fail"}':v for k,v in sorted(byc.items())},
     'failures':[r for r in results if not r['pass']],'results':results}
json.dump(out,open(out_p,'w'),indent=1); print(json.dumps({k:out[k] for k in ['key_map_sha256','local_outputs_sha256','reference_sha256','entries','passed','failed']}))
for r in out['failures'][:15]: print('FAIL',r['i'],r['compare'],r['local'],r['detail'][:160])
