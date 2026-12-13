"""Local Q2 demonstration. Separate append-only controls, lock and scoring phases."""
from collections import Counter, defaultdict
from dataclasses import asdict
from fractions import Fraction as F
from hashlib import sha256
from pathlib import Path
import csv
import json
import platform
import subprocess
import resource
import time
import sys

from . import cue_worlds as W, cue_summary as S, oracle_exact as E, oracle_prices as P
from .cue_rule import decide
from .cue_worlds import check

DESIGN = "6f5709704e1e515bb222da9c2df09eeb783cfb31"
DOCS = "docs/r1/proposals/paperc_icml_outline_20261213/"
PINS = {"ORACLE.md":"75438c8b28f9088a0717b77ca9cad190a9f99498d960d6027c966b84a4ffd7f6",
        "PREDICTION.md":"9a2441feab8bf0f0ea7fc1a875e05f247389961a71d50e7ff102f62046fec6a3",
        "training-seeds-v3.txt":W.SEED_PIN}
OUT = Path("paperC/docs/reports/oracle_v3")
MANIFEST = Path("paperC/docs/oracle_v3_manifest.json")
CONTROL_PIN = "4719a1a38cd37f9c7b3c685288f5b609d8ccda559a3e12f0a0a92b8e137d2e8a"


def git(*args):
    return subprocess.check_output(["git",*args])


def ratio(x):
    return f"{x.numerator}/{x.denominator}"


def encode(data):
    return (json.dumps(data,sort_keys=True,separators=(",",":"),allow_nan=False,default=ratio)+"\n").encode()


def put(path,data):
    with path.open("xb") as f:
        f.write(encode(data))


def seal(path):
    with (path/"SHA256SUMS").open("xb") as f:
        for p in sorted(path.iterdir()):
            if p.name != "SHA256SUMS":
                f.write(f"{sha256(p.read_bytes()).hexdigest()}  {p.name}\n".encode())


def verify(path):
    commits = git("log","--format=%H","--",str(path)).splitlines()
    check(len(commits)==1,"prior phase must be committed exactly once")
    sums = (path/"SHA256SUMS").read_bytes()
    check(git("show",f"HEAD:{path}/SHA256SUMS")==sums,"uncommitted seal")
    expected = b""
    for p in sorted(path.iterdir()):
        if p.name != "SHA256SUMS":
            data = p.read_bytes()
            check(git("show",f"HEAD:{p}")==data,"uncommitted output")
            expected += f"{sha256(data).hexdigest()}  {p.name}\n".encode()
    check(sums==expected,"altered output")


def manifest():
    src = Path("paperC/src/paperc/esyn")
    paths = [src/(name+".py") for name in ("cue_rule","cue_worlds","cue_summary","cue_study",
                                          "oracle_exact","oracle_prices")]
    paths += [Path("paperC/tests")/name for name in ("test_cue_v3.py","test_oracle_exact.py")]
    train,test = W.profiles(False), W.profiles(True)
    W.validate_split(train,test)
    return dict(design_commit=DESIGN, design=PINS, controls=CONTROL_PIN,
                files={str(p):sha256(p.read_bytes()).hexdigest() for p in paths},
                python=platform.python_version(), interpreter_sha256=sha256(Path(sys.executable).read_bytes()).hexdigest(),
                commands=[f"PYTHONPATH=paperC/src:. python -B -m paperc.esyn.cue_study {phase}"
                          for phase in ("controls","lock","score")],
                exact_roster_sha256=sha256(encode([s.key() for s in E.roster()])).hexdigest(),
                train=train,test=test,budgets=P.BUDGETS,cues=W.CUES,margins=W.MARGINS,
                seed_count=32, draws=8, locked=272000, joined=10064000, pairs=140160,
                predicted=S.FORECAST, verdict="strict lower > 0 for all, single and opposing",
                interval_multiplier=F(51,25), expect_joint_failure=True)


