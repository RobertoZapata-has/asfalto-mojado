import bpy,sys,math,random
from mathutils import Vector
D='/tmp/bl/';que,W,SP=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]);HO=int(sys.argv[4]) if len(sys.argv)>4 else 0;random.seed(3)
bpy.ops.wm.read_factory_settings(use_empty=True);S=bpy.context.scene;S.render.engine='CYCLES';S.cycles.samples=SP;S.cycles.use_denoising=True;S.cycles.max_bounces=5;S.render.resolution_x=S.render.resolution_y=W;S.view_settings.view_transform='AgX';S.view_settings.look='AgX - Medium High Contrast';S.render.image_settings.file_format='PNG'
def im(f,nc=False):
    i=bpy.data.images.load(D+f);
    if nc:i.colorspace_settings.name='Non-Color'
    return i
def mat(n,col=(.5,.5,.5),ro=.5,me=0,tex=None,rt=None,bump=None,bd=.2,alpha=False,esc=None):
    m=bpy.data.materials.new(n);m.use_nodes=True;t=m.node_tree;b=t.nodes.get('Principled BSDF');b.inputs['Base Color'].default_value=(*col,1);b.inputs['Roughness'].default_value=ro;b.inputs['Metallic'].default_value=me
    def T(f,nc):
        q=t.nodes.new('ShaderNodeTexImage');q.image=im(f,nc);return q
    if tex:q=T(tex,False);t.links.new(q.outputs[0],b.inputs['Base Color']);alpha and t.links.new(q.outputs[1],b.inputs['Alpha'])
    if rt:t.links.new(T(rt,True).outputs[0],b.inputs['Roughness'])
    if bump:u=t.nodes.new('ShaderNodeBump');u.inputs['Strength'].default_value=bd;u.inputs['Distance'].default_value=.05;t.links.new(T(bump,True).outputs[0],u.inputs['Height']);t.links.new(u.outputs[0],b.inputs['Normal'])
    return m
def hoja(n,w,h,nx,ny,f,m,loc,rot):
    v=[];c=[];uv=[]
    for j in range(ny+1):
        for i in range(nx+1):x=(i/nx-.5)*w;y=(j/ny-.5)*h;v.append((x,y,f(x,y)));uv.append((i/nx,j/ny))
    for j in range(ny):
        for i in range(nx):a=j*(nx+1)+i;c.append((a,a+1,a+nx+2,a+nx+1))
    e=bpy.data.meshes.new(n);e.from_pydata(v,[],c);l=e.uv_layers.new()
    for p in e.polygons:
        p.use_smooth=True
        for k in p.loop_indices:l.data[k].uv=uv[e.loops[k].vertex_index]
    e.materials.append(m);o=bpy.data.objects.new(n,e);S.collection.objects.link(o);o.location=loc;o.rotation_euler=(0,0,math.radians(rot));return o
hoja('banco',13,13,1,1,lambda x,y:0,mat('mad',tex='mad.png',ro=.52,bump='mad_h.png',bd=.5),(0,0,0),0)
hie=mat('hierro',(.42,.40,.37),.34,1);osc=mat('osc',(.03,.028,.027),.38,0);cue=mat('cuero',(.23,.085,.03),.6)
def suav(o,b=.012):
    q=o.modifiers.new('b','BEVEL');q.width=b;q.segments=3
    for p in o.data.polygons:p.use_smooth=True
    return o
def tuerca(x,y,r=.16,m=hie):
    bpy.ops.mesh.primitive_cylinder_add(vertices=6,radius=r,depth=r*.8,location=(x,y,r*.4),rotation=(0,0,random.random()*3));o=bpy.context.object;bpy.ops.mesh.primitive_cylinder_add(vertices=32,radius=r*.52,depth=1,location=(x,y,0));k=bpy.context.object;d=o.modifiers.new('d','BOOLEAN');d.object=k;d.operation='DIFFERENCE';k.hide_render=True;k.hide_viewport=True;o.data.materials.append(m);suav(o,.018)
