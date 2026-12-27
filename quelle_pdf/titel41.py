import re,sys,json; sys.path.insert(0,'/tmp/w')
src=open('/tmp/w/titel.py').read().split("exec(src.split")[0]; exec(src)
src=src_=src if False else src
exec(globals()['src'].split('if __name__')[0].replace("import cad\n","") )
import numpy as np
import cad41 as C
col=dict(front='#3a4654',glas='#15181c',crow='#c8413b',deckel='#e8a033',staender='#3f7fc4',xlr='#c3c8ce',usbc='#8f979f',rs='#2f9e5b',boden='#7a56b3')
P=C.teile(); G={k:tri(P[k]) for k in col}
scr=Image.open('/tmp/w/s_oben.png')
n=np.array([0,-C.s_,C.c_]); up=np.array([0,C.c_,C.s_]); org=np.array([0,C.Y0,C.Z0])   # n = Richtung aus der Front heraus
def tx(d=0): 
    o=org+n*(-C.F+.02+d)
    return (scr,(o+up*C.BILD_H/2-np.array([1,0,0])*C.BILD_B/2,(C.BILD_B,0,0),tuple(-up*C.BILD_H)))
Z=(0,0,1); alle=[(G[k],col[k]) for k in col]
def save(r,n_): r[0].save(f'/tmp/w/x{n_}.png'); print(n_,r[0].size); return r[1]
save(draw(alle,(-.55,1,-.38),Z,tex=tx()),'u1'); save(draw(alle,(-.6,-1,-.42),Z),'u2'); save(draw(alle,(-1,0,0),Z),'u3')
save(draw([(G[k],col[k]) for k in ('front','glas','crow')],(-.5,-1,-.3),Z),'u4')
hi=-n
off={'front':n*150,'glas':n*70,'crow':n*70,'deckel':n*0,'staender':np.array([0,70,-12]),'xlr':np.array([0,125,-12]),'usbc':np.array([0,125,-12]),'rs':np.array([0,70,-62]),'boden':np.array([0,70,-85])}
off={k:np.array(v,float) for k,v in off.items()}
pr=save(draw([(G[k]+off[k],col[k]) for k in col],(-1,.62,-.42),Z,tex=tx(70)),'u5')
K=lambda x,y,z:np.array([-x,*C.welt(y,z)])
M=[('front',K(20,C.YO+2,4)),('crow',K(20,37.7,6)),('deckel',K(20,C.YO+2,11)),('staender',np.array([-20,60,44.5])),('rs',np.array([0,30,9])),('boden',np.array([40,60,3])),('xlr',np.array([-21,87,35])),('usbc',np.array([21,87,35]))]
json.dump([[k,*pr(p+off[k])] for k,p in M],open('/tmp/w/marks41.json','w'))
