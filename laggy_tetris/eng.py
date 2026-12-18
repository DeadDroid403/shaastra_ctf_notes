MASK = (1 << 64) - 1

W = 10
H = 20
TL = 50
MW = 15
MA = 64
GE = 2
OB = 6
LS = 4
PCS = b"IJLOSTZ"

class R:
    def __init__(s, a, b):
        if a==0 and b==0:
            a,b=1,2
        s.s = [a & MASK, b & MASK]

    @classmethod
    def frm(cls, seed):
        a = int.from_bytes(seed[0:8], "little")
        b = int.from_bytes(seed[8:16], "little")
        return cls(a,b)

    def nx(s):
        s1 = s.s[0]
        s0 = s.s[1]
        s.s[0] = s0
        s1 ^= (s1<<23) & MASK
        s.s[1] = (s1^s0^(s1>>18)^(s0>>5)) & MASK
        return (s.s[1]+s0) & MASK

    def blw(s,n):
        return ((s.nx()>>11)*n)>>53


def mkbag(r):
    b=[0,1,2,3,4,5,6]
    i=6
    while i>0:
        j=r.blw(i+1)
        tmp=b[i]; b[i]=b[j]; b[j]=tmp
        i-=1
    return b


def bc(k):
    if k==0: return ([(0,1),(1,1),(2,1),(3,1)],4)
    if k==1: return ([(0,0),(0,1),(1,1),(2,1)],3)
    if k==2: return ([(2,0),(0,1),(1,1),(2,1)],3)
    if k==3: return ([(1,0),(2,0),(1,1),(2,1)],4)
    if k==4: return ([(1,0),(2,0),(0,1),(1,1)],3)
    if k==5: return ([(1,0),(0,1),(1,1),(2,1)],3)
    return ([(0,0),(1,0),(1,1),(2,1)],3)


def cl(k,rot):
    base,n = bc(k)
    c=list(base)
    if k==3:
        return c
    for _ in range(rot%4):
        c=[(n-1-y,x) for (x,y) in c]
    return c


KJ = [
 [(0,0),(-1,0),(-1,1),(0,-2),(-1,-2)],
 [(0,0),(1,0),(1,1),(0,-2),(1,-2)],
 [(0,0),(1,0),(1,-1),(0,2),(1,2)],
 [(0,0),(1,0),(1,-1),(0,2),(1,2)],
 [(0,0),(1,0),(1,1),(0,-2),(1,-2)],
 [(0,0),(-1,0),(-1,1),(0,-2),(-1,-2)],
 [(0,0),(-1,0),(-1,-1),(0,2),(-1,2)],
 [(0,0),(-1,0),(-1,-1),(0,2),(-1,2)],
]
KI = [
 [(0,0),(-2,0),(1,0),(-2,-1),(1,2)],
 [(0,0),(-1,0),(2,0),(-1,2),(2,-1)],
 [(0,0),(-1,0),(2,0),(-1,2),(2,-1)],
 [(0,0),(2,0),(-1,0),(2,1),(-1,-2)],
 [(0,0),(2,0),(-1,0),(2,1),(-1,-2)],
 [(0,0),(1,0),(-2,0),(1,-2),(-2,1)],
 [(0,0),(1,0),(-2,0),(1,-2),(-2,1)],
 [(0,0),(-2,0),(1,0),(-2,-1),(1,2)],
]

class P:
    __slots__=("k","r","x","y")
    def __init__(s,k,r,x,y):
        s.k=k;s.r=r;s.x=x;s.y=y
    def cp(s):
        return P(s.k,s.r,s.x,s.y)


PLAY,WIN,DIE=0,1,2

