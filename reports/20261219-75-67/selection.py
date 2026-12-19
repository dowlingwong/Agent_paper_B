"""Offline selector. Caller authenticates stage, lock, all-user probe and ledger."""
import re

def choose(ordered, evidence, bound, first_k):
    if not ordered or len(set(ordered)) != len(ordered) or len(ordered)>4:
        raise ValueError("invalid frozen set")
    if any(not re.fullmatch(r'GPU-[0-9a-f]{8}(?:-[0-9a-f]{4}){3}-[0-9a-f]{12}', u)
           for u in ordered):
        raise ValueError("physical UUID required")
    if bound is None and first_k is True:
        candidates = ordered
    elif bound in ordered and first_k is False:
        candidates = [bound]
    else:
        raise ValueError("lane binding conflict")
    for u in candidates:
        row = evidence[u]
        if row["uuid"] != u or row["mapping_verified"] is not True:
            raise ValueError("alias or changed hardware")
        values = [row[k] for k in ("processes", "contexts", "excess_memory_bytes",
                                   "leases", "utilization")]
        if any(type(x) is not int or x<0 for x in values):
            raise ValueError("incomplete probe")
        if not any(values):
            return u
    return None

if __name__ == "__main__":
    assert __debug__
    ids=["GPU-00000000-0000-0000-0000-%012d"%i for i in [5,6,7,4]]
    a,b,c,d=ids
    rows={u:dict(uuid=u, mapping_verified=True,processes=0, contexts=0,
                 excess_memory_bytes=0,leases=0,utilization=0) for u in ids}
    for k in ("processes","contexts","excess_memory_bytes","leases","utilization"):
        rows[a][k]=1
        assert choose(ids,rows,None,True)==b
        assert choose(ids,rows,a,False) is None
        rows[a][k]=0
        assert choose(ids,rows,b,False)==b
    for args in [(ids,rows,None,False),(ids,rows,b,True),([a,a],rows,None,True),
                 (ids,{a:rows[b]},None,True),(ids,{a:dict(rows[a],contexts=None)},None,True)]:
        try: choose(*args)
        except ValueError: continue
        raise AssertionError("unsafe selection")
    print("synthetic selection PASS")
