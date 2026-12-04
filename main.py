import json,os,sys,urllib.request as U,urllib.error as R
E=os.environ.get("MAKEFUN_ENV_URL")or sys.exit("MAKEFUN_ENV_URL is not set")
F="abcdefgh"
XY=[((i%4)*2+(i//4)%2,i//4)for i in range(32)]
ID={v:i for i,v in enumerate(XY)}
def nm(i):f,r=XY[i];return F[f]+str(r+1)
def sq(s):return ID[(F.index(s[0]),int(s[1])-1)]
def parse(p):
 q=p.split();return[{".":0,"b":1,"B":2,"w":-1,"W":-2}[c]for c in q[0]],1 if q[1]=="b"else-1,int(q[2])if len(q)>2 else 0
def dirs(p):
 if abs(p)==2:return[(1,1),(1,-1),(-1,1),(-1,-1)]
 d=1 if p>0 else-1;return[(1,d),(-1,d)]
def jumps(b,i,s,path,out):
 f,r=XY[i];p=b[i]
 for df,dr in dirs(p):
  a=(f+df,r+dr);c=(f+2*df,r+2*dr)
  if a in ID and c in ID:
   j,k=ID[a],ID[c]
   if b[j]*s<0 and b[k]==0:
    b2=b[:];b2[i]=b2[j]=0
    cr=abs(p)==1 and(c[1]==7 if p>0 else c[1]==0)
    b2[k]=2*s if cr else p;np=path+[k]
    if cr:out.append(np)
    else:
     n=len(out);jumps(b2,k,s,np,out)
     if len(out)==n:out.append(np)
def moves(b,s):
 caps=[]
 for i in range(32):
  if b[i]*s>0:jumps(b,i,s,[i],caps)
 if caps:return caps
 out=[]
 for i in range(32):
  if b[i]*s>0:
   f,r=XY[i]
   for df,dr in dirs(b[i]):
    if(f+df,r+dr)in ID and b[ID[(f+df,r+dr)]]==0:out.append([i,ID[(f+df,r+dr)]])
 return out
def apply(b,m):
 b=b[:];p=b[m[0]];b[m[0]]=0
 for a,c in zip(m,m[1:]):
  fa,ra=XY[a];fc,rc=XY[c]
  if abs(rc-ra)==2:b[ID[((fa+fc)//2,(ra+rc)//2)]]=0
 r=XY[m[-1]][1]
 if abs(p)==1 and(r==7 if p>0 else r==0):p=2*(1 if p>0 else-1)
 b[m[-1]]=p;return b
ADV=[0,1,3,6,10,15,22,0]
def ev(b):
 s=0
 for i,p in enumerate(b):
  if p:
   f,r=XY[i];c=3-abs(2*f-7)//2
   if abs(p)==1:
    v=100+(ADV[r]if p>0 else ADV[7-r])+c+(4 if r==(0 if p>0 else 7)else 0)
   else:v=185+c*2
   s+=v if p>0 else-v
 return s
def C(m):return abs(XY[m[1]][1]-XY[m[0]][1])==2
N=[0];BUD=8000;TT={}
def qs(b,s,a,be,nc):
 ms=moves(b,s)
 if not ms:return-100000
 if nc>=40:return 0
 if not C(ms[0]):return ev(b)*s
 best=-10**9
 for m in ms:
  N[0]+=1;v=-qs(apply(b,m),-s,-be,-a,nc+1)
  if v>best:best=v
  if v>a:a=v
  if a>=be:break
 return best
def search(b,s,d,a,be,nc,ply):
 if nc>=40:return 0
 if d<=0:return qs(b,s,a,be,nc)
 key=(tuple(b),s);h=TT.get(key)
 if h and h[0]>=d:
  v,fl=h[1],h[2]
  if fl==0:return v
  if fl==1 and v>a:a=v
  if fl==2 and v<be:be=v
  if a>=be:return v
 ms=moves(b,s)
 if not ms:return-100000+ply
 ms.sort(key=lambda m:-(C(m)*10+len(m)+(3 if abs(b[m[0]])==1 and XY[m[-1]][1]in(0,7)else 0)))
 best=-10**9;a0=a
 for m in ms:
  N[0]+=1
  if N[0]>BUD:break
  v=-search(apply(b,m),-s,d-1,-be,-a,0 if C(m)else nc+1,ply+1)
  if v>best:best=v
  if v>a:a=v
  if a>=be:break
 TT[key]=(d,best,0 if a0<best<be else(1 if best>=be else 2));return best
def choose(pos,legal):
 b,s,nc=parse(pos);L=set(legal);cand=[]
 for m in moves(b,s):
  t="".join(nm(i)for i in m)
  if t in L:cand.append((t,m))
 if not cand:return legal[0]
 if len(cand)==1:return cand[0][0]
 best=cand[0][0];d=3;N[0]=0
 while d<=14:
  a=-10**9;cur=None
  cand.sort(key=lambda x:0 if x[0]==best else 1)
  for t,m in cand:
   v=-search(apply(b,m),-s,d-1,-10**9,-a,0 if C(m)else nc+1,1)
   if v>a:a=v;cur=t
   if N[0]>BUD:break
  if cur and N[0]<=BUD:best=cur
  if N[0]>BUD:break
  d+=1
 return best
def post(p,body):
 q=U.Request(E+p,data=json.dumps(body).encode(),headers={"content-type":"application/json"})
 try:
  with U.urlopen(q)as r:return json.load(r)
 except R.HTTPError as e:sys.exit(f"{p}: HTTP {e.code} {e.read().decode(errors='replace')}")
while True:
 g=post("/game",{})
 if g["status"]=="done":break
 while g["status"]=="your_move":g=post("/move",{"game":g["game"],"move":choose(g["position"],g["legal_moves"])})
 print(f"game {g['game']}: {g['outcome']} by {g['reason']}",file=sys.stderr)
print(f"done: {g.get('wins')} won, {g.get('draws')} drawn, {g.get('losses')} lost",file=sys.stderr)
