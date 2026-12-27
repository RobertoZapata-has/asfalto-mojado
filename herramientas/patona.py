# Rueda para la arena: cubierta de barro 4x4 (tacos centrales trabados, hombros largos y cortos alternados que bajan por el flanco,
# nervios que escupen el barro) sobre llanta de acero con aro atornillado. Dibujo propio, sin marcas
import sys,os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import autos as A
from autos import *
go=(.022,.021,.020);gc=(.034,.032,.030);gf=(.013,.013,.013);ac=(.33,.34,.35);os_=(.030,.031,.034);az=(.60,.60,.57);ro=(.42,.10,.03)
def hacer_patona(col,alta):
    bm=bmesh.new();L=bm.loops.layers.float_color.new('Col')
    def cara(v,c,a=None):
        try:f=bm.faces.new(v)
        except ValueError:return
        f.normal_update()
        if a is not None and f.normal.dot(a)<0:f.normal_flip()
        for l in f.loops:l[L]=(*c,1)
    P=lambda x,r,a:V((x,r*math.cos(a),r*math.sin(a)))
    def torno(pf,n,c,cx=0,cz=0,fuera=1):
        a=[[bm.verts.new(P(x,r,i*math.tau/n)) for i in range(n)] for x,r in pf]
        for j in range(len(pf)-1):
            dx,dr=pf[j+1][0]-pf[j][0],pf[j+1][1]-pf[j][1]
            for i in range(n):
                m=(i+.5)*math.tau/n;k=(-dr,dx);no=V((k[0],k[1]*math.cos(m),k[1]*math.sin(m)))*fuera;cara((a[j][i],a[j][(i+1)%n],a[j+1][(i+1)%n],a[j+1][i]),c,no)
    n=44 if alta else 20;corona=lambda x:.3215-.30*max(0,abs(x)-.03)**2*3.2
    # carcasa: flanco, hombro y banda
    torno([(-.128,.205),(-.158,.222),(-.176,.255),(-.172,.288),(-.150,.310),(-.09,corona(.09)),(0,corona(0)),(.09,corona(.09)),(.150,.310),(.172,.288),(.176,.255),(.158,.222),(.128,.205)],n,gf)
    N=17 if alta else 12;pa=math.tau/N;R_=.336
    def taco(pts,h,c,bis=.0035,base=0,sur=None):# pts en (x, metros de arco); h: alto del taco
        cx=sum(p[0] for p in pts)/len(pts);cs=sum(p[1] for p in pts)/len(pts);ar=lambda x,s,e:P(x,corona(x)+e,s/R_);ins=lambda p,k:(p[0]+(cx-p[0])*k,p[1]+(cs-p[1])*k);k=.13
        b=[bm.verts.new(ar(*ins(p,-.05),-.003)) for p in pts];m=[bm.verts.new(ar(*p,h-bis)) for p in pts];t=[bm.verts.new(ar(*ins(p,k),h)) for p in pts];q=len(pts);ce=ar(cx,cs,0)
        for i in range(q):
            j=(i+1)%q;d=(b[i].co+b[j].co)/2-ce;cara((b[i],b[j],m[j],m[i]),gf,d);cara((m[i],m[j],t[j],t[i]),c,d+ce.normalized()*.02)
        cara(t,c,V((0,ce.y,ce.z)))
    for i in range(N):
        s0=i*pa*R_;w=pa*R_
        for l,ds in((1,0.),(-1,.5)):
            s=s0+ds*w;X=lambda *p:[(l*x,s+y*w*l) for x,y in p]
            # par central en forma de gancho, trabado con el del otro lado
            taco(X((-.012,-.30),(.030,-.36),(.074,-.16),(.070,.12),(.036,.02),(.030,.26),(-.016,.20)),.0235,gc)
            taco(X((.048,.24),(.084,.20),(.090,.52),(.054,.58)),.0225,gc)
            # hombro: uno largo, uno corto, y su garra bajando por el flanco
            for k,(y0,y1,x1) in enumerate(((-.34,.08,.166),(.20,.52,.154))):
                taco(X((.098,y0+.05),(.130,y0),(x1,y0+.02),(x1,y1-.02),(.128,y1),(.098,y1-.07)),.0225,gc)
                if not alta and k:continue
                a0,a1=(s+(y0+.03)*w*l)/R_,(s+(y1-.04)*w*l)/R_;am=(a0+a1)/2;pf=[(x1,corona(x1)+.020),(.183,.300),(.193,.282 if k else .272),(.186,.268 if k else .250)] ;pi=[(x1-.02,.305),(.166,.296),(.172,.280 if k else .270),(.174,.266 if k else .248)];an=(1,1,.82,.55)
                o=[[bm.verts.new(P(l*x,r,am+(a-am)*g)) for a in(a0,a1)] for (x,r),g in zip(pf,an)];d_=[[bm.verts.new(P(l*x,r,am+(a-am)*g*1.12)) for a in(a0,a1)] for (x,r),g in zip(pi,an)]
                for j in range(3):
                    cara((o[j][0],o[j][1],o[j+1][1],o[j+1][0]),gc,V((l,.5*math.cos(am),.5*math.sin(am))))
                    for e in(0,1):cara((o[j][e],o[j+1][e],d_[j+1][e],d_[j][e]),gf,(o[j][e].co-o[j][1-e].co))
                cara((o[3][0],o[3][1],d_[3][1],d_[3][0]),gf,-V((0,math.cos(am),math.sin(am))))
            if alta:# nervio chico que despega el barro
                taco(X((.086,-.02),(.096,-.04),(.096,.12),(.086,.14)),.009,gf,.002)
    # letras en relieve del flanco: solo bloques, sin marca
    if alta:
        for l in(1,-1):
            for g in range(2):
                for k in range(9):
                    a=g*math.pi+(k-4)*.105+.4;q=[]
                    for r,da in((.231,-.036),(.231,.036),(.245,.036),(.245,-.036)):q.append(bm.verts.new(P(l*(.1735+(r-.231)*.5),r,a+da*(.8 if k%3 else 1))))
                    cara(q,(.10,.10,.095),V((l,0,0)))
    # llanta de acero, honda, con aro atornillado
    torno([(.128,.206),(.150,.212),(.158,.206),(.158,.186),(.146,.180)],n,ac);torno([(.146,.180),(.10,.176),(.02,.170),(-.10,.176),(-.13,.200)],n,os_,fuera=-1)
    torno([(-.12,.2),(-.12,.0001)],n//2,(.02,.02,.022),fuera=-1);torno([(-.02,.13),(-.018,.0001)],n//2,(.26,.26,.27),fuera=-1)
    # disco con ocho ventanas redondeadas
    M=64 if alta else 24;RR=(.176,.158,.140,.120,.104,.088,.070);xs=(.030,.046,.058,.064,.066,.068,.070);W=[[bm.verts.new(P(x,r,i*math.tau/M)) for i in range(M)] for r,x in zip(RR,xs)];h_=lambda i,j:(((i%M+.5)*8/M)%1-.5)**2/.1+((RR[j]+RR[j+1])/2-.131)**2/.0008<1
    for j in range(1,len(RR)-1):
        for i in range(M):
            q=[h_(i,j),h_(i-1,j),h_(i,j-1),h_(i-1,j-1)]
            if any(q) and not all(q):
                v=W[j][i];th=math.atan2(v.co.z,v.co.y);r=math.hypot(v.co.y,v.co.z);k=round(th/(math.tau/8)-.5)+.5;u=th/(math.tau/8)-k;d=math.hypot(u/.316,(r-.131)/.0283)
                if d>.2:u/=d;r=.131+(r-.131)/d;th=(u+k)*math.tau/8;v.co.y,v.co.z=r*math.cos(th),r*math.sin(th)
    for j in range(len(RR)-1):
        for i in range(M):
            if h_(i,j):
                for (p,q),(jj,ii) in(((W[j][i],W[j][(i+1)%M]),(j-1,i)),((W[j+1][(i+1)%M],W[j+1][i]),(j+1,i)),((W[j+1][i],W[j][i]),(j,i-1)),((W[j][(i+1)%M],W[j+1][(i+1)%M]),(j,i+1))):
                    if 0<=jj<len(RR)-1 and not h_(ii,jj):
                        c=V((p.co+q.co)/2);cc=P(0,.131,(math.floor(i*8/M)+.5)*math.tau/8);cara((p,q,bm.verts.new(q.co-V((.03,0,0))),bm.verts.new(p.co-V((.03,0,0)))),os_,V((0,cc.y-c.y,cc.z-c.z)))
                continue
            cara((W[j][i],W[j][(i+1)%M],W[j+1][(i+1)%M],W[j+1][i]),ac,V((1,0,0)))
    torno([(.070,.070),(.070,.046),(.104,.042),(.112,.034),(.112,.0001)],20 if alta else 10,os_)
    def bulon(r,a,x,h,e,c):
        o=P(0,r,a);v0=[bm.verts.new(V((x,o.y+e*math.cos(b),o.z+e*math.sin(b)))) for b in[j*math.tau/6 for j in range(6)]];v1=[bm.verts.new(v.co+V((h,0,0))) for v in v0];cara(v1,c,V((1,0,0)))
        for i in range(6):cara((v0[i],v0[(i+1)%6],v1[(i+1)%6],v1[i]),c,(v0[i].co+v0[(i+1)%6].co)/2-V((x,o.y,o.z)))
    if alta:
        for k in range(20):bulon(.196,(k+.5)*math.tau/20,.156,.007,.0062,az)
        for k in range(6):bulon(.058,k*math.tau/6,.070,.020,.0085,az)
        for k in range(3):# gancho de rescate en el aro
            a=k*math.tau/3+.2;q=[P(.160,.205,a-.10),P(.160,.205,a+.10),P(.160,.184,a+.08),P(.160,.184,a-.08)];cara([bm.verts.new(v) for v in q],ro,V((1,0,0)))
    bmesh.ops.delete(bm,geom=[v for v in bm.verts if not v.link_faces],context='VERTS')
    o=obj('patona'+('_a' if alta else '_b'),bm,'rueda',col);filos(o,30);print(o.name,sum(len(p.vertices)-2 for p in o.data.polygons));return o
if __name__=='__main__':
    bpy.ops.wm.read_factory_settings(use_empty=True);A.mats();k=bpy.data.collections.new('p');bpy.context.scene.collection.children.link(k);T=[hacer_patona(k,True),hacer_patona(k,False)];exportar(T,os.path.join(os.path.dirname(os.path.abspath(__file__)),'patona.glb'))
    if len(sys.argv)>1:
        S=bpy.context.scene;T[1].hide_render=True;S.render.engine='CYCLES';S.cycles.samples=24;S.view_settings.view_transform='Standard';w=bpy.data.worlds.new('w');S.world=w;w.use_nodes=True;w.node_tree.nodes['Background'].inputs[0].default_value=(.8,.85,.9,1);w.node_tree.nodes['Background'].inputs[1].default_value=1.1
        l=bpy.data.lights.new('s','SUN');l.energy=5;o=bpy.data.objects.new('s',l);o.rotation_euler=(.6,.9,.3);S.collection.objects.link(o);cd=bpy.data.cameras.new('c');cd.lens=60;q=bpy.data.objects.new('c',cd);S.collection.objects.link(q);S.camera=q;S.render.resolution_x=700;S.render.resolution_y=600
        for i,p in enumerate(((1.35,-1.0,.35),(.45,-1.55,.45),(1.6,0,0))):q.location=p;q.rotation_euler=(-V(p)).to_track_quat('-Z','Y').to_euler();S.render.filepath=f'/tmp/ed/r{i}.png';bpy.ops.render.render(write_still=True)
