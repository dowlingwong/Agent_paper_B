"""Pure rational summaries for locked recommendations. No fitting."""
from collections import Counter, defaultdict
from fractions import Fraction as F
from functools import lru_cache
from math import sqrt

from .cue_worlds import CUES, MARGINS, check

GROUPS = ("all","single","opposing","null")
FORECAST = dict(zip(GROUPS,(F(129,10**6), F(457,10**6), F(-10,10**6), F(-478,10**6))))
BINS = ("[0,1/2)", "[1/2,1)", "{1}", "(1,2)", "{2}", "(2,inf)")
DIRECTIONS = ("correct","zero","reversed")


def group(t):
    return ("null","single","opposing")[sum(bool(x) for x in t)]


def classify(mean, variance):
    check(variance>=0,"negative variance")
    if 32*mean**2 <= F(51,25)**2*variance:
        return "no improvement established"
    return "improvement" if mean>0 else "harm"


def interval(values):
    check(len(values)==32 and all(type(x) is F for x in values),"missing replicate")
    mean = sum(values)/32
    variance = sum((x-mean)**2 for x in values)/31
    half_sq = F(51,25)**2*variance/32
    return dict(gains=values, mean=mean, variance=variance, half_width_squared=half_sq,
                sd_display=f"{sqrt(variance):.12g}", low_display=f"{float(mean)-sqrt(half_sq):.12g}",
                high_display=f"{float(mean)+sqrt(half_sq):.12g}", minimum=min(values), maximum=max(values),
                signs=[sum((x>0)-(x<0)==s for x in values) for s in (-1,0,1)],
                verdict=classify(mean,variance))


def joint(labels):
    return all(labels[g]=="improvement" for g in GROUPS[:3])


def verdict(samples):
    for row in samples:
        check(37*row["all"] == 12*row["single"]+24*row["opposing"]+row["null"],"mixture identity")
    stats = {g:interval([r[g] for r in samples]) for g in GROUPS}
    for g,stat in stats.items():
        stat.update(predicted=FORECAST[g], difference=stat["mean"]-FORECAST[g])
    return dict(groups=stats,joint_pass=joint({g:s["verdict"] for g,s in stats.items()}))


def bucket(hat,c):
    if not c:
        return ("C=0", "zero" if not hat else "positive" if hat>0 else "negative")
    r = abs(hat/c)
    slot = 0 if r<F(1,2) else 1 if r<1 else 2 if r==1 else 3 if r<2 else 4 if r==2 else 5
    return BINS[slot], ("correct" if hat*c>0 else "zero" if not hat else "reversed")


def bins():
    return {(b,d):Counter() for b in (*BINS,"C=0")
            for d in (DIRECTIONS if b!="C=0" else ("zero","positive","negative"))}


@lru_cache(maxsize=4096)
def margin_stats(c, actions):
    """Averaging paired atoms commutes with the fixed decision at each margin."""
    stats = Counter()
    for m,a in zip(MARGINS,actions,strict=True):
        q = m+c
        am, best = int(m>0), int(q>0)
        switch = a-am
        gain = switch*q
        missed = abs(q) if a==am!=best else F(0)
        harm = max(F(0), -gain)
        check((best-a)*q == missed+harm,"regret identity")
        stats.update(dict(gain=gain, oracle_gain=(best-am)*q, vs_keep=(a-1)*q, vs_discard=a*q,
                          missed_loss=missed, harmful_loss=harm, regret=(best-a)*q,
                          missed=int(missed>0), harmful=int(harm>0), useful=int(gain>0),
                          neutral=int(bool(switch) and not gain), agreement=int(not switch),
                          to_keep=int(switch>0), to_discard=int(switch<0), immediate_tie=int(not m),
                          terminal_tie=int(not q), reversal=int(m*q<0)))
    return stats


def accumulate(dest, counts, weight, c, actions):
    dest["count"] += counts*17
    dest["mass"] += weight*17
    for name,value in margin_stats(c,actions).items():
        dest[name] += value*weight


def normalized(stats):
    mass = stats["mass"]
    return dict(count=stats["count"], mass=mass,
                means={k:v/mass for k,v in stats.items() if k not in ("mass","count")} if mass else None)


def summarize(c, predictions, weights, ratio_bins, switches):
    """One budget, replicate and profile. Preserve raw counts beside weighted totals."""
    by_key = defaultdict(Counter)
    for (hat,actions),p in zip(predictions,weights,strict=True):
        check(type(hat) is F and tuple(int(m+hat>0) for m in MARGINS)==actions,"altered predictions")
        cell = by_key[bucket(hat,c),actions]
        cell["n"] += 1
        cell["p"] += p
    total = Counter()
    for (bin_id,actions),counts in by_key.items():
        n,p = counts["n"],counts["p"]
        for dest in (total,ratio_bins[bin_id]):
            accumulate(dest,n,p,c,actions)
        for m,a in zip(MARGINS,actions):
            switch = a-int(m>0)
            switches[m,switch]["mass"] += p
            switches[m,switch]["count"] += n
    check(total["count"]==len(CUES)*17 and total["mass"]==17,"incomplete decisions")
    # Independent sum over the switch interval, using its arithmetic-series midpoint.
    alternate = F(0)
    for (hat,actions),prob in zip(predictions,weights):
        delta = sum(actions)-8
        alternate += prob*delta*(c+F(1-delta,384))
    check(alternate==total["gain"],"independent margin sum")
    return total


def atom_risk(hist, switches, conditional):
    weighted, counts = Counter(), Counter()
    for (margin,direction), cell in switches.items():
        if conditional and not direction:
            continue
        for diff,n in hist.items():
            z = direction*(margin+diff)
            weighted[z] += n*cell["mass"]
            counts[z] += n*cell["count"]
    scale = sum(hist.values())
    mass = sum(weighted.values(),F(0))/scale
    loss = sum((v*p for v,p in weighted.items() if v<0),F(0))
    negative = sum(p for v,p in weighted.items() if v<0)
    return dict(count=sum(counts.values()),mass=mass,
                histogram=[(v,counts[v],weighted[v]/scale,weighted[v]/sum(weighted.values())) for v in sorted(weighted)],
                loss_probability=negative/(scale*mass) if mass else None,
                negative_contribution=loss/(scale*mass) if mass else None,
                conditional_loss=loss/negative if negative else None,
                worst=min((v for v in weighted if v<0),default=None),
                gain=sum((v*p for v,p in weighted.items()),F(0))/scale)
