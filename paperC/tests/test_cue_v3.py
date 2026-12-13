"""Disjoint miniature fixtures only. No committed seed or full training/test roster."""
from collections import Counter, defaultdict
from fractions import Fraction as F
from hashlib import sha256
from itertools import product

import pytest

from paperc.esyn import cue_summary as S, cue_worlds as W
from paperc.esyn.cue_rule import decide

HALF = F(1,2)
ZERO = F(0)
TRAIN = ((-HALF,ZERO,ZERO),(HALF,ZERO,ZERO))
SEED = sha256(b"miniature fixture only").hexdigest()


def test_seed_commitment_and_keys():
    raw = b"".join(sha256(f"fixture-{i}".encode()).hexdigest().encode()+b"\n" for i in range(32))
    pin = sha256(raw).hexdigest()
    assert len(W.seeds(raw,pin))==32
    for bad in (raw[65:],raw[65:]+raw[:65],raw[:-1],raw.upper(),raw[:65]*32):
        with pytest.raises(ValueError):
            W.seeds(bad,pin)
    keys = [f"q2-v3|{SEED}|train|1|0|4|{k}|{j}" for k in range(3) for j in range(4)]
    signs = [1 if bytes.fromhex(sha256(key.encode()).hexdigest()[:2])[0] < threshold else -1
             for key,threshold in zip(keys,[176]*4+[128]*8)]
    assert W.cue(SEED,TRAIN[1],1,0,4)==tuple(F(sum(signs[i:i+4]),4) for i in (0,4,8))


def test_split_label_and_ridge():
    W.validate_split(W.profiles(False),W.profiles(True))
    with pytest.raises(ValueError):
        W.validate_split(TRAIN,TRAIN)
    labels = [W.enumerate_world(t,(1,1))[0] for t in TRAIN]
    beta = W.fit_budget(SEED,0,TRAIN,labels)
    assert beta == W.fit_budget(SEED,0,TRAIN,labels)
    with pytest.raises(ValueError):
        W.fit_budget(SEED,0,TRAIN,labels[::-1])
    assert W.ridge([((HALF,ZERO,ZERO),F(1))])==(F(2,5),ZERO,ZERO)
    assert W.ridge([((HALF,ZERO,ZERO),ZERO)])==(ZERO,)*3