def tornillo(x,y,a,l=.7,r=.07):
    bpy.ops.object.empty_add(location=(x,y,r*1.6),rotation=(0,0,a));e=bpy.context.object
    for k,(rr,d,p,vs) in enumerate([(r,l,0,24),(r*1.9,r*1.3,-l/2,6)]):
        bpy.ops.mesh.primitive_cylinder_add(vertices=vs,radius=rr,depth=d,location=(p,0,0),rotation=(0,math.pi/2,0));o=bpy.context.object;o.parent=e;o.data.materials.append(hie);suav(o,.012)
    for k in range(int(l/.045)-3):
        bpy.ops.mesh.primitive_torus_add(major_radius=r,minor_radius=.011,major_segments=24,minor_segments=6,location=(-l/2+.13+k*.045,0,0),rotation=(0,math.pi/2,0));o=bpy.context.object;o.parent=e;o.data.materials.append(hie)
if que=='carta':
    mm=mat('mapa',tex='mapa.png',ro=.8)
    if HO==0:hoja('mapa',4.6,5.6,60,60,lambda x,y:.03+.05*abs(math.sin((x/4.6+.5)*3*math.pi))+.03*abs(math.cos(y*.56)),mm,(-2.3,1.9,.02),13)
    PL=4.7*1560/2100
    def dob(x,y):
        z=.10+.13*abs(x-.1)/2.35+.09*abs(y+.05)/1.7;z-=.05*math.exp(-(x-.1)**2/.02)+.04*math.exp(-(y+.05)**2/.02);c=max(0,(x/2.35+y/1.75)-1.35);return z+c*c*1.9+.012*math.sin(x*3.1+y*2.3)
    hoja('hoja',4.7,PL,150,110,dob,mat('hoja',tex=f'hoja_{HO}.png',ro=.82,alpha=True),(.12,-.05,.04),-3.5)
    lat=mat('laton',(.55,.33,.10),.36,1)
    for (KX,KY,KA,VI) in ([(-1.25,-1.10,-14,0),(.30,-1.42,24,1)] if HO==0 else []):
        # la llave del Tupungato, con su llavero de cuero
        bpy.ops.object.empty_add(location=(KX,KY,.27 if VI else .40),rotation=(0,0,math.radians(KA)));K=bpy.context.object;K.scale=(.62,)*3
        def P(o,m):o.parent=K;o.data.materials.append(m);return suav(o,.012)
        bpy.ops.mesh.primitive_cylinder_add(vertices=48,radius=.36,depth=.09,location=(0,0,0));a=bpy.context.object;a.scale=(1,.86,1)
        bpy.ops.mesh.primitive_cylinder_add(vertices=32,radius=.10,depth=1,location=(-.21,0,0));h=bpy.context.object;h.hide_render=True;h.parent=K;d=a.modifiers.new('d','BOOLEAN');d.object=h;P(a,lat if VI else osc)
        bpy.ops.mesh.primitive_cube_add(size=1,location=(.78,0,0));a=bpy.context.object;a.scale=(.98,.17,.05);P(a,lat if VI else hie)
        for k in range(7):bpy.ops.mesh.primitive_cube_add(size=1,location=(.55+k*.10,.10,0));a=bpy.context.object;a.scale=(.075,random.uniform(.04,.13),.05);P(a,lat if VI else hie)
        bpy.ops.mesh.primitive_torus_add(major_radius=.27,minor_radius=.02,location=(-.45,0,.02),rotation=(.12,.1,0));P(bpy.context.object,hie)
        
        if VI:continue
        bpy.ops.mesh.primitive_cube_add(size=1,location=(-1.05,.10,0));a=bpy.context.object;a.scale=(.85,.40,.06);a.rotation_euler=(0,0,-.16);P(a,cue).modifiers['b'].width=.05
    tuerca(-2.35,-2.0);tuerca(-2.0,-2.3,.13);tornillo(2.95,.7,1.9)
