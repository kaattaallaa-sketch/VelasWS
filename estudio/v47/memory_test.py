from itertools import product
def step(w,v,c,d,a,o,r):
    s=6 if not v else 5 if c or a and o else 4 if d else 2 if o else (3 if r else 0) if a and w else 1 if a else 0
    q=False if not v else w if c or a and o else True if d or o else False if a and r else w
    return s,q
n=0
for w,v,c,d,a,o,r in product((False,True),repeat=7):
    s,q=step(w,v,c,d,a,o,r)
    assert v or (s==6 and not q)
    assert not(v and (c or a and o)) or (s==5 and q==w)
    assert not(v and w and not c and not d and a and not o and not r) or (s==0 and q)
    assert not(v and w and not c and not d and a and not o and r) or (s==3 and not q)
    n+=1
w=False
for args,expected in [((1,0,0,1,0,0),1),((1,0,0,0,1,0),2),((1,0,0,1,0,0),0),((1,1,0,1,1,0),5),((1,0,0,1,0,1),3),((1,0,0,1,0,0),1),((1,0,1,0,0,0),4),((0,0,0,0,0,0),6)]:
    s,w=step(w,*args)
    assert s==expected
    print(s,w)
print(n,'memory combinations PASS; sequence PASS')
