#!/usr/bin/env python3
"""Combine source and copy technical-check metadata; outcome-blind."""
import json, sys, time
from pathlib import Path
src=json.load(open(sys.argv[1])); dst=json.load(open(sys.argv[2])); relay=Path(sys.argv[3]).read_text(errors='replace')
cids=src.get('campaign_ids') or []
out={'combined_utc':time.strftime('%Y-%m-%dT%H:%M:%SZ',time.gmtime()),'campaign_ids':cids,'checks':{},'failures':[]}
def check(name,cond,detail=None):
    out['checks'][name]={'ok':bool(cond),'detail':detail}
    if not cond: out['failures'].append(name)
check('source_checks_ok',src.get('ok') is True,src.get('failures'))
check('copy_checks_ok',dst.get('ok') is True,dst.get('failures'))
copy_ok=[]
verified_lines=[l for l in relay.splitlines() if 'VERIFIED campaign=' in l]
out['relay_verified_lines']=verified_lines
out['relay_start_lines']=[l for l in relay.splitlines() if 'RELAY_START' in l]
for cid in cids:
    sr=(src.get('source_pair_receipts') or {}).get(cid,{}); dr=(dst.get('pair_receipts') or {}).get(cid,{})
    s_r=sr.get('receipt') or {}; d_r=dr.get('receipt') or {}
    sv=(src.get('source_verify_lists') or {}).get(cid,{}); dv=(dst.get('verify_lists') or {}).get(cid,{})
    s_v=sv.get('verify') or {}; d_v=dv.get('verify') or {}
    match=(
      bool(s_r) and bool(d_r) and s_r.get('status')=='verified' and d_r.get('status')=='verified'
      and s_r.get('campaign_id')==cid and d_r.get('campaign_id')==cid
      and s_r.get('digest_list_sha256')==d_r.get('digest_list_sha256')==sr.get('list_sha256')==dr.get('list_sha256')
      and s_r.get('inventory_sha256')==d_r.get('inventory_sha256')==s_v.get('inventory_sha256')==d_v.get('inventory_sha256')
      and s_r.get('inventory_count')==d_r.get('inventory_count')==s_v.get('inventory_count')==d_v.get('inventory_count')
      and s_r.get('file_count')==d_r.get('file_count')==s_v.get('count')==d_v.get('count')
      and sv.get('rc')==0 and dv.get('rc')==0 and s_v.get('ok') is True and d_v.get('ok') is True
      and s_v.get('list_sha256')==d_v.get('list_sha256')==s_r.get('digest_list_sha256')
    )
    line_ok=any(f'VERIFIED campaign={cid} ' in l and (s_r.get('digest_list_sha256') or '') in l for l in verified_lines)
    copy_ok.append(match and line_ok)
    out.setdefault('copy',{})[cid]={'match':match,'relay_line':line_ok,'source_receipt':s_r,'copy_receipt':d_r,'source_verify':s_v,'copy_verify':d_v,'source_list_sha256':sr.get('list_sha256'),'copy_list_sha256':dr.get('list_sha256'),'source_receipt_sha256':sr.get('receipt_sha256'),'copy_receipt_sha256':dr.get('receipt_sha256')}
check('copy_verified_both_sides',len(cids)==1 and all(copy_ok),{'campaigns':cids,'match':copy_ok})
out['ok']=all(c['ok'] for c in out['checks'].values())
print(json.dumps(out,indent=1,sort_keys=True))
