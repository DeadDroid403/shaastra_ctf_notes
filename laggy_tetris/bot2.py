import sys,os
sys.path.insert(0,os.path.dirname(__file__))
from eng import G,W,H,PLAY,WIN,DIE,MW,MA

WT={"a":-4.500158825082766,"b":3.4181268101392694,"c":-3.2178882868487753,"d":-9.348695305445199,"e":-7.899265427351652,"f":-3.3855972247263626}

def hts(bd):
    r=[0]*W
    for x in range(W):
        for y in range(H):
            if bd[y][x]!=0:
                r[x]=H-y
                break
    return r

def feats(bd,clr,lh):
    hs=hts(bd)
    holes=0
    for x in range(W):
        top=H-hs[x]
        y=top+1
        while y<H:
            if bd[y][x]==0:
                holes+=1
            y+=1
    rt=0
    for y in range(H):
        pv=1
        for x in range(W):
            cc=1 if bd[y][x]!=0 else 0
            if cc!=pv:
                rt+=1
            pv=cc
        if pv==0:
            rt+=1
    ct=0
    for x in range(W):
        pv=1
        for y in range(H):
            cc=1 if bd[y][x]!=0 else 0
            if cc!=pv:
                ct+=1
            pv=cc
        if pv==0:
            ct+=1
    wl=0
    for x in range(W):
        lf = hs[x-1] if x>0 else H
        rg = hs[x+1] if x<W-1 else H
        if hs[x]<lf and hs[x]<rg:
            dp=min(lf,rg)-hs[x]
            wl+=dp*(dp+1)//2
    return WT["a"]*lh+WT["b"]*clr+WT["c"]*rt+WT["d"]*ct+WT["e"]*holes+WT["f"]*wl

RS={0:"",1:"X",2:"XX",3:"Z"}

def gen():
    for rot in (0,1,2,3):
        for dx in range(-7,8):
            mv = ("L"*(-dx)) if dx<0 else ("R"*dx)
            yield RS[rot]+mv+"H"

def pick(g):
    best=None; bsc=None
    seen={}
    sl=g.lk
    for pl in gen():
        c=g.cp()
        bl=c.ln
        for ch in pl:
            c.act(ch)
            if c.st!=PLAY:
                break
        if c.lk!=sl+1:
            continue
        if c.st==DIE:
            continue
        clr=c.ln-bl
        key=tuple(tuple(r) for r in c.bd)
        if key in seen and len(pl)>=seen[key]:
            continue
        seen[key]=len(pl)
        hs=hts(c.bd)
        lh=max(hs) if max(hs) else 0
        sc=feats(c.bd,clr,lh)
        sc-=0.001*len(pl)
        if bsc is None or sc>bsc:
            bsc=sc; best=pl
    return best

def run(a,b):
    g=G(a,b)
    wins=[]
    cur=""
    gd=0
    while g.st==PLAY and len(wins)<MW:
        gd+=1
        if gd>5000:
            break
        pl=pick(g)
        if pl is None:
            g.ew()
            wins.append(cur)
            cur=""
            continue
        if len(cur)+len(pl)>MA:
            g.ew()
            wins.append(cur)
            cur=""
            if g.st!=PLAY:
                break
            continue
        for ch in pl:
            g.act(ch)
            if g.st!=PLAY:
                break
        cur+=pl
        if g.st==WIN:
            wins.append(cur)
            break
        if g.st==DIE:
            break
    return g,wins

def chk(a,b,wins):
    g=G(a,b)
    for w in wins:
        g.aw(w)
        if g.st!=PLAY:
            break
    return g

if __name__=="__main__":
    import time
    from rec import getstate
    nums=[1636776855597959,3205446439848232,2348492767957410,2528655330397608]
    st=getstate(nums)
    t0=time.time()
    g,wins=run(*st)
    dt=time.time()-t0
    print(dt)
    print({0:"playing",1:"WON",2:"LOST"}[g.st],g.ln,len(wins),g.lk,g.gb)
    for i,w in enumerate(wins):
        print(i+1,len(w),w)
    gv=chk(*st,wins)
    print({0:"playing",1:"WON",2:"LOST"}[gv.st],gv.ln)