def controls(path):
    states = list(E.roster())
    check(len(states)==len({s.key() for s in states})==3808,"roster")
    prices = []
    for w in range(4):
        for n in range(5):
            v,actions = P.decision_tree(w,n)
            check(P.value(w,n)==v and (not actions or tuple(P.move(w,n,x) for x in P.OFFERS)==actions),
                  "price controls")
            prices.append((w,n,v,actions,P.price(w,n) if w*n else None))
    fixed = [list(P.fixed_price(c)) for c in (F(1,16),F(1,8))]
    check(all(len(rows)==32 and all(r[2]==target for r in rows)
              for rows,target in zip(fixed,[F(1,4),F(1,8)])), "fixed prices")
    check([P.price(*b) for b in P.BUDGETS]==[0,0,F(7,144),F(11,144)],"special prices")
    grid = list(P.formula_grid())
    for w,n,s,k,h in grid:
        check(W.observable_value(k,s,True,(w,n))-W.observable_value(k,s,False,(w,n))==h,
              "formula")
    put(path/"prices.json",dict(prices=prices,fixed=fixed,formulas=grid))
    recommendations = [E.locked(st.public()) for st in states]
    with (path/"predictions.jsonl").open("xb") as f:
        for i,pred in enumerate(recommendations):
            f.write(encode([i,json.loads(pred)]))
    put(path/"lock.json",sha256((path/"predictions.jsonl").read_bytes()).hexdigest())
    with (path/"key.jsonl").open("xb") as f:
        for st in states:
            f.write(encode([st.key(),E.answer(st)]))
    panel = [s for s in states if s.row in E.ACTIVE and s.w*s.n and s.strength in (F(1,4),F(3,4))]
    E.check_fixture(b"".join(E.fixture_bytes(panel)),CONTROL_PIN)
    panels = defaultdict(Counter)
    risks = defaultdict(Counter)
    count = 0
    with (path/"pairs.jsonl").open("xb") as f, (path/"states.csv").open("x",newline="") as out:
        writer = csv.writer(out,lineterminator="\n")
        for i,(st,pred) in enumerate(zip(states,recommendations,strict=True)):
            trace = list(E.pairs(st))
            for atom,k,d in trace:
                f.write(encode([i,atom,asdict(k),asdict(d)]))
                count += 1
            r = E.score(st,pred,trace)
            hist = r.pop("histogram")
            if not i:
                writer.writerow(["row","s","d","w","n","j","m",*r])
            writer.writerow([st.row,ratio(st.strength),st.d,st.w,st.n,st.j,ratio(F(st.j,64)),
                             *(ratio(x) if type(x) is F else int(x) for x in r.values())])
            key = (st.row,ratio(st.strength),st.d,st.w,st.n)
            for subset in ("all","switch","to_keep","to_discard"):
                bucket = risks[key,subset]
                if (subset=="all" or subset=="switch" and r["switch"] or
                    subset=="to_keep" and r["switch"]==1 or subset=="to_discard" and r["switch"]==-1):
                    bucket.update(hist)
            settings = [("nominal",(r["gain"],r["harmful"],r["missed"],r["switch"]))]
            if r["c"]:
                settings.extend((ratio(x),E.ratio_loss(st,x)) for x in E.RATIOS)
            for label,(gain,harm,miss,switch) in settings:
                panels[key,label].update(dict(states=1,gain=gain,harm_loss=harm,miss_loss=miss,
                    harmful=int(harm>0),missed=int(miss>0),useful=int(gain>0),
                    neutral=int(bool(switch) and not gain),agreement=int(not switch)))
    check(count==60928,"control pairs")
    with (path/"panels.csv").open("x",newline="") as out:
        writer = csv.writer(out,lineterminator="\n")
        writer.writerow(["row","s","d","w","n","rule","states","gain","harm_loss","miss_loss",
                         "harmful","missed","useful","neutral","agreement","mean"])
        for (key,label),stats in panels.items():
            check(stats["states"]==17,"incomplete panel")
            writer.writerow([*key,label,*(ratio(x) if type(x) is F else x for x in stats.values()),
                             ratio(stats["gain"]/17)])
    with (path/"risk.jsonl").open("xb") as out:
        for key,hist in risks.items():
            n = sum(hist.values())
            gain = sum(x*y for x,y in hist.items())
            if key[1]=="all":
                check(gain==16*panels[key[0],"nominal"]["gain"], "control trace sum")
            out.write(encode(dict(key=key,count=n,histogram=sorted(hist.items()),
                       mean=gain/n if n else None, worst=min((x for x in hist if x<0),default=None),
                       p_loss=F(sum(y for x,y in hist.items() if x<0),n) if n else None,
                       downside=sum((x*y for x,y in hist.items() if x<0),F(0))/n if n else None)))
    put(path/"checks.json",dict(verified=CONTROL_PIN,pairs=count,states=len(states),formula_cases=len(grid)))


def worlds(path, profiles):
    table = {}
    with (path/"pairs.jsonl").open("xb") as file:
        for i,t in enumerate(profiles):
            for b,budget in enumerate(P.BUDGETS):
                table[i,b] = W.enumerate_world(t,budget,lambda r:file.write(encode([i,b,r])))
    return table


def recommendation(beta,b,r):
    w,n = P.BUDGETS[b]
    x,y,z = [F(k,2)-1 for k in r]
    return [decide(beta,m=m,w=w,n=n,x_I=x,x_L=y,x_X=z) for m in W.MARGINS]


