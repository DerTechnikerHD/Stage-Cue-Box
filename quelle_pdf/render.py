import numpy as np,sys
sys.path.insert(0,'/tmp/w'); import cad
from PIL import Image
def tri(o):
    v,f=o.val().tessellate(.1,.3); v=np.array([p.toTuple() for p in v]); return v[np.array(f)]
def hexc(c): return np.array([int(c[i:i+2],16) for i in (1,3,5)],float)
def draw(parts,d,u,W=1400,pad=20):
    d,u=np.array(d,float),np.array(u,float); d/=np.linalg.norm(d); r=np.cross(d,u); r/=np.linalg.norm(r); u=np.cross(r,d)
    al=np.concatenate([t.reshape(-1,3) for t,_ in parts]); X,Y=al@r,al@u
    s=(W-2*pad)/(X.max()-X.min()); H=int((Y.max()-Y.min())*s+2*pad)
    Z=np.full((H,W),1e9); I=np.full((H,W,3),255.)
    L=-(d*.75-u*.55+r*.25); L/=np.linalg.norm(L)
    for t,c in parts:
        c=hexc(c); n=np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0]); n/=np.linalg.norm(n,axis=1)[:,None]+1e-12
        for q,m in zip(t,n):
            if m@d>=0: continue
            px=(q@r-X.min())*s+pad; py=(Y.max()-q@u)*s+pad; z=q@d
            x0,x1,y0,y1=int(px.min()),int(px.max())+2,int(py.min()),int(py.max())+2
            x1=min(x1,W);y1=min(y1,H)
            den=(py[1]-py[2])*(px[0]-px[2])+(px[2]-px[1])*(py[0]-py[2])
            if abs(den)<1e-9: continue
            gx,gy=np.meshgrid(np.arange(x0,x1),np.arange(y0,y1))
            a=((py[1]-py[2])*(gx-px[2])+(px[2]-px[1])*(gy-py[2]))/den; b=((py[2]-py[0])*(gx-px[2])+(px[0]-px[2])*(gy-py[2]))/den; e=1-a-b
            zz=a*z[0]+b*z[1]+e*z[2]; k=(a>=-1e-6)&(b>=-1e-6)&(e>=-1e-6)&(zz<Z[y0:y1,x0:x1])
            Z[y0:y1,x0:x1][k]=zz[k]; I[y0:y1,x0:x1][k]=c*(.45+.55*max(0,m@L))
    zz=Z.copy(); g=np.zeros_like(Z,bool)
    for ax in(0,1): 
        q=np.abs(np.diff(zz,axis=ax))>1.2; g[:q.shape[0],:q.shape[1]]|=q
    I[g]*=.35
    return Image.fromarray(I.clip(0,255).astype('uint8')).resize((W//2,H//2),3)
if __name__=="__main__":
    S,P,K,C,X=[tri(o) for o in (cad.schale(),cad.rueckwand(),cad.staender(),cad.crowpanel(),cad.xlr())]
    sc=(S,'#6b7784');p=(P,'#e0973a');k=(K,'#4a86c5')
    draw([sc,p,k,(C,'#262b30'),(X,'#c8c8c8')],(.55,-.4,1),(0,1,0)).save('/tmp/w/i1.png')
    draw([sc,p,k,(X,'#c8c8c8')],(.6,-.45,-1),(0,1,0)).save('/tmp/w/i2.png')
    draw([sc,(C,'#c04040'),(X,'#c8c8c8')],(.35,-.4,-1),(0,1,0)).save('/tmp/w/i3.png')
    draw([(P,'#e0973a')],(.4,-.5,1),(0,1,0)).save('/tmp/w/i4.png')
    ims=[Image.open(f'/tmp/w/i{i}.png') for i in (1,2,3,4)]
    o=Image.new('RGB',(1420,1150),'white')
    for i,m in enumerate(ims): o.paste(m,((i%2)*710,(i//2)*570))
    o.save('/tmp/w/r.png')
