"""Synthetic v3 law, exact paired tapes, training draws and rational ridge fit."""
from collections import Counter
from fractions import Fraction as F
from hashlib import sha256
from itertools import product
from math import comb
import re

from .oracle_exact import ATOMS, proposal
from .oracle_prices import BUDGETS, OFFERS, decision_tree, move, price, priced_effect

SEED_PIN = "0f8f25b2adcbcec586b8a1c5623ded4b371df594939350e8ad07ad8949cd0e75"
CUES = tuple(product(range(5),repeat=3))
MARGINS = tuple(F(j,192) for j in range(-8,9))


def check(ok, reason):
    if not ok:
        raise ValueError(reason)


def profiles(test):
    mags = (F(1,4),F(3,4)) if test else (F(1,2),F(1))
    values = [F(0), *mags, *(-v for v in mags)]
    return tuple(sorted(t for t in product(values,repeat=3)
                        if sum(map(bool,t)) == 1 or (min(t)<0<max(t) and 0 in t)
                        or (test and not any(t))))


def validate_split(train, test):
    check(not set(train).intersection(test) and train == profiles(False) and test == profiles(True),
          "overlap or altered roster")


def seeds(raw, pin=SEED_PIN):
    check(sha256(raw).hexdigest() == pin and re.fullmatch(rb"(?:[a-f0-9]{64}\n){32}",raw),
          "seed file format or digest")
    lines = raw.decode("ascii").splitlines()
    check(len(set(lines)) == 32, "duplicate seed")
    return lines


def cue(seed, profile, i, b, draw):
    values = []
    for k,t in enumerate(profile):
        threshold = 128+96*t
        count = sum(sha256(f"q2-v3|{seed}|train|{i}|{b}|{draw}|{k}|{j}".encode("ascii")).digest()[0]
                    < threshold for j in range(4))
        values.append(F(count,2)-1)
    return tuple(values)


def mass(t, r):
    p = (1+3*t/4)/2
    return comb(4,r)*p**r*(1-p)**(4-r)


def distribution(profile):
    p = [[mass(t,r) for r in range(5)] for t in profile]
    return tuple(p[0][i]*p[1][j]*p[2][k] for i,j,k in CUES)


def check_weights(t, weights):
    check(len(weights) == 125 and min(weights)>0 and sum(weights)==1 and
          tuple(weights)==distribution(t), "incorrect cue law")


def effect(t,b):
    return sum((1 if s>0 else -1)*priced_effect(k,abs(s),*b) if s else F(0)
               for k,s in zip("ILX",t))/3


def branch(k, t, keep, budget, atom, tape):
    w,n = budget
    favored = (t>0) if keep else (t<0)
    channel = k if t else {"I":"I-late","L":"L-common","X":"X-common"}[k]
    timing, obs, post, truth = proposal(channel,abs(t),favored,*atom)
    execute = post > price(w,n)
    gain = truth if execute else F(0)
    n -= 1
    w -= execute
    actions = []
    for v in tape:
        if not w or not n:
            actions.append("unused")
            continue
        run,take,w,n = move(w,n,v)
        actions.append("keep" if take else "discard" if run else "skip")
        if take:
            gain += v
    return dict(timing=timing, observation=obs, posterior=post, truth=truth, execute=execute,
                tail=actions, runs=budget[0]-w, calls=budget[1]-n, gain=gain)


def observable_value(k,t,keep,budget):
    """Integrate hidden signs inside observation groups before choosing the special action."""
    w,n = budget
    skip = decision_tree(w,n-1)[0]
    run = decision_tree(w-1,n-1)[0]
    grouped = {}
    favored = t>0 if keep else t<0
    for theta,u in ATOMS:
        if k=="I":
            z = theta if u < 4*(1+abs(t)) else -theta
            obs, truth = (z if favored else None), F(theta,4)
        elif k=="L":
            obs = u < (4*(1+abs(t)) if favored else 4)
            truth = F(int(obs),4)
        else:
            obs = u < 4
            truth = abs(t)/4 if favored and obs else F(0)
        grouped.setdefault(obs,[]).append(truth)
    return sum(max(skip*len(xs),run*len(xs)+max(F(0),sum(xs))) for xs in grouped.values())/16


def enumerate_world(profile, budget, emit=None):
    """Enumerate both branches once at margin zero, including every unused suffix."""
    hist = {}
    total = F(0)
    for k,t in zip("ILX",profile):
        sums = [F(0),F(0)]
        differences = Counter()
        for atom,tape in product(ATOMS, product(OFFERS,repeat=budget[1]-1)):
            d,a = [branch(k,t,keep,budget,atom,tape) for keep in (False,True)]
            if emit is not None:
                emit(dict(channel=k,atom=atom,tape=tape,discard=d,keep=a))
            sums[0] += d["gain"]
            sums[1] += a["gain"]
            differences[a["gain"]-d["gain"]] += 1
        size = 16*3**(budget[1]-1)
        check(sum(differences.values()) == size, "pair count")
        for i in (0,1):
            check(sums[i]/size == observable_value(k,t,i,budget), "backward induction mismatch")
        hist[k] = differences
        total += (sums[1]-sums[0])/size
    check(total/3 == effect(profile,budget), "channel formula mismatch")
    return total/3, hist


def ridge(rows):
    """Input is exclusively (three public cues, exact training label)."""
    matrix = [[F(int(i==j)) for j in range(4)] for i in range(3)]
    for x,y in rows:
        check(len(x)==3 and all(type(v) is F for v in (*x,y)), "training fields")
        for i in range(3):
            for j,v in enumerate((*x,y)):
                matrix[i][j] += x[i]*v
    for i in range(3):
        pivot = matrix[i][i]
        check(pivot>0,"nonpositive pivot")
        matrix[i] = [v/pivot for v in matrix[i]]
        for j in range(3):
            if i!=j:
                matrix[j] = [a-matrix[j][i]*b for a,b in zip(matrix[j],matrix[i])]
    return tuple(row[-1] for row in matrix)


def fit_budget(seed, b, train, labels):
    check(len(set(train))==len(train)==len(labels), "training row identity")
    check(all(y == effect(t,BUDGETS[b]) for t,y in zip(train,labels)), "substituted label")
    check(sum(labels)==0, "budget-only baseline")
    return ridge((cue(seed,t,i,b,j),labels[i]) for i,t in enumerate(train) for j in range(8))
