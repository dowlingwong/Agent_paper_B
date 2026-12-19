#!/usr/bin/env python3
"""POST HOC reconciliation (Science result verdict 20261219-c-repro-result). Uses only the committed
Local outputs, reference v3 and the frozen comparison results. Converts Local's subgroup contribution
values to conditional values by dividing by the group mass (variance by mass^2), reconstructs derived
intervals from the converted exact seed values with the frozen divisor (31), t quantile string and
12-significant-digit ROUND_HALF_EVEN rule, then compares each of the 371 failed entries exactly
(9-significant-digit string rounding for decimals, no tolerance). The frozen comparison stays failed."""
import json, sys, hashlib
from fractions import Fraction as F
from decimal import Decimal, localcontext, ROUND_HALF_EVEN
cmp_p, loc_p, ref_p, out_p = sys.argv[1:5]
CMP=json.load(open(cmp_p)); LOC=json.load(open(loc_p)); REF=json.load(open(ref_p))
M={'single':F(12,37),'opposing':F(24,37),'null':F(1,37)}
def get(d,p):
    o=d
    for k in p.split('/'): o=o[k]
    return o
def fr(v):
    if isinstance(v,int): return F(v)
    if '/' in v: p,q=v.split('/'); return F(int(p),int(q))
    return F(int(v))
def fmt_sig(value, sig):
    if value == 0: return "0"
    with localcontext() as ctx:
        ctx.prec = sig + 12
        q = Decimal(1).scaleb(value.adjusted() - sig + 1)
        r = value.quantize(q, rounding=ROUND_HALF_EVEN)
    s = format(r, "f")
    if "." in s: s = s.rstrip("0").rstrip(".")
    return "0" if s in ("-0", "") else s
def sig9(s):
    with localcontext() as c:
        c.prec=60; d=Decimal(s)
        return fmt_sig(d,9)
def interval(xs, t_str):
    n=len(xs); mean=sum(xs)/n; var=sum((x-mean)**2 for x in xs)/(n-1)
    with localcontext() as ctx:
        ctx.prec=60
        m=Decimal(mean.numerator)/Decimal(mean.denominator); v=Decimal(var.numerator)/Decimal(var.denominator)
        sd=v.sqrt(); half=Decimal(t_str)*sd/Decimal(n).sqrt()
        return {'mean':mean,'sd_squared':var,'sd':sd,'lower':fmt_sig(m-half,12),'upper':fmt_sig(m+half,12),'mean_12sig':fmt_sig(m,12)}
rows=[]
for r in CMP['failures']:
    lp=r['local']; rp=r['reference']; c=r['compare']
    g=next(x for x in M if f'/{x}/' in lp); m=M[g]
    base=lp.split('/derived_interval_G/')[0] if '/derived_interval_G/' in lp else None
    try:
        if base:
            seeds=[fr(x)/m for x in get(LOC,base+'/per_seed_G')]
            iv=interval(seeds, get(LOC,base+'/derived_interval_G/t_quantile_15sig'))
            f=lp.split('/derived_interval_G/')[1]
            if f=='mean': conv=iv['mean']; ok=conv==fr(get(REF,rp)); shown=str(conv)
            elif f=='sd_squared' and c=='exact': conv=iv['sd_squared']; ok=conv==fr(get(REF,rp)); shown=str(conv)
            elif f=='sd_squared' and c=='sqrt_then_sig9': conv=fmt_sig(iv['sd'],9); ok=conv==sig9(get(REF,rp)); shown=conv
            elif f=='mean_12sig': conv=sig9(iv['mean_12sig']); ok=conv==sig9(get(REF,rp)); shown=conv
            elif f=='lower_12sig': conv=sig9(iv['lower']); ok=conv==sig9(get(REF,rp)); shown=conv
            elif f=='upper_12sig': conv=sig9(iv['upper']); ok=conv==sig9(get(REF,rp)); shown=conv
            else: raise ValueError('unhandled interval field '+f)
            # also check Local's stored derived value scales as stated
        elif c=='exact_elementwise_32':
            A=[fr(x)/m for x in get(LOC,lp)]; B=[fr(x) for x in get(REF,rp)]
            ok=len(A)==32 and A==B; shown=f'32 values, first {A[0]}'
        elif c=='exact':
            conv=fr(get(LOC,lp))/m; ok=conv==fr(get(REF,rp)); shown=str(conv)
        else: raise ValueError('unhandled comparator '+c)
    except Exception as x:
        ok=False; shown='ERROR '+repr(x)
    rows.append({'i':r['i'],'group':g,'mass':str(m),'local':lp,'reference':rp,'compare':c,
                 'local_original':get(LOC,lp) if c!='exact_elementwise_32' else 'array(32)',
                 'reference_value':get(REF,rp) if c!='exact_elementwise_32' else 'array(32)',
                 'converted':shown,'reconciled':bool(ok)})
n=len(rows); k=sum(x['reconciled'] for x in rows)
out={'label':'POST HOC reconciliation; the frozen comparison remains FAILED pending reconciliation','verdict':'Science 20261219-c-repro-result',
 'inputs_sha256':{p:hashlib.sha256(open(p,'rb').read()).hexdigest() for p in (cmp_p,loc_p,ref_p)},
 'failed_entries':n,'reconciled':k,'residual_mismatches':n-k,'residuals':[x for x in rows if not x['reconciled']],'rows':rows}
json.dump(out,open(out_p,'w'),indent=1); print(n,k,n-k)
for x in out['residuals'][:10]: print(x['i'],x['local'],x['converted'],x['reference_value'])
