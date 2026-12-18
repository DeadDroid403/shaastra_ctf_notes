import z3

MASK=(1<<64)-1

def getstate(nums):
    x=z3.BitVec('x',64)
    y=z3.BitVec('y',64)
    cur=[x,y]
    sv=z3.Solver()
    for n in nums:
        p=cur[0]
        q=cur[1]
        np0=q
        p2=p^(p<<23)
        np1=p2^q^z3.LShR(p2,18)^z3.LShR(q,5)
        o=np1+q
        sv.add(z3.LShR(o,12)==n)
        cur=[np0,np1]
    if sv.check()!=z3.sat:
        return None
    m=sv.model()
    return (m[x].as_long()&MASK, m[y].as_long()&MASK)


if __name__=="__main__":
    import sys,os,time
    sys.path.insert(0,os.path.dirname(__file__))
    from eng import G

    nums=[1636776855597959,3205446439848232,2348492767957410,2528655330397608]
    want="ZLTSOIJJOLSTIZZTJILOSZTOJLISJIOZSTLSTZLIOJ"

    t0=time.time()
    st=getstate(nums)
    print(st, time.time()-t0)
    g=G(st[0],st[1])
    print(g.sc==nums)
    print(g.deal.decode())
    print(g.deal.decode()==want)