def test_sign_enumeration():
    profile = (F(-1,4),F(3,4),ZERO)
    weights = W.distribution(profile)
    W.check_weights(profile,weights)
    with pytest.raises(ValueError):
        W.check_weights(profile,[F(1,125)]*125)
    counts = Counter()
    for signs in product((0,1), repeat=12):
        prob = F(1)
        for i,sign in enumerate(signs):
            p = HALF + F(3,8)*profile[i//4]
            prob *= p if sign else 1-p
        counts[tuple(sum(signs[i:i+4]) for i in (0,4,8))] += prob
    assert tuple(counts[r] for r in W.CUES)==weights


def test_public_record_only_and_strict_tie():
    x = dict(m=ZERO,w=2,n=3,x_I=HALF,x_L=ZERO,x_X=-HALF)
    assert decide((ZERO,)*3,**x)==(0,0)
    assert decide((HALF,ZERO,ZERO),**x)==(F(1,4),1)
    assert decide((ZERO,ZERO,HALF),**x)==(F(-1,4),0)
    for field in ("seed","profile","weight","id","label","strength","sibling"):
        with pytest.raises(TypeError):
            decide((ZERO,)*3,**x,**{field:1})


def test_price_reuse_and_cancellation():
    t = (F(1,4),ZERO,F(-1,4))
    trace = []
    c,hist = W.enumerate_world(t,(2,3),trace.append)
    assert c == 0 and len(trace)==432
    assert all(sum(x.values())==144 for x in hist.values())
    for m in (F(-1,192),ZERO,F(1,192)):
        assert sum((r["keep"]["gain"]+m)-r["discard"]["gain"] for r in trace)/432 == c+m
    assert W.branch("I",F(1,4),True,(2,4),(1,0),(F(1,16),)*3)["execute"] is False
    assert W.branch("I",F(1,4),True,(2,3),(1,0),(F(1,16),)*2)["execute"] is True


def test_endpoint_ties_zero_variance_and_joint():
    for sign,label in [(-1,"harm"),(0,"no improvement established"),(1,"improvement")]:
        assert S.interval([F(sign)]*32)["verdict"]==label
        if sign:
            tie = sign*F(51,25)
            assert S.classify(tie,F(32))=="no improvement established"
            assert S.classify(tie,F(32)-F(1,1000))==label
            assert S.classify(tie,F(32)+F(1,1000))=="no improvement established"
    with pytest.raises(ValueError):
        S.interval([ZERO]*31)
    for failed in S.GROUPS:
        assert S.joint({g:"harm" if g==failed else "improvement" for g in S.GROUPS})==(failed=="null")
    sample = dict(all=F(12,37),single=F(1),opposing=ZERO,null=ZERO)
    assert not S.verdict([sample]*32)["joint_pass"]
    with pytest.raises(ValueError):
        S.verdict([dict(sample,opposing=F(1))]*32)


def test_weighted_switch_loss_and_atom_summary():
    t = (F(1,4),ZERO,ZERO)
    c,hist = W.enumerate_world(t,(1,1))
    predictions = []
    for r in W.CUES:
        h = F(r[0]-2,96)
        predictions.append((h,tuple(int(m+h>0) for m in W.MARGINS)))
    bins = S.bins()
    switches = defaultdict(Counter)
    result = S.summarize(c,predictions,W.distribution(t),bins,switches)
    assert result["harmful"] and result["neutral"] and result["missed"]
    assert result["regret"]==result["harmful_loss"]+result["missed_loss"]
    assert sum(x["gain"] for x in bins.values()) == result["gain"]
    for conditional in (False,True):
        assert sum(S.atom_risk(h,switches,conditional)["gain"] for h in hist.values())/3 == result["gain"]
    assert S.normalized(Counter())["means"] is None
    assert S.bucket(-c,c)==("{1}","reversed") and S.bucket(c,0)[0]=="C=0"


def test_miniature_serialization_and_lock_integrity(tmp_path):
    import io
    from paperc.esyn import cue_study as R
    path = tmp_path/"miniature"
    path.mkdir()
    table = R.worlds(path,TRAIN)
    assert len(table)==8
    assert len((path/"pairs.jsonl").read_bytes().splitlines())==3840
    beta = W.fit_budget(SEED,0,TRAIN,[table[i,0][0] for i in range(2)])
    records = [R.encode([0,0,r,j-8,hat,a]) for r in W.CUES
               for j,(hat,a) in enumerate(R.recommendation(beta,0,r))]
    block = R.read_block(io.BytesIO(b"".join(records)),0,0)
    assert len(block)==125
    with pytest.raises(ValueError):
        R.read_block(io.BytesIO(records[1]),0,0)
    switches = defaultdict(Counter)
    weights = W.distribution(TRAIN[0])
    result = S.summarize(table[0,0][0],block,weights,S.bins(),switches)
    assert result["count"]==2125
    R.put(path/"summary.json",S.normalized(result))
    R.seal(path)
    assert b"summary.json" in (path/"SHA256SUMS").read_bytes()
    with pytest.raises(FileExistsError):
        R.seal(path)


def test_compressed_histogram_matches_direct_tape_payoffs():
    t = (F(-3,4),F(1,4),ZERO)
    trace = []
    _,hist = W.enumerate_world(t,(2,2),trace.append)
    m = F(-1,192)
    for k in "ILX":
        direct = Counter(m+r["keep"]["gain"]-r["discard"]["gain"] for r in trace if r["channel"]==k)
        risk = S.atom_risk(hist[k],{(m,1):dict(mass=F(1),count=1)},True)
        assert risk["histogram"]==[(v,n,F(n,48),F(n,48)) for v,n in sorted(direct.items())]


def test_wrong_or_incomplete_approval():
    from paperc.esyn import cue_study as R
    pin = "f"*64
    row = ("| R1-PAPERC-Q2-ORACLE-V3 | Approved (coordinator, under R1-COORDINATOR-EXPERIMENT-AUTHORITY). "
           "One Mac CPU synthetic controls, lock and score sequence for manifest "+pin+
           ". No retry, real data or downstream stage. |")
    R.authorization(row,pin)
    for bad in (row.replace("Approved","STOP"),row.replace("ORACLE","OTHER"),row+"\n"+row,row[:-15]):
        with pytest.raises(ValueError):
            R.authorization(bad,pin)


def test_missing_inventory_and_wrong_manifest(tmp_path):
    from paperc.esyn import cue_study as R
    for name in R.INVENTORY["controls"]:
        (tmp_path/name).write_bytes(b"fixture")
    R.put(tmp_path/"manifest.json",dict(phase="controls",manifest="other"))
    with pytest.raises(ValueError,match="inventory"):
        R.check_previous(tmp_path,"controls","fixture")
    R.seal(tmp_path)
    with pytest.raises(ValueError,match="manifest"):
        R.check_previous(tmp_path,"controls","fixture")
    with pytest.raises(ValueError,match="control STOP"):
        R.check_previous(tmp_path,"controls","other")


def test_forecast_substitution_even_with_renewed_digest(tmp_path):
    from paperc.esyn import cue_study as R
    beta = (ZERO,)*3
    fits = b"".join(R.encode([0,b,beta,sha256(R.encode(beta)).hexdigest()]) for b in range(4))
    (tmp_path/"fits.jsonl").write_bytes(fits)
    rows = [R.encode([0,b,r,j-8,hat,a]) for b in range(4) for r in W.CUES
            for j,(hat,a) in enumerate(R.recommendation(beta,b,r))]
    raw = b"".join(rows)
    pred = tmp_path/"predictions.jsonl"
    pred.write_bytes(raw)
    (tmp_path/"lock.json").write_bytes(R.encode(dict(count=8500,sha256=sha256(raw).hexdigest())))
    R.verify_predictions(tmp_path,replicates=1)
    (tmp_path/"fits.jsonl").write_bytes(fits.splitlines(keepends=True)[0])
    with pytest.raises(ValueError,match="missing fitted"):
        R.verify_predictions(tmp_path,replicates=1)
    (tmp_path/"fits.jsonl").write_bytes(fits)
    rows[0] = R.encode([0,0,(0,0,0),-8,F(1,8),1])
    pred.write_bytes(b"".join(rows))
    with pytest.raises(ValueError,match="lock digest"):
        R.verify_predictions(tmp_path,replicates=1)
    (tmp_path/"lock.json").write_bytes(R.encode(dict(count=8500,sha256=sha256(pred.read_bytes()).hexdigest())))
    with pytest.raises(ValueError,match="forecast"):
        R.verify_predictions(tmp_path,replicates=1)