def lock(path,raw):
    seeds = W.seeds(raw)
    train = W.profiles(False)
    labels = worlds(path,train)
    put(path/"train.json",dict(profiles=train,seed_sha256=W.SEED_PIN,
                                labels=[(k,v[0]) for k,v in labels.items()]))
    count = 0
    with (path/"fits.jsonl").open("xb") as fits,(path/"predictions.jsonl").open("xb") as predictions:
        for i,seed in enumerate(seeds):
            for b in range(4):
                beta = W.fit_budget(seed,b,train,[labels[j,b][0] for j in range(len(train))])
                fits.write(encode([i,b,beta,sha256(encode(beta)).hexdigest()]))
                for r in W.CUES:
                    for j,(hat,a) in enumerate(recommendation(beta,b,r)):
                        predictions.write(encode([i,b,r,j-8,hat,a]))
                        count += 1
    check(count==272000,"lock count")
    put(path/"lock.json",dict(count=count,sha256=sha256((path/"predictions.jsonl").read_bytes()).hexdigest()))


def read_block(f,i,b):
    block = []
    for r in W.CUES:
        actions = []
        for j in range(-8,9):
            seed,budget,cue,margin,h,a = json.loads(next(f))
            check((seed,budget,tuple(cue),margin)==(i,b,r,j) and type(a) is int and a in (0,1),"lock keys")
            if not actions:
                hat = F(h)
            check(F(h)==hat,"inconsistent forecast")
            actions.append(a)
        block.append((hat,tuple(actions)))
    return block


def score(path, locked):
    """Join only committed decisions. Sum signed differences before mixing profiles."""
    test = W.profiles(True)
    weights = [W.distribution(t) for t in test]
    for t,p in zip(test,weights):
        W.check_weights(t,p)
    with (path/"key.jsonl").open("xb") as file:
        for i,t in enumerate(test):
            for b,budget in enumerate(P.BUDGETS):
                contributions = [(1 if x>0 else -1)*P.priced_effect(k,abs(x),*budget)/3 if x else F(0)
                                 for k,x in zip("ILX",t)]
                c = sum(contributions)
                file.write(encode(dict(profile=i,budget=b,parts=contributions,c=c,
                                       switches=[j-8 for j,m in enumerate(W.MARGINS) if (m+c>0)!=(m>0)])))
    put(path/"test.json",dict(profiles=test,cues=W.CUES,weights=weights))
    answers = worlds(path,test)
    panels = defaultdict(Counter)
    ratios = S.bins()
    switches = defaultdict(lambda:defaultdict(Counter))
    samples = []
    with (locked/"predictions.jsonl").open("rb") as f, (path/"decisions.jsonl").open("xb") as out:
        for seed in range(32):
            sums = defaultdict(Counter)
            for b in range(4):
                block = read_block(f,seed,b)
                for i,t in enumerate(test):
                    c = answers[i,b][0]
                    result = S.summarize(c,block,weights[i],ratios,switches[i,b])
                    out.write(encode([seed,i,b,S.normalized(result)]))
                    active = "".join(k for x,k in zip(t,"ILX") if x) or "null"
                    signs = tuple((x>0)-(x<0) for x in t)
                    for key in ("all",S.group(t)):
                        sums[key].update(result)
                    for key in (("world",i,b),("profile",i),("budget",b),("channel",active),
                                ("magnitudes",tuple(abs(x) for x in t if x)),("orientation",signs),
                                ("group",S.group(t)),("effect","zero" if not c else "nonzero")):
                        panels[key].update(result)
            samples.append({g:sums[g]["gain"]/sums[g]["mass"] for g in S.GROUPS})
        check(not f.read(1),"extra locked prediction")
    with (path/"panels.jsonl").open("xb") as out:
        for key,row in panels.items():
            out.write(encode([key,S.normalized(row)]))
    put(path/"ratios.json",[(k,S.normalized(r)) for k,r in ratios.items()])
    check(sum(r["count"] for r in ratios.values())==10064000, "join cardinality")
    with (path/"risk.jsonl").open("xb") as out:
        for key,by_margin in switches.items():
            for conditional in (False,True):
                gain = F(0)
                for channel,hist in answers[key][1].items():
                    risk = S.atom_risk(hist,by_margin,conditional)
                    out.write(encode([key,channel,conditional,risk]))
                    gain += risk["gain"]/3
                check(gain==panels[("world",*key)]["gain"],"atom identity")
    stats = S.verdict(samples)
    for g in S.GROUPS:
        totals = [v for k,v in panels.items() if k[0]=="profile" and (g=="all" or S.group(test[k[1]])==g)]
        check(sum(v["gain"] for v in totals)/sum(v["mass"] for v in totals)==stats["groups"][g]["mean"],
              "independent profile sum")
    put(path/"verdict.json",stats)


