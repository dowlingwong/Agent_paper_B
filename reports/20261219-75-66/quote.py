from decimal import Decimal as D
from math import ceil
x = [687,964,1238,1374,1147,1303,1014,1212]
def manager(n,a,b):
    return D('.301912')*n+D('.001358400')*a+D('.028934645')*b
cold = D('17.787096')+D('43.357235')+D('14.671')+D('11.086519')
assert sum(x)==8939
for q in (D(1),D('1.25')):
    greedy=q*(cold+manager(8,sum(x),8*128))
    assert ceil(greedy)<=339
    y=80*1024
    m=manager(80,80*32768-y,y)
    span=q*(4*(m+D('200.127519'))+2*D('112.392880')+D('61.144331'))
    rows=[364,364,426 if q==1 else 526,max(5342,ceil(span))+25,120]+[max(6677,ceil(span))+25]*4
    total=3024+sum(rows)
    assert total+9800 <= D('46.449445')*3600
    print(q,greedy,span,rows,sum(rows[:4]),total,total+9800)
