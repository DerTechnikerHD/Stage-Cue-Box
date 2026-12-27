import re,sys; sys.path.insert(0,'/tmp/w')
src=open('/tmp/w/render.py').read()
src=src.replace("def draw(parts,d,u,W=1400,pad=20):","def draw(parts,d,u,W=2600,pad=30,tex=None):")
src=src.replace("    zz=Z.copy(); g=","""    if tex:
        im,(o,ex,ey)=tex; T=np.asarray(im.convert('RGB'),float); o,ex,ey=[np.array(q,float) for q in (o,ex,ey)]
        P=np.array([[ex@r*s,ey@r*s],[-(ey*0+ex)@u*s,-(ey@u)*s]]); inv=np.linalg.inv(P)
        ox,oy=(o@r-X.min())*s+pad,(Y.max()-o@u)*s+pad
        gx,gy=np.meshgrid(np.arange(W),np.arange(H)); a=inv[0,0]*(gx-ox)+inv[0,1]*(gy-oy); b=inv[1,0]*(gx-ox)+inv[1,1]*(gy-oy)
        z=o@d+a*(ex@d)+b*(ey@d); k=(a>=0)&(a<1)&(b>=0)&(b<1)&(z<Z)
        I[k]=T[(b[k]*T.shape[0]).astype(int),(a[k]*T.shape[1]).astype(int)]; Z[k]=z[k]
    zz=Z.copy(); g=""").replace("return Image.fromarray(I.clip(0,255).astype('uint8')).resize((W//2,H//2),3)","return Image.fromarray(I.clip(0,255).astype('uint8')).resize((W//2,H//2),1),(lambda p:(((np.array(p)@r-X.min())*s+pad)/2,((Y.max()-np.array(p)@u)*s+pad)/2))")
src=src.replace("    I[g]*=.35","    g[1:]|=g[:-1].copy(); I[g]*=.3")
src=src.replace('c*(.45+.55*max(0,m@L))','c*(.62+.42*max(0,m@L))')
exec(src.split('if __name__')[0])
import cadquery as cq, json
from cad import *
rs=cq.Workplane("XY").box(44,14,1.6,centered=(True,True,False)).translate((51,-9,T-PL-4.6)).union(cq.Workplane("XY").box(8,10,9,centered=(True,True,False)).translate((68,-9,T-PL-13.6)))
rs=rs.union(cq.Workplane("XY").box(6,5,2,centered=(True,True,False)).translate((50,-9,T-PL-6.6)))
col=dict(schale='#4f6d8f',crow='#c8413b',rs='#2f9e5b',xlr='#b9bec4',wand='#e8a033',st='#7a56b3')
gl=cq.Workplane('XY').box(120.7,76.3,2.2,centered=(True,True,False)).translate((0,-2.69,F+.05))
col['glas']='#22262b'
G=dict(schale=tri(schale()),crow=tri(crowpanel()),glas=tri(gl),rs=tri(rs),xlr=tri(xlr()),wand=tri(rueckwand()),st=tri(staender()))
scr=Image.open('/tmp/w/s_oben.png')
def tx(dz,e=.12): return (scr,((BILD_B/2,BILD_H/2,F+dz-e+.1),(-BILD_B,0,0),(0,-BILD_H,0)))
A,_=draw([(G[k],col[k]) for k in G],(-.5 if 0 else .5,-.38,1),(0,1,0),tex=tx(0)); A.save('/tmp/w/t1.png')
Bk,_=draw([(G[k],col[k]) for k in G],(.55,-.42,-1),(0,1,0)); Bk.save('/tmp/w/t2.png')
off=dict(schale=(0,0,0),crow=(0,0,130),glas=(0,0,130),rs=(0,0,215),xlr=(-60,0,0),wand=(0,0,265),st=(0,0,335))
E_,pr=draw([(G[k]+np.array(off[k]),col[k]) for k in G],(1,-.42,.62),(0,1,0),tex=tx(130)); E_.save('/tmp/w/t3.png')
M=[('schale',(0,YO+W,10)),('crow',(40,37.7,F+4)),('rs',(51,-2,T-PL-5)),('xlr',(-XI-W,15.5,XLR_Z)),('wand',(20,YO,T-2)),('st',(0,18,T+2))]
json.dump([[k,*pr(np.array(p)+np.array(off[k]))] for k,p in M],open('/tmp/w/marks.json','w'))
print(A.size,Bk.size,E_.size)

O,_=draw([(G[k],col[k]) for k in ('schale','crow','xlr')],(.35,-.4,-1),(0,1,0)); O.save('/tmp/w/t4.png')