INVENTORY = {
    "controls": {"prices.json","predictions.jsonl","lock.json","key.jsonl","pairs.jsonl","states.csv",
                 "panels.csv","risk.jsonl","checks.json"},
    "lock": {"pairs.jsonl","train.json","fits.jsonl","predictions.jsonl","lock.json"},
}


def check_previous(path, phase, pin):
    names = INVENTORY[phase] | {"manifest.json","SHA256SUMS"}
    check({f.name for f in path.iterdir()} == names and
          all(f.is_file() and not f.is_symlink() and f.stat().st_size for f in path.iterdir()),"prior inventory")
    check((path/"manifest.json").read_bytes()==encode(dict(phase=phase,manifest=pin)),"wrong prior manifest")
    if phase=="controls":
        check((path/"checks.json").read_bytes()==encode(dict(verified=CONTROL_PIN,pairs=60928,
              states=3808,formula_cases=48)), "control STOP")
        check((path/"lock.json").read_bytes()==encode(sha256((path/"predictions.jsonl").read_bytes()).hexdigest()),
              "controls lock digest")


def verify_predictions(path, replicates=32):
    """Check all forecast bytes from committed fits without drawing or refitting."""
    raw = (path/"predictions.jsonl").read_bytes()
    check((path/"lock.json").read_bytes() == encode(dict(count=replicates*4*125*17,
          sha256=sha256(raw).hexdigest())), "lock digest or count")
    with (path/"fits.jsonl").open("rb") as fits, (path/"predictions.jsonl").open("rb") as pred:
        for i in range(replicates):
            for b in range(4):
                line = fits.readline()
                check(line,"missing fitted coefficients")
                beta = tuple(map(F,json.loads(line)[2]))
                check(len(beta)==3 and line==encode([i,b,beta,sha256(encode(beta)).hexdigest()]),"fit binding")
                for r in W.CUES:
                    for j,(hat,a) in enumerate(recommendation(beta,b,r)):
                        check(pred.readline()==encode([i,b,r,j-8,hat,a]), "forecast does not match fit")
        check(not fits.read(1) and not pred.read(1),"unexpected fit or prediction")


def verify_train(path,raw):
    W.seeds(raw)
    train = W.profiles(False)
    labels = [((i,b),W.effect(t,budget)) for i,t in enumerate(train) for b,budget in enumerate(P.BUDGETS)]
    check((path/"train.json").read_bytes()==encode(dict(profiles=train,seed_sha256=sha256(raw).hexdigest(),
          labels=labels)),"changed train binding")
    verify_predictions(path)


def authorization(plan, pin):
    prefix = "| R1-PAPERC-Q2-ORACLE-V3 |"
    rows = [line for line in plan.splitlines() if line.startswith(prefix)]
    expected = (prefix+" Approved (coordinator, under R1-COORDINATOR-EXPERIMENT-AUTHORITY). "
                "One Mac CPU synthetic controls, lock and score sequence for manifest "+pin+
                ". No retry, real data or downstream stage. |")
    check(rows == [expected],"missing published manifest authorization")


def main(phase):
    wall, cpu = time.perf_counter(), time.process_time()
    check(phase in ("controls","lock","score"),"bad phase")
    raw = MANIFEST.read_bytes()
    check(raw == encode(manifest()),"changed launch manifest")
    check(not git("status","--porcelain"),"unclean checkout")
    # The operator verifies the signature, decision and review before invocation.
    # Require the published authorization to bind this exact manifest as well.
    plan = git("show","origin/main:docs/r1/PLAN.md").decode()
    pin = sha256(raw).hexdigest()
    authorization(plan,pin)
    inputs = {name:git("show",f"{DESIGN}:{DOCS}{name}") for name in PINS}
    check(all(sha256(data).hexdigest()==PINS[name] for name,data in inputs.items()),"design drift")
    target = OUT/phase
    if phase!="controls":
        check_previous(OUT/"controls","controls",pin)
        verify(OUT/"controls")
    if phase=="score":
        check_previous(OUT/"lock","lock",pin)
        verify(OUT/"lock")
        verify_train(OUT/"lock",inputs["training-seeds-v3.txt"])
    target.mkdir(parents=True,exist_ok=False)
    put(target/"manifest.json",dict(phase=phase,manifest=sha256(raw).hexdigest()))
    if phase=="controls":
        controls(target)
    elif phase=="lock":
        lock(target,inputs["training-seeds-v3.txt"])
    else:
        score(target,OUT/"lock")
    seal(target)
    print(json.dumps(dict(phase=phase, cpu_seconds=time.process_time()-cpu,
                          wall_seconds=time.perf_counter()-wall,
                          maxrss=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,
                          bytes=sum(p.stat().st_size for p in target.iterdir()),
                          seal=sha256((target/"SHA256SUMS").read_bytes()).hexdigest())))


if __name__=="__main__":
    main(sys.argv[1])
