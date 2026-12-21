"""Stage side (Blender Cycles): light a set once, in two parts (sky only, sun only), so moving paper can throw its own shadow on it.
Use: from drishya import *; build the set; stage('folder', sun_el, sun_az, ..., normal=(0,-1,0), centre=(x,y,z), W, H, SPP, exposure)"""
from kit import *
import sys, os
HERE=os.path.dirname(os.path.abspath(__file__))
def picture(m,path,uv=None,ext='CLIP'):
    x=m.n('TexImage'); x.image=bpy.data.images.load(os.path.abspath(path)); x.extension=ext
    if uv is not None: m.t.links.new(uv,x.inputs[0])
    return x.outputs[0],x.outputs[1]
def quad(name,P0,e1,e2,mat): P0,e1,e2=map(np.array,(P0,e1,e2)); return mesh(name,[P0,P0+e1,P0+e1+e2,P0+e2],[(0,1,2,3)],mat,[(0,0),(1,0),(1,1),(0,1)],smooth=False)
def cyl(name,x,y,r,z0,z1,mat,k=40): z=np.linspace(z0,z1,30); return lathe(name,[(r,a) for a in z],mat,(x,y,0),k)
def rod(name,a,b,r,mat,k=8): P=np.linspace(a,b,4)[None]; return wood(name,[tubes(P,np.full((1,4),r),k)],mat)
def block(name,C,S,mat,bev=.006,az=0.,seed=1): v,f,q=boxes(np.array([C],float),np.array([S],float),np.array([az]),np.random.default_rng(seed)); o=mesh(name,v,f,mat,attrs={'lr':q},smooth=False); return bevel(o,bev,2) if bev else o
def foliage(rng,C,R,n,mat,L=.11):
    """A real mesh of leaves (not instances), so its shadow also falls on the paper."""
    V,F=[],[]; v0,f0,_=leafgeo(L,L*.6,.3,.5,4); o=0
    for i in range(n): p=C+nrm(rng.normal(size=3))*R*rng.random()**.4; v=rotv(v0,rng.random()*6.3,rng.uniform(-1.,.6),rng.uniform(-.6,.6))*rng.uniform(.7,1.3)+p; V.append(v); F.append(f0+o); o+=len(v)
    return mesh('chhaya',np.concatenate(V),np.concatenate(F),mat)
def stage(out,sun_el,sun_az,W,H,SPP,normal=(0,-1,0),centre=(0,0,1.3),sun=5.,sun_col=(1,.84,.64),sun_size=.6,sky=.25,exposure=0.,cloud=.3,nocast=(),plates=('sky','sun','probe','lut','geo'),**wk):
    s=bpy.context.scene; OUT=os.path.abspath(out); os.makedirs(OUT,exist_ok=True); el,az=math.radians(sun_el),math.radians(sun_az); world(el,az,sky,sun=sun,sun_col=sun_col,sun_size=sun_size,cloud=cloud,**wk); lamp=bpy.data.objects['sun']; bg=[n for n in s.world.node_tree.nodes if n.type=='BACKGROUND'][0]
    r=s.render; c=s.cycles; r.engine='CYCLES'; c.use_adaptive_sampling=True; c.adaptive_threshold=.02; c.use_denoising=True; c.max_bounces=6; c.sample_clamp_indirect=4; c.caustics_reflective=False; c.caustics_refractive=False; r.resolution_percentage=100; s.view_settings.view_transform='AgX'; s.view_settings.exposure=exposure; s.view_settings.look='AgX - Medium High Contrast'; i=r.image_settings; bpy.context.view_layer.update(); cam=s.camera
    if 'lut' in plates: n=40; g=.18*2**(-12+19*np.linspace(0,1,n)); g[0]=0; A,B,Cc=np.meshgrid(g,g,g,indexing='ij'); px=np.stack([A,B,Cc,0*A+1],-1).astype(np.float32); im=bpy.data.images.new('lut',n*n,n,float_buffer=True); im.colorspace_settings.name='Linear Rec.709'; im.pixels.foreach_set(px.ravel()); i.file_format='PNG'; i.color_mode='RGB'; i.color_depth='16'; im.save_render(OUT+'/lut.png',scene=s)
    if 'geo' in plates:
        dg=bpy.context.evaluated_depsgraph_get(); Q={0:[[],[],0],1:[[],[],0]}
        for o in s.objects:
            if o.type!='MESH' or o.name.split('.')[0] in nocast: continue
            me=o.evaluated_get(dg).data
            if not len(me.polygons): continue
            V=np.empty(len(me.vertices)*3,np.float32); me.vertices.foreach_get('co',V); V=V.reshape(-1,3); me.calc_loop_triangles(); F=np.empty(len(me.loop_triangles)*3,np.int32); me.loop_triangles.foreach_get('vertices',F); F=F.reshape(-1,3)
            for k in ((0,1) if o.name.split('.')[0] not in ('zameen','deewar') else (0,)): q=Q[k]; q[0].append(V); q[1].append(F+q[2]); q[2]+=len(V)
        e=lambda q,k,w: np.concatenate(q[k]) if q[k] else np.zeros((1 if k==0 else 0,3),np.float32 if k==0 else np.int32); d=[math.cos(el)*math.cos(az),math.cos(el)*math.sin(az),math.sin(el)]; np.savez(OUT+'/geo.npz',V=e(Q[0],0,3),F=e(Q[0],1,3),Vc=e(Q[1],0,3),Fc=e(Q[1],1,3),cam=np.array(cam.matrix_world),lens=np.array([cam.data.lens,cam.data.sensor_width]),meta=np.array([*d,*[sun*v/math.pi for v in sun_col],*normal,*centre],float))
    i.file_format='OPEN_EXR'; i.color_mode='RGB'; i.color_depth='16'; e0=lamp.data.energy; b0=bg.inputs[1].default_value
    for p,E,B,w,h,n in (('sky',0,b0,W,H,SPP),('sun',e0,0,W,H,SPP),('probe',0,b0,96,96,256)):
        if p not in plates: continue
        lamp.data.energy=E; bg.inputs[1].default_value=B; r.resolution_x,r.resolution_y=w,h; c.samples=n; s.camera=cam
        if p=='probe':                                                  # a white ball where the paper will be: how bright is the sky from every side
            m=M('gola'); wm=m.out(m.n('BsdfDiffuse',{'Color':(1.,1.,1.)}).outputs[0]); q=np.array(centre)+np.array(normal)*.35; R=.1; th=np.linspace(0,np.pi,40); b=lathe('gola',[(R*math.sin(t),-R*math.cos(t)) for t in th],wm,tuple(q),60); cd=bpy.data.cameras.new('pc'); cd.type='ORTHO'; cd.ortho_scale=2*R; co=bpy.data.objects.new('pc',cd); s.collection.objects.link(co); co.matrix_world=cam.matrix_world.copy(); d=np.array(cam.matrix_world.to_3x3())[:,2]; co.location=q+d*.4; cd.clip_start=.2; s.camera=co
        r.filepath=f'{OUT}/{p}.exr'; t0=time.time(); bpy.ops.render.render(write_still=True); print(p,'sec',round(time.time()-t0,1),flush=True)
