import sys,os,time,json,urllib.request
sys.path.insert(0,os.path.dirname(__file__))
from rec import getstate
from bot2 import run,chk
from eng import WIN

U="http://34.100.195.217:8081"

def hit(p,o):
    d=json.dumps(o).encode()
    rq=urllib.request.Request(U+p,data=d,headers={"Content-Type":"application/json"})
    with urllib.request.urlopen(rq,timeout=20) as r:
        return r.status,json.loads(r.read().decode())

def main():
    sc,st1=hit("/api/start",{})
    t0=time.time()
    print(sc,st1["deal"])
    nums=st1["scores"]
    tok=st1["token"]
    dl=st1["deal"]

    a,b=getstate(nums)
    from eng import G
    g0=G(a,b)
    assert g0.deal.decode()==dl
    assert g0.sc==nums
    print("ok seed")

    g,wins=run(a,b)
    stn={0:"playing",1:"WON",2:"LOST"}[g.st]
    print(stn,g.ln,len(wins))
    gv=chk(a,b,wins)
    assert gv.st==WIN
    print("replay ok")

    need=len(wins)*2.0
    wu=need-0.5+1.5
    while time.time()-t0<wu:
        time.sleep(0.2)
    print(time.time()-t0,"sending")

    c2,r2=hit("/api/play",{"token":tok,"windows":wins})
    print(c2)
    print(json.dumps(r2,indent=2))
    if r2.get("status")=="won":
        print("FLAG",r2.get("flag"))

if __name__=="__main__":
    main()