else:
    AN=4.6;AL=AN*680/2000
    def cha(x,y):return .06+.02*math.sin(x*1.3)+.05*max(0,x/2.3-.8)**2*8
    m=mat('chapa',tex='chapa.png',rt='chapa_r.png',me=.85,bump='chapa_h.png',bd=.28);t=m.node_tree;b=t.nodes['Principled BSDF']
    if que=='pintada':
        b2=t.nodes.new('ShaderNodeBsdfPrincipled');b2.inputs['Base Color'].default_value=(.25,.006,.006,1);b2.inputs['Roughness'].default_value=.28
        t.links.new(b.inputs['Normal'].links[0].from_socket,b2.inputs['Normal']);t.links.new(b2.outputs[0],t.nodes['Material Output'].inputs[0])
    if que.startswith('m_'):
        for l in list(t.links):t.links.remove(l)
        e=t.nodes.new('ShaderNodeEmission');q=t.nodes.new('ShaderNodeTexImage');q.image=im(f'let_{que[2:]}.png',True);t.links.new(q.outputs[0],e.inputs[0]);t.links.new(e.outputs[0],t.nodes['Material Output'].inputs[0]);S.view_settings.view_transform='Raw';S.cycles.use_denoising=False
    o=hoja('chapa',AN,AL,120,40,cha,m,(0,.05,.02),4);q=o.modifiers.new('s','SOLIDIFY');q.thickness=.035
    for x in(-1.72,1.72):
        bpy.ops.mesh.primitive_cylinder_add(vertices=32,radius=.075,depth=1,location=(x*math.cos(math.radians(4)),.05+x*math.sin(math.radians(4))+.62,0));k=bpy.context.object;k.hide_render=True;d=o.modifiers.new('d','BOOLEAN');d.object=k
    tornillo(-1.9,-1.35,.5);tornillo(-1.25,-1.6,2.6);tuerca(-2.3,-1.75);tuerca(1.9,1.65,.14);tornillo(2.35,-1.45,1.2);tuerca(1.6,-1.55,.13)
if not que.startswith('m_'):
    def luz(t,l,e,c,s,a=(0,0,0)):
        q=bpy.data.lights.new('l',t);q.energy=e;q.color=c;
        if t=='SPOT':q.spot_size=math.radians(74);q.spot_blend=.9;q.shadow_soft_size=s
        else:q.size=s
        o=bpy.data.objects.new('l',q);S.collection.objects.link(o);o.location=l;o.rotation_euler=(Vector(a)-Vector(l)).to_track_quat('-Z','Y').to_euler()
    luz('SPOT',(-3.0,3.6,5.2),2300 if que=='carta' else 3000,(1,.70,.40),.28);luz('AREA',(5,-4,4),90,(.45,.75,.95),3)
    luz('AREA',(1.5,5.5,4.5),60 if que=='carta' else 260,(1,.78,.5),2.2)
w=bpy.data.worlds.new('w');S.world=w;w.use_nodes=True;w.node_tree.nodes['Background'].inputs[0].default_value=(.02,.03,.035,1) if not que.startswith('m_') else (0,0,0,1)
if que.startswith('m_'):bpy.data.objects['banco'].hide_render=True;[setattr(o,'hide_render',True) for o in S.objects if o.name!='chapa']
c=bpy.data.cameras.new('c');c.lens=62;o=bpy.data.objects.new('c',c);S.collection.objects.link(o);o.location=(0,-2.2,14.4);o.rotation_euler=(Vector((0,-.05,0))-o.location).to_track_quat('-Z','Y').to_euler();S.camera=o
S.render.filepath=D+f'r_{que}{HO or ''}.png';bpy.ops.render.render(write_still=True)
