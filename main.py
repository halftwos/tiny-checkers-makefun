import json,os,urllib.request
E=os.environ["MAKEFUN_ENV_URL"]
post=lambda p,b:json.load(urllib.request.urlopen(urllib.request.Request(E+p,data=json.dumps(b).encode(),headers={"content-type":"application/json"})))
SQ=[(i//4,2*(i%4)+(i//4)%2) for i in range(32)]
IX={s:i for i,s in enumerate(SQ)}
D=[(-1,-1),(-1,1),(1,-1),(1,1)]
JP=[]
for r,f in SQ:
 jp=[]
 for dr,df in D:jp.append((IX.get((r+dr,f+df),-1),IX.get((r+2*dr,f+2*df),-1)))
 JP.append(jp)
NM=["abcdefgh"[f]+str(r+1) for r,f in SQ];PM=[100+r*7+(5 if 2<=f<=5 else 0)+(3 if r==0 else 0) for r,f in SQ]
PK=[210+(6 if 2<=f<=5 and 2<=r<=5 else 0) for r,f in SQ]
MR=[IX[(7-r,7-f)] for r,f in SQ]
def ev(b):
 s=0
 for k in range(4):
  bb=b[k];t=(PM,PK,PM,PK)[k];sg=1 if k<2 else-1
  while bb:i=(bb&-bb).bit_length()-1;s+=sg*t[MR[i]if k>1 else i];bb&=bb-1
 return s
def gen(b,side):
 bm,bk,wm,wk=b;occ=bm|bk|wm|wk
 own=(bm,bk)if side==0 else(wm,wk);fwd=(2,3)if side==0 else(0,1)
 caps=[]
 def dfs(board,i,king,path):
  bm,bk,wm,wk=board;occ=bm|bk|wm|wk;foe=(wm|wk) if side==0 else(bm|bk);found=0
  for d in((0,1,2,3)if king else fwd):
   mid,land=JP[i][d]
   if land<0 or not foe>>mid&1 or occ>>land&1:continue
   found=1;nb=[bm,bk,wm,wk]
   if side==0:nb[2]&=~(1<<mid);nb[3]&=~(1<<mid)
   else:nb[0]&=~(1<<mid);nb[1]&=~(1<<mid)
   x=king+(2 if side else 0);nb[x]&=~(1<<i);nb[x]|=1<<land;r=SQ[land][0]
   if not king and r==(7 if side==0 else 0):
    nb[x]&=~(1<<land);nb[x+1]|=1<<land;caps.append((path+(land,),tuple(nb),1))
   else:dfs(tuple(nb),land,king,path+(land,))
  if not found and len(path)>1:caps.append((path,board,1))
 for king in(0,1):
  bb=own[king]
  while bb:i=(bb&-bb).bit_length()-1;bb&=bb-1;dfs(b,i,king,(i,))
 if caps:return caps
 steps=[]
 for king in(0,1):
  bb=own[king]
  while bb:
   i=(bb&-bb).bit_length()-1;bb&=bb-1
   for d in((0,1,2,3)if king else fwd):
    t=JP[i][d][0]
    if t<0 or occ>>t&1:continue
    nb=[bm,bk,wm,wk];x=king+(2 if side else 0);nb[x]&=~(1<<i);nb[x]|=1<<t;r=SQ[t][0]
    if not king and r==(7 if side==0 else 0):nb[x]&=~(1<<t);nb[x+1]|=1<<t
    steps.append(((i,t),tuple(nb),0))
 return steps
nodes=0;CAP=9000;TT={}
def search(b,side,depth,alpha,beta,nc,ply):
 global nodes;nodes+=1
 if nodes>CAP:raise EOFError
 if nc>=40:return 0
 moves=gen(b,side)
 if not moves:return ply-100000
 if depth<=0 and not moves[0][2]:
  s=ev(b);return s if side==0 else -s
 key=(b,side);ent=TT.get(key);ttm=None
 if ent:
  ttm=ent[3]
  if ent[0]>=depth:
   _,v,fl=ent[:3]
   if fl==0:return v
   if fl==1 and v>alpha:alpha=v
   elif fl==2 and v<beta:beta=v
   if alpha>=beta:return v
 a0=alpha;best=-10**9;bmv=None
 moves.sort(key=lambda m:-(m[2]*10+(len(m[0])>2)+(100 if m[0]==ttm else 0)))
 for path,nb,cap in moves:
  v=-search(nb,1-side,depth-1,-beta,-alpha,0 if cap else nc+1,ply+1)
  if v>best:best=v;bmv=path
  if v>alpha:alpha=v
  if alpha>=beta:break
 if depth>0 and len(TT)<200000:TT[key]=(depth,best,0 if a0<best<beta else(1 if best>=beta else 2),bmv)
 return best
def choose(pos,legal):
 global nodes,CAP,TT
 f=pos.split();side=0 if f[1]=="b" else 1;nc=int(f[2]);b=[0,0,0,0]
 for i,ch in enumerate(f[0]):
  j="bBwW".find(ch)
  if j>=0:b[j]|=1<<i
 b=tuple(b);moves=gen(b,side)
 names=["".join(NM[i] for i in m[0]) for m in moves]
 ok=[i for i,n in enumerate(names) if n in legal]
 if not ok:return legal[0]
 if len(ok)==1:return names[ok[0]]
 pc=(b[0]|b[1]|b[2]|b[3]).bit_count()
 CAP=20000 if pc<=6 else 12000 if pc<=10 else 8000 if pc<=16 else 6000
 TT={};nodes=0;best=names[ok[0]];order=ok[:]
 try:
  for depth in range(2,40):
   alpha=-10**9;cur=None
   for i in order:
    path,nb,cap=moves[i]
    v=-search(nb,1-side,depth-1,-10**9,-alpha,0 if cap else nc+1,1)
    if v>alpha:alpha=v;cur=i
   if cur is not None:best=names[cur];order.remove(cur);order.insert(0,cur)
   if nodes>CAP:break
 except EOFError:pass
 return best
while True:
 g=post("/game",{})
 if g["status"]=="done":break
 while g["status"]=="your_move":
  try:g=post("/move",{"game":g["game"],"move":choose(g["position"],g["legal_moves"])})
  except Exception:g=post("/move",{"game":g["game"],"move":g["legal_moves"][0]})