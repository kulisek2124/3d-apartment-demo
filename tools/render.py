import bpy,json,sys,math
from mathutils import Vector
room=int(sys.argv[1]);W,H,SPP=map(int,sys.argv[2:5]);out=sys.argv[5];eve=len(sys.argv)>6
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath='apt.glb')
sc=bpy.context.scene;c=json.load(open('cams.json'))
def B(p): return Vector((p[0],-p[2],p[1]))
def node(m):
    nt=m.node_tree;b=next(n for n in nt.nodes if n.type=='BSDF_PRINCIPLED');return nt,b
def bump(m,scale,strength,dist=.004,stretch=None,detail=6,bevel=.004):
    nt,b=node(m);L=nt.links.new;bv=nt.nodes.new('ShaderNodeBevel');bv.inputs['Radius'].default_value=bevel;bv.samples=2
    tc=nt.nodes.new('ShaderNodeTexCoord');mp=nt.nodes.new('ShaderNodeMapping');L(tc.outputs['Object'],mp.inputs[0])
    if stretch:mp.inputs['Scale'].default_value=stretch
    n=nt.nodes.new('ShaderNodeTexNoise');n.inputs['Scale'].default_value=scale;n.inputs['Detail'].default_value=detail;L(mp.outputs[0],n.inputs['Vector'])
    bp=nt.nodes.new('ShaderNodeBump');bp.inputs['Strength'].default_value=strength;bp.inputs['Distance'].default_value=dist;L(n.outputs[0],bp.inputs['Height']);L(bv.outputs[0],bp.inputs['Normal']);L(bp.outputs[0],b.inputs['Normal']);return nt,b,n
for m in bpy.data.materials:
    if not m.node_tree:continue
    try:nt,b=node(m)
    except StopIteration:continue
    k=m.name.split('.')[0];I=b.inputs
    I['Emission Strength'].default_value=0
    if k in('sofa','soft','linen','rug'):
        nt,b,n=bump(m,900 if k!='rug' else 260,.5 if k!='rug' else 1,.003 if k!='rug' else .012);I['Roughness'].default_value=1;I['Sheen Weight'].default_value=.35;I['Sheen Roughness'].default_value=.5
        w=nt.nodes.new('ShaderNodeTexNoise');w.inputs['Scale'].default_value=5;w.inputs['Distortion'].default_value=1.2;b2=nt.nodes.new('ShaderNodeBump');b2.inputs['Strength'].default_value=.35;b2.inputs['Distance'].default_value=.04
        bp=next(x for x in nt.nodes if x.type=='BUMP' and x!=b2);old=bp.inputs['Normal'].links[0].from_socket;nt.links.new(w.outputs[0],b2.inputs['Height']);nt.links.new(old,b2.inputs['Normal']);nt.links.new(b2.outputs[0],bp.inputs['Normal'])
    elif k in('floor','wood','deck'):
        nt,b,n=bump(m,40,.18,.002,(1,14,14));r=nt.nodes.new('ShaderNodeMapRange');r.inputs['To Min'].default_value=.28 if k=='floor' else .38;r.inputs['To Max'].default_value=.5 if k=='floor' else .6;nt.links.new(n.outputs[0],r.inputs[0]);nt.links.new(r.outputs[0],b.inputs['Roughness'])
    elif k=='glass':
        nt.nodes.clear();o=nt.nodes.new('ShaderNodeOutputMaterial');t=nt.nodes.new('ShaderNodeBsdfTransparent');g=nt.nodes.new('ShaderNodeBsdfGlossy');g.inputs['Roughness'].default_value=0;f=nt.nodes.new('ShaderNodeFresnel');f.inputs[0].default_value=1.35;x=nt.nodes.new('ShaderNodeMixShader');nt.links.new(f.outputs[0],x.inputs[0]);nt.links.new(t.outputs[0],x.inputs[1]);nt.links.new(g.outputs[0],x.inputs[2]);nt.links.new(x.outputs[0],o.inputs[0])
    elif k=='curtain':I['Alpha'].default_value=.93;I['Transmission Weight'].default_value=0;I['Subsurface Weight'].default_value=.3
    elif k in('wall','ceil'):bump(m,300,.06,.001);I['Roughness'].default_value=.9;I['Base Color'].default_value=(.82,.8,.77,1)
    elif k=='lamp':I['Emission Color'].default_value=(1,.72,.42,1);I['Emission Strength'].default_value=14 if eve else .6
    elif k.startswith('h_') and k not in('h_glass','h_dark'):
        c0=I['Base Color'].default_value;I['Base Color'].default_value=(c0[0]*.45,c0[1]*.45,c0[2]*.45,1)
    elif k in('leaf','leaf2'):I['Roughness'].default_value=.38;I['Subsurface Weight'].default_value=.15
    elif k in('top','bath','tile'):I['Roughness'].default_value=.22;bump(m,30,.03,.001)
    elif k=='mirror':I['Metallic'].default_value=1;I['Roughness'].default_value=0;I['Base Color'].default_value=(.9,.92,.92,1)
    elif k in('front','white','pot','black'):bump(m,200,.03,.0005);
