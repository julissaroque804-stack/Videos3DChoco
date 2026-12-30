
import bpy, sys, math, os

part, parts = map(int, sys.argv[sys.argv.index("--")+1:])
FPS = 24

filename = "guion.txt" if os.path.exists("guion.txt") else "guión.txt"
L = [l.strip().split("|",4) for l in open(filename, encoding="utf-8") if l.strip()]

os.makedirs("frames", exist_ok=True)

bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene

COL = {
"rojo":(.8,.02,.04), "rosado":(.8,.08,.3),
"amarillo":(.9,.55,.02), "azul":(.03,.25,.8),
"verde":(.03,.5,.15), "morado":(.2,.04,.6),
"piel":(.75,.35,.2), "blanco":(.85,.85,.9),
"negro":(.01,.01,.02)
}

def mat(c):
    m = bpy.data.materials.new(c)
    m.diffuse_color = (*COL[c],1)
    m.use_nodes = True
    m.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (*COL[c],1)
    return m

def add(parent, kind, loc, scale, color, rot=(0,0,0)):
    if kind=="esf":
        bpy.ops.mesh.primitive_uv_sphere_add(segments=32, ring_count=16)
    elif kind=="cil":
        bpy.ops.mesh.primitive_cylinder_add(vertices=32)
    else:
        bpy.ops.mesh.primitive_cube_add()

    o = bpy.context.object
    o.location, o.scale, o.rotation_euler = loc, scale, rot

    if kind!="esf":
        mod=o.modifiers.new("Bordes suaves","BEVEL")
        mod.width, mod.segments = .2, 4

    bpy.ops.object.shade_smooth()
    o.data.materials.append(mat(color))
    o.parent=parent
    return o

def build(kind,c):
    g=bpy.data.objects.new(kind,None)
    sc.collection.objects.link(g)

    if kind=="mano":
        add(g,"cubo",(0,0,0),(.85,.35,.9),"piel")
        add(g,"cil",(0,0,-1.8),(.5,.35,1.1),"piel")
        for i,x in enumerate((-.6,-.2,.2,.6)):
            h=(.65,.8,.75,.55)[i]
            add(g,"esf",(x,0,.8+h),(.19,.2,h),"piel")
        add(g,"esf",(1.05,0,.1),(.22,.22,.7),"piel")
        add(g,"esf",(0,-.37,0),(.5,.08,.45),c)

    elif kind=="persona":
        add(g,"cil",(0,0,-.6),(.75,.55,.8),c)
        add(g,"esf",(0,0,.95),(.85,.8,.85),"piel")
        add(g,"esf",(0,.1,1.4),(.9,.85,.6),"negro")
        for x in (-.3,.3):
            add(g,"esf",(x,-.75,1),(.17,.1,.2),"blanco")
            add(g,"esf",(x,-.85,.98),(.09,.05,.11),"negro")
            add(g,"cil",(x,0,-1.75),(.22,.22,.45),"azul")
        for x in (-.95,.95):
            add(g,"esf",(x,0,-.6),(.22,.22,.75),c)
        add(g,"esf",(0,-.78,.6),(.2,.06,.09),"rojo")

    elif kind=="tubo":
        add(g,"cubo",(0,0,0),(.55,.35,1.2),"blanco")
        add(g,"cubo",(0,-.05,0),(.57,.37,.35),c)
        add(g,"cil",(0,0,1.5),(.3,.3,.3),"azul")

    elif kind=="cubo":
        add(g,"cubo",(0,0,0),(1.3,.8,.65),c)

    elif kind=="hielo":
        for p,s in (((-.6,0,-.3),.65),((.65,.2,0),.55),((0,-.2,.8),.45)):
            add(g,"cubo",p,(s,s,s),c,(p[0],p[2],.4))

    elif kind=="agua":
        add(g,"cil",(0,0,2),(.3,.3,.15),"blanco")
        for i in range(30):
            add(g,"esf",(math.sin(i*2.1)*.25,math.cos(i)*.2,1.7-i*.13),(.1,.1,.17),c)

    elif kind=="cruz":
        add(g,"cubo",(0,0,0),(.45,.35,1.4),c)
        add(g,"cubo",(0,0,0),(1.4,.35,.45),c)

    elif kind=="corazon":
        for x in (-.5,.5):
            add(g,"esf",(x,0,.35),(.75,.5,.75),c)
        add(g,"cubo",(0,0,-.2),(.6,.4,.6),c,(0,math.pi/4,0))

    else:
        raise SystemExit("Objeto desconocido: "+kind)

    return g

groups=[build(l[2],l[3]) for l in L]

floor=add(None,"cil",(0,0,-3.2),(9,9,.2),"morado")

w=bpy.data.worlds.new("w")
sc.world=w
w.use_nodes=True
w.node_tree.nodes["Background"].inputs["Color"].default_value=(.04,.015,.09,1)

for loc,e,size in (((-4,-5,6),900,3),((5,-3,2),300,4),((2,4,5),600,2)):
    d=bpy.data.lights.new("l","AREA")
    d.energy,d.size=e,size
    o=bpy.data.objects.new("l",d)
    sc.collection.objects.link(o)
    o.location=loc
    t=o.constraints.new("TRACK_TO")
    t.target=floor
    t.track_axis="TRACK_NEGATIVE_Z"
    t.up_axis="UP_Y"

target=bpy.data.objects.new("t",None)
sc.collection.objects.link(target)

cam=bpy.data.objects.new("c",bpy.data.cameras.new("c"))
sc.collection.objects.link(cam)
sc.camera=cam
cam.data.lens=55

t=cam.constraints.new("TRACK_TO")
t.target=target
t.track_axis="TRACK_NEGATIVE_Z"
t.up_axis="UP_Y"

sc.render.engine="CYCLES"
sc.cycles.samples=16
sc.cycles.use_denoising=True
sc.render.resolution_x=540
sc.render.resolution_y=960
sc.render.resolution_percentage=100

total=int(float(L[-1][1])*FPS)

for f in range(part,total,parts):
    s=f/FPS
    i=next((k for k,l in enumerate(L) if s<float(l[1])),len(L)-1)
    u=s-float(L[i][0])

    for k,g in enumerate(groups):
        g.hide_render=k!=i
        for o in g.children:
            o.hide_render=k!=i

    g=groups[i]
    p=min(1,u/.4)
    pop=1+2.2*(p-1)**3+1.2*(p-1)**2
    g.scale=(max(pop,.01),)*3
    g.rotation_euler.z=math.sin(u*1.3)*.35
    g.location.z=math.sin(s*3)*.12

    a=math.sin(u*.6)*.4
    d=14-min(u,4)*.5
    cam.location=(math.sin(a)*d,-math.cos(a)*d,1.5)

    sc.render.filepath=os.path.abspath(f"frames/{f:05d}.png")
    sc.frame_set(1)
    bpy.ops.render.render(write_still=True)