class G:
    def __init__(g, a, b):
        g.rng = R(a,b)
        g.sc = [g.rng.nx()>>12 for _ in range(LS)]
        g.q=[]
        for _ in range(OB):
            g.q += mkbag(g.rng)
        g.deal = bytes(PCS[k] for k in g.q)
        g.bd = [[0]*W for _ in range(H)]
        g.cur = P(0,0,3,0)
        g.ln=0
        g.wn=0
        g.gb=0
        g.lk=0
        g.st=PLAY
        g.rs=""
        g.sp()

    def cp(g):
        o = G.__new__(G)
        o.rng = R.__new__(R)
        o.rng.s=[g.rng.s[0],g.rng.s[1]]
        o.sc=g.sc
        o.q=list(g.q)
        o.deal=g.deal
        o.bd=[row[:] for row in g.bd]
        c=g.cur
        o.cur=P(c.k,c.r,c.x,c.y)
        o.ln=g.ln;o.wn=g.wn;o.gb=g.gb;o.lk=g.lk;o.st=g.st;o.rs=g.rs
        return o

    def sp(g):
        if not g.q:
            g.q += mkbag(g.rng)
        k = g.q.pop(0)
        g.cur = P(k,0,3,0)
        if not g.ft(g.cur):
            g.ded("spawn blocked")

    def ded(g, why):
        g.st=DIE
        g.rs=why

    def ft(g, p):
        for cx,cy in cl(p.k,p.r):
            x=p.x+cx; y=p.y+cy
            if x<0 or x>=W or y<0 or y>=H:
                return False
            if g.bd[y][x]!=0:
                return False
        return True

    @staticmethod
    def pc(p):
        c = cl(p.k,p.r)
        return [(p.x+cx,p.y+cy) for (cx,cy) in c]

    def mv(g,dx,dy):
        p=g.cur.cp()
        p.x+=dx; p.y+=dy
        if g.ft(p):
            g.cur=p
            return True
        return False

    def rot(g,cw):
        if g.cur.k==3:
            return
        f=g.cur.r
        t=(f+1)%4 if cw else (f+3)%4
        idx=f*2+(0 if cw else 1)
        tbl = KI if g.cur.k==0 else KJ
        for kx,ky in tbl[idx]:
            p=P(g.cur.k,t,g.cur.x+kx,g.cur.y-ky)
            if g.ft(p):
                g.cur=p
                return

    def lck(g):
        g.lk+=1
        for x,y in G.pc(g.cur):
            g.bd[y][x]=g.cur.k+1
        c=0
        y=H-1
        while y>=0:
            if all(v!=0 for v in g.bd[y]):
                r=y
                while r>0:
                    g.bd[r]=g.bd[r-1]
                    r-=1
                g.bd[0]=[0]*W
                c+=1
            else:
                y-=1
        g.ln+=c
        if g.ln>=TL:
            g.st=WIN
            return
        g.sp()

    def gar(g):
        h = g.rng.blw(W)
        if any(v!=0 for v in g.bd[0]):
            g.ded("garbage topout")
            return
        for r in range(H-1):
            g.bd[r]=g.bd[r+1]
        row=[8]*W
        row[h]=0
        g.bd[H-1]=row
        g.gb+=1
        if not g.ft(g.cur):
            p=g.cur.cp()
            p.y-=1
            if g.ft(p):
                g.cur=p
            else:
                g.ded("garbage crush")

    def act(g, ch):
        if g.st!=PLAY:
            return
        if ch=='L': g.mv(-1,0)
        elif ch=='R': g.mv(1,0)
        elif ch=='X': g.rot(True)
        elif ch=='Z': g.rot(False)
        elif ch=='D': g.mv(0,1)
        elif ch=='H':
            while g.mv(0,1): pass
            g.lck()

    def ew(g):
        if g.st!=PLAY:
            return
        if not g.mv(0,1):
            g.lck()
            if g.st!=PLAY:
                return
        g.wn+=1
        if g.wn%GE==0:
            g.gar()
            if g.st!=PLAY:
                return
        if g.wn>=MW:
            g.ded("timeout")

    def aw(g, acts):
        for ch in acts:
            g.act(ch)
            if g.st!=PLAY:
                return
        g.ew()