w=bpy.data.worlds.new('w');sc.world=w;w.use_nodes=True;nt=w.node_tree;bg=next(n for n in nt.nodes if n.type=='BACKGROUND')
sky=nt.nodes.new('ShaderNodeTexSky');print([i.identifier for i in sky.bl_rna.properties['sky_type'].enum_items]);sky.sky_type='MULTIPLE_SCATTERING';sky.sun_elevation=math.radians(3 if eve else 33);sky.sun_rotation=math.radians(212);sky.sun_size=math.radians(1.2);sky.sun_intensity=.13 if not eve else .1;nt.links.new(sky.outputs[0],bg.inputs[0]);bg.inputs[1].default_value=.32 if not eve else .25
def area(p,sx,sy,rot,e,portal=False,col=(1,1,1)):
    l=bpy.data.lights.new('a','AREA');l.shape='RECTANGLE';l.size=sx;l.size_y=sy;l.energy=e;l.color=col;o=bpy.data.objects.new('a',l);o.location=B(p);o.rotation_euler=rot;sc.collection.objects.link(o);l.cycles.is_portal=portal
for x1,x2 in((.6,5.6),(7,9.1),(10.5,12.4)):area(((x1+x2)/2-6.5,1.21,3.36),x2-x1,2.4,(-math.pi/2,0,0),1,True)
for (x,z,sx,sz,e) in((3.1,4,5,7,26),(8.4,6,2.4,3.2,9),(11.4,6,2.2,3.2,9),(9.6,3.35,5,.8,9),(7.6,1.4,2,2,6)):area((x-6.5,.9,z-4.8),sx,sz,(math.pi,0,0),e);o=sc.collection.objects[-1];o.visible_camera=False;o.visible_glossy=False;o.visible_transmission=False
cam=bpy.data.cameras.new('c');co=bpy.data.objects.new('c',cam);sc.collection.objects.link(co);sc.camera=co
p,t=[B(q) for q in c[room]]
t.z=p.z=1.35;co.location=p;co.rotation_euler=(t-p).to_track_quat('-Z','Y').to_euler();cam.lens=19;cam.shift_y=-.06;cam.clip_start=.02
import os
if os.environ.get('PANO'):
    P=[(4.45,4.75),None,(7.4,6.0),(11.35,6.7)][room];co.location=B((P[0]-6.5,1.5,P[1]-4.8));co.rotation_euler=(math.pi/2,0,0);cam.type='PANO';cam.panorama_type='EQUIRECTANGULAR';cam.shift_y=0
sc.render.engine='CYCLES';cy=sc.cycles;cy.samples=SPP;cy.use_denoising=True;cy.denoiser='OPENIMAGEDENOISE';cy.max_bounces=8;cy.diffuse_bounces=5;cy.transparent_max_bounces=16;cy.sample_clamp_indirect=6;cy.caustics_reflective=cy.caustics_refractive=False;cy.use_adaptive_sampling=True
sc.render.resolution_x=W;sc.render.resolution_y=H;sc.render.image_settings.file_format='JPEG';sc.render.image_settings.quality=92
sc.view_settings.view_transform='AgX';sc.view_settings.look='AgX - Medium High Contrast';sc.view_settings.exposure=float(__import__('os').environ.get('EXP','1'))
sc.render.filepath=out;bpy.ops.render.render(write_still=True)
