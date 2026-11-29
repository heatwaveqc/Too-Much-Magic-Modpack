"""Re-express Dracolich mesh cubes so GeckoLib renders what the offline preview showed.

The original mesh was authored and previewed with Rz(z)Ry(y)Rx(x) for both cube
and native bone rotations. GeckoLib 4.9.3 bakes Bedrock geometry as
Rz(-z)Ry(y)Rx(-x) in model space (X mirrored, X/Y angles negated), so every
angled bar landed mirrored in-game. This rewrites each cube's origin, pivot
and rotation so the GeckoLib render equals the old preview (verified per vertex).
Reads the installed native rig only to compute transforms; writes original cubes only.

usage: python scripts/fix_dracolich_mesh_geckolib.py <dragon_model.geo.json> <in.mesh.json> <out.mesh.json>
Run once on an old-convention mesh; do not run it twice.
"""
import json, sys, numpy as np
NATIVE, MESH, OUT = sys.argv[1:4]
def Rx(a): c,s=np.cos(a),np.sin(a); return np.array([[1,0,0],[0,c,-s],[0,s,c]])
def Ry(a): c,s=np.cos(a),np.sin(a); return np.array([[c,0,s],[0,1,0],[-s,0,c]])
def Rz(a): c,s=np.cos(a),np.sin(a); return np.array([[c,-s,0],[s,c,0],[0,0,1]])
def P(r): x,y,z=np.radians(r); return Rz(z)@Ry(y)@Rx(x)          # preview/author convention
def G(r): x,y,z=np.radians(r); return Rz(-z)@Ry(y)@Rx(-x)        # GeckoLib 4.9.3 bake, in Bedrock model space
def around(p,R):
    m=np.eye(4); m[:3,:3]=R; m[:3,3]=np.array(p)-R@np.array(p); return m
bones={b['name']:b for b in json.load(open(NATIVE))['minecraft:geometry'][0]['bones']}
def world(name,conv,cache):
    if name not in cache:
        b=bones[name]; m=around(b.get('pivot',[0,0,0]),conv(b.get('rotation',[0,0,0])))
        cache[name]=world(b['parent'],conv,cache)@m if 'parent' in b else m
    return cache[name]
cP,cG={},{}
mesh=json.load(open(MESH)); worst=0; changed=0
corners=np.array([[i,j,k] for i in (0,1) for j in (0,1) for k in (0,1)],float)
for name,cubes in mesh['attachments'].items():
    WP,WG=world(name,P,cP),world(name,G,cG)
    for c in cubes:
        o,s=np.array(c['origin'],float),np.array(c['size'],float)
        piv=np.array(c.get('pivot',c['origin']),float)
        T=np.linalg.inv(WG)@WP@around(piv,P(c.get('rotation',[0,0,0])))
        R=T[:3,:3]; newp=(T@np.r_[piv,1])[:3]
        b=-np.arcsin(np.clip(R[2,0],-1,1)); a=np.arctan2(R[2,1],R[2,2]); g=np.arctan2(R[1,0],R[0,0])
        e=np.degrees([-a,b,-g]); e[np.abs(e)<1e-6]=0
        newo=o+(newp-piv)
        old=dict(c)
        c['origin']=[round(float(v),5) for v in newo]
        if np.allclose(e,0,atol=1e-6) and np.allclose(newo,o,atol=1e-6):
            c.pop('rotation',None); c.pop('pivot',None) if 'rotation' not in old else None
        else:
            c['rotation']=[round(float(v),5) for v in e]; c['pivot']=[round(float(v),5) for v in newp]
        if c!=old: changed+=1
        # verify: GeckoLib render of new cube == preview render of old cube
        vo=corners*s+o; vn=corners*s+np.array(c['origin'])
        A=WP@around(piv,P(old.get('rotation',[0,0,0])))
        B=WG@around(c.get('pivot',[0,0,0]),G(c.get('rotation',[0,0,0])))
        d=np.abs((A@np.c_[vo,np.ones(8)].T)-(B@np.c_[vn,np.ones(8)].T)).max(); worst=max(worst,d)
mesh['coordinates']='bedrock_model_space_geckolib_rotation'
open(OUT,'w').write(json.dumps(mesh,separators=(',',':'))+'\n')
print(f'changed {changed} cubes; max vertex deviation vs preview {worst:.2e}')
