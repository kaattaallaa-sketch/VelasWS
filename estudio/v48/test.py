from itertools import product
from collections import Counter
def event(s,l,h,low,high,c):
    if l>=h or not low<=c<=high or s not in (-1,1):return 0
    d=high>=h if s==1 else low<=l
    i=c<l if s==1 else c>h
    return 5 if d and i else 2 if d else 3 if i else 1
counts=Counter()
for s,l,h,low,high,c in product((-1,1),*([range(-3,4)]*5)):
    r=event(s,l,h,low,high,c)
    assert r==event(-s,-h,-l,-high,-low,-c)
    if l<h and low<=c<=high:
        d=high>=h if s==1 else low<=l
        i=c<l if s==1 else c>h
        assert (r==5)==(d and i)
        assert (r==1)==(not d and not i)
        assert (r==2)==(d and not i)
        assert (r==3)==(i and not d)
    else:assert r==0
    counts[r]+=1
print(sum(counts.values()),dict(counts),'PASS')
