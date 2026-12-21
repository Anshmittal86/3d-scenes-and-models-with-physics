"""Split a finished scene into light-baked layers + export its real geometry, so hawa.py can move it.
   python parat.py talaab W H SPP [layer ...]      (no layer names = export geometry and render all)"""
import sys; name=sys.argv[1]; args=sys.argv[:]; only=args[5:]; sys.argv=[name]+args[2:5]
src=open(name+'.py').read(); i=src.rindex("render('"); exec(compile(src[:i],name,'exec'),globals())
import os, subprocess, OpenEXR
OUT=os.path.abspath(f'parat_{name}'); os.makedirs(OUT,exist_ok=True); D_=bpy.data.objects; EXPO=1.15
cam=s.camera; cp=np.array(cam.location); bpy.context.view_layer.update(); fw=-np.array(cam.matrix_world.to_3x3())[:,2]
# leaves in 5 sheets by distance, roots in 2: so that what hides behind is lit and painted too
P,D,S=spr; dep=(P-cp)@fw; NL=5; cut=np.quantile(dep,np.linspace(0,1,NL+1)); cut[-1]+=1; r2=np.random.default_rng(5); roll=r2.uniform(-.6,.6,len(P)); D_.remove(D_['patte']); spi=[]
for i in range(NL): k=np.where((dep>=cut[i])&(dep<cut[i+1]))[0]; spi.append(k); scatter(f'patte{i}',[D_[f's{j}'] for j in range(4)],P[k],D[k],S[k],roll=roll[k])
D_.remove(D_['jata']); sd=(st[0][:,0]-cp)@fw; o=np.argsort(sd); sti=[o[:len(o)//2],o[len(o)//2:]]
for i in (0,1): wood(f'jata{i}',[tubes(st[0][sti[i]],st[1][sti[i]],5,.05,np.random.default_rng(9+i))],J)
LAY={'plate':['zameen'],'door':['grove','grovewood','palmwood','palm'],'ghaas':['ghaas','sarkanda'],'lakdi':['tana','tehni'],'jata0':['jata0'],'jata1':['jata1'],**{f'patte{i}':[f'patte{i}'] for i in range(NL)},'kamal':['kamalpatte','kamal','dona']}
base=lambda n: n.split('.')[0]
bpy.context.view_layer.update()
if not only:
    ex={}; dg=bpy.context.evaluated_depsgraph_get(); I={}; ch={}
    def m(o): me=o.data; V=np.empty(len(me.vertices)*3,np.float32); me.vertices.foreach_get('co',V); me.calc_loop_triangles(); F=np.empty(len(me.loop_triangles)*3,np.int32); me.loop_triangles.foreach_get('vertices',F); return V.reshape(-1,3),F.reshape(-1,3)
    for x in dg.object_instances:
        if x.is_instance and x.parent: pn=x.parent.original.name; on=x.instance_object.original.name; L=I.setdefault((pn,on),[]); w=x.matrix_world; L.append([v for r in w[:3] for v in r]); ch[on]=1
    for (pn,on),L in I.items(): ex[f'inst|{pn}|{on}']=np.array(L,np.float32)
    for on in ch: V,F=m(D_[on]); ex[f'mesh|{on}|V']=V; ex[f'mesh|{on}|F']=F
    for o in s.objects:
        if o.type=='MESH' and len(o.data.polygons) and base(o.name) not in ('haze','paani'): V,F=m(o); ex[f'mesh|{o.name}|V']=V; ex[f'mesh|{o.name}|F']=F
    for i in range(4): ex[f'T{i}P']=T[i][0]; ex[f'T{i}R']=T[i][1]
    for i,(b,t) in enumerate(crown.links): ex[f'L{i}b']=b; ex[f'L{i}t']=t
    ex['sprP']=P; ex['stP']=st[0]; ex['stR']=st[1]; ex['stL']=np.array(curtains.links)
    for i in range(NL): ex[f'spi{i}']=spi[i]
    for i in (0,1): ex[f'sti{i}']=sti[i]
    ex['cam']=np.array(cam.matrix_world); c=cam.data; ex['lens']=np.array([c.lens,c.sensor_width]); ex['moon']=np.array(md); ex['shellN']=np.array([220*120]); ex['trunkc']=np.array([*c0,zc])
    xs=np.linspace(-30,30,601); ys=np.linspace(-14,16,301); X,Y=np.meshgrid(xs,ys); ex['gr']=gr(X,Y).astype(np.float32); ex['grb']=np.array([-30,30,-14,16])
    np.savez(OUT+'/geo.npz',**ex); print({k:len(v) for k,v in I.items()})
for o in s.objects:
    if o.type=='MESH' and base(o.name)!='haze': o.visible_camera=False
vl=s.view_layers[0]; vl.use_pass_z=True; import kit
_r=bpy.ops.render.render
render_only=None
def setup(path):
    r=s.render; c=s.cycles; r.engine='CYCLES'; c.samples=SPP; c.use_adaptive_sampling=True; c.adaptive_threshold=.03; c.use_denoising=True; c.max_bounces=6; c.diffuse_bounces=3; c.glossy_bounces=3; c.transmission_bounces=4; c.transparent_max_bounces=8; c.volume_bounces=0; c.sample_clamp_indirect=4; c.caustics_reflective=False; c.caustics_refractive=False; c.use_light_tree=False
    r.resolution_x=W; r.resolution_y=H; r.resolution_percentage=100; s.view_settings.view_transform='AgX'; s.view_settings.exposure=EXPO; s.view_settings.look='AgX - Medium High Contrast'
setup('')
if not only or 'lut' in only:
    n=40; g=.18*2**(-12+19*np.linspace(0,1,n)); g[0]=0; R_,G_,B_=np.meshgrid(g,g,g,indexing='ij'); px=np.stack([R_,G_,B_,0*R_+1],-1).astype(np.float32).reshape(n,n*n,4); im=bpy.data.images.new('lut',n*n,n,float_buffer=True); im.colorspace_settings.name='Linear Rec.709'; im.pixels.foreach_set(px.ravel()); s.render.image_settings.file_format='PNG'; s.render.image_settings.color_mode='RGB'; s.render.image_settings.color_depth='16'; im.save_render(OUT+'/lut.png',scene=s)
iS=s.render.image_settings
try: iS.media_type='MULTI_LAYER_IMAGE'
except Exception as e: print(e)
iS.file_format='OPEN_EXR_MULTILAYER'; iS.color_depth='16'; iS.exr_codec='ZIP'
for ln,obs in LAY.items():
    if only and ln not in only: continue
    for o in s.objects:
        if o.type=='MESH' and base(o.name)!='haze': o.visible_camera=base(o.name) in obs
    s.render.film_transparent=ln!='plate'; s.render.filepath=f'{OUT}/{ln}.exr'; t0=time.time(); bpy.ops.render.render(write_still=True); print(ln,'sec',round(time.time()-t0,1),flush=True)
