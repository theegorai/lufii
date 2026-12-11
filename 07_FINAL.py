# ARENA v6 | Blender 4.x | clears current scene
import bpy, math, random
from mathutils import Vector

STAGE = 6
FINAL = True


def set_compatible_engine(scene):
    for engine in ('BLENDER_EEVEE_NEXT','BLENDER_EEVEE','CYCLES'):
        try:
            scene.render.engine=engine
            return engine
        except (TypeError, ValueError): pass
    raise RuntimeError('No supported render engine')


def clear_scene():
    bpy.ops.object.select_all(action='SELECT')
    bpy.ops.object.delete(use_global=False)
    scene = bpy.context.scene
    set_compatible_engine(scene)
    scene.render.resolution_x = 1920
    scene.render.resolution_y = 1200
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = 'PNG'
    scene.render.film_transparent = False
    if scene.world is None: scene.world=bpy.data.worlds.new("World")
    scene.world.color = (0.012, 0.016, 0.028)


def make_mat(name, color, metallic=0.0, rough=0.55, emission=None, strength=1.0, transmission=0.0, alpha=1.0):
    m = bpy.data.materials.new(name)
    m.diffuse_color = (*color, alpha)
    m.use_nodes = True
    p = m.node_tree.nodes.get('Principled BSDF')
    p.inputs['Base Color'].default_value = (*color, 1)
    p.inputs['Metallic'].default_value = metallic
    p.inputs['Roughness'].default_value = rough
    if 'Transmission Weight' in p.inputs:
        p.inputs['Transmission Weight'].default_value = transmission
    elif 'Transmission' in p.inputs:
        p.inputs['Transmission'].default_value = transmission
    if 'Alpha' in p.inputs:
        p.inputs['Alpha'].default_value = alpha
    if emission:
        if 'Emission Color' in p.inputs:
            p.inputs['Emission Color'].default_value = (*emission, 1)
        elif 'Emission' in p.inputs:
            p.inputs['Emission'].default_value = (*emission, 1)
        if 'Emission Strength' in p.inputs:
            p.inputs['Emission Strength'].default_value = strength
    if alpha < 0.99:
        try:
            if hasattr(m, 'surface_render_method'):
                m.surface_render_method = 'DITHERED'
            elif hasattr(m, 'blend_method'):
                m.blend_method = 'BLEND'
        except Exception:
            pass
    return m


def add_cube(name, loc, dims, material=None, bevel=0.0, rotation=0.0):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc)
    o = bpy.context.object
    o.name = name
    o.dimensions = dims
    o.rotation_euler[2] = rotation
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    if material:
        o.data.materials.append(material)
    if bevel > 0:
        mod = o.modifiers.new('Фаски', 'BEVEL')
        mod.width = bevel
        mod.segments = 3
        o.modifiers.new('Взвешенные нормали', 'WEIGHTED_NORMAL')
    return o


def add_cylinder(name, loc, radius, depth, material=None, vertices=48, rotation=None):
    bpy.ops.mesh.primitive_cylinder_add(vertices=vertices, radius=radius, depth=depth, location=loc)
    o = bpy.context.object
    o.name = name
    if rotation is not None:
        o.rotation_euler = rotation
    if material:
        o.data.materials.append(material)
    bevel = o.modifiers.new('Мягкие фаски', 'BEVEL')
    bevel.width = min(0.06, depth * 0.08)
    bevel.segments = 2
    o.modifiers.new('Взвешенные нормали', 'WEIGHTED_NORMAL')
    return o


def add_sphere(name, loc, scale, material, segments=16, rings=12):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=segments, ring_count=rings, radius=1, location=loc)
    o = bpy.context.object
    o.name = name
    o.scale = scale
    if material:
        o.data.materials.append(material)
    for poly in o.data.polygons:
        poly.use_smooth = True
    return o


def add_limb(name, start, end, radius, material, vertices=12):
    a, b = Vector(start), Vector(end)
    direction = b - a
    bpy.ops.mesh.primitive_cylinder_add(vertices=vertices, radius=radius, depth=direction.length, location=(a+b)*0.5)
    o = bpy.context.object
    o.name = name
    o.rotation_euler = direction.to_track_quat('Z', 'Y').to_euler()
    if material:
        o.data.materials.append(material)
    for poly in o.data.polygons:
        if len(poly.vertices) == 4:
            poly.use_smooth = True
    return o


def add_curve(name, points, radius, material, cyclic=False):
    c = bpy.data.curves.new(name, 'CURVE')
    c.dimensions = '3D'
    c.resolution_u = 3
    c.bevel_depth = radius
    c.bevel_resolution = 3
    s = c.splines.new('BEZIER' if len(points)>3 else 'POLY')
    if s.type == 'BEZIER':
        s.bezier_points.add(len(points)-1)
        for p, co in zip(s.bezier_points, points):
            p.co = co
            p.handle_left_type = p.handle_right_type = 'AUTO'
    else:
        s.points.add(len(points)-1)
        for p, co in zip(s.points, points): p.co = (*co, 1)
    s.use_cyclic_u = cyclic
    o = bpy.data.objects.new(name, c)
    bpy.context.collection.objects.link(o)
    if material:
        o.data.materials.append(material)
    if STAGE == 1:
        bpy.context.view_layer.objects.active = o
        bpy.ops.object.select_all(action="DESELECT")
        o.select_set(True)
        bpy.ops.object.convert(target="MESH")
        o = bpy.context.object
    return o


def add_text(name, body, loc, size, material, rotation=(math.pi/2, 0, 0), align='CENTER'):
    data = bpy.data.curves.new(name, 'FONT')
    data.body = body
    data.size = size
    data.align_x = align
    data.align_y = 'CENTER'
    data.extrude = 0.006
    ob = bpy.data.objects.new(name, data)
    bpy.context.collection.objects.link(ob)
    ob.location = loc
    ob.rotation_euler = rotation
    if material:
        ob.data.materials.append(material)
    return ob


def make_annulus_mesh(name, scale_inner, scale_outer, z, a=30.0, b=22.0, segments=192):
    verts = []
    for scale in (scale_inner, scale_outer):
        for i in range(segments):
            t = 2*math.pi*i/segments
            verts.append((a*scale*math.cos(t), b*scale*math.sin(t), z))
    faces = []
    for i in range(segments):
        j = (i+1) % segments
        # Winding gives the top surface an upward normal.
        faces.append((i, segments+i, segments+j, j))
    mesh = bpy.data.meshes.new(name + ' | mesh')
    mesh.from_pydata(verts, [], faces)
    mesh.update()
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.collection.objects.link(obj)
    return obj, verts, faces


def stadium_bowl(m):
    rng=random.Random(67)
    verts=[]; seats=[]; faces=[]; sv=[]; sf=[]; mids=[]
    def boxmesh(c,t,offset,dims,mat):
        k=len(sv); w,d,h=dims; u,v,z=offset
        for zz in (-h/2,h/2):
            for xx,yy in ((-w/2,-d/2),(w/2,-d/2),(w/2,d/2),(-w/2,d/2)):
                sv.append((c[0]+(u+xx)*math.sin(t)-(v+yy)*math.cos(t),c[1]-(u+xx)*math.cos(t)-(v+yy)*math.sin(t),c[2]+z+zz))
        sf.extend(tuple(k+j for j in f) for f in ((0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7))); mids.extend([mat]*6)
    def sector(name,r0,r1,z,lo,hi,mat,depth):
        v=[]; f=[]; n=24
        for j in range(n+1):
            t=lo+(hi-lo)*j/n
            for r in (r0,r1): v.append((r*math.cos(t),.82*r*math.sin(t),z))
        for j in range(n): f.append((2*j,2*j+1,2*j+3,2*j+2))
        mesh=bpy.data.meshes.new(name); mesh.from_pydata(v,[],f); mesh.update(); ob=bpy.data.objects.new(name,mesh); bpy.context.collection.objects.link(ob); mesh.materials.append(mat); ob.modifiers.new('Толщина','SOLIDIFY').thickness=depth
        return ob
    for row in range(22):
        r=39+row*1.25+(5 if row>=11 else 0); z=.65+row*.36+(1.0 if row>=11 else 0)
        for sec in range(12):
            a=sec*math.tau/12; b=a+math.tau/12; gap=1.15/r
            sector('Трибуна %02d / ряд %02d'%(sec+1,row+1),r,r+1.25,z,a+gap,b-gap,m['concrete'],.39)
            n=int((b-a-2*gap)*r*.82/.83)
            for j in range(n):
                t=a+gap+(b-a-2*gap)*(j+.5)/n; c=((r+.69)*math.cos(t),.82*(r+.69)*math.sin(t),z)
                seats.append(c)
                for off,dim,mi in [((0,0,.47),(.54,.48,.12),0),((0,-.25,.78),(.54,.10,.65),0),((0,0,.23),(.10,.30,.46),1),((-.32,0,.69),(.07,.43,.08),1),((.32,0,.69),(.07,.43,.08),1),((-.32,-.13,.53),(.055,.055,.32),1),((.32,-.13,.53),(.055,.055,.32),1)]: boxmesh(c,math.atan2(c[1],c[0]),off,dim,mi)
                if rng.random()<.67: verts.append(c)
        # Stair flights are physically separate from seating blocks.
        for sec in range(12):
            t=sec*math.tau/12
            for j in range(2):
                rr=r+(j+.5)*.625; zz=z-.18+j*.18
                add_cube('Ступень прохода',(rr*math.cos(t),.82*rr*math.sin(t),zz-.12),(.63,1.65,.24),m['concrete'],.02,t)
    mesh=bpy.data.meshes.new('Кресла'); mesh.from_pydata(sv,[],sf); mesh.update(); ob=bpy.data.objects.new('Кресла | индивидуальные',mesh); bpy.context.collection.objects.link(ob); mesh.materials.append(m['seat']); mesh.materials.append(m['metal']); mesh.polygons.foreach_set('material_index',mids)
    for sec in range(12):
        t=sec*math.tau/12; a=t-math.tau/24; b=t+math.tau/24
        sector('Кольцевой коридор',52.75,57.75,4.25,a,b,m['floor'],.45)
        sector('Верхний обход',71.5,77,9.21,a,b,m['floor'],.45)
        # Open portal between two piers, with a lintel, no blocking wall.
        for r,z in ((55,4.25),(75,9.21)):
            x,y=r*math.cos(t),.82*r*math.sin(t)
            for side in (-1,1): add_cube('Пилон входа',(x-side*1.65*math.sin(t),y+side*1.65*math.cos(t),z+1.35),(1.0,.48,2.7),m['concrete'],.04,t)
            add_cube('Перемычка входа',(x,y,z+2.85),(1.0,3.8,.30),m['metal'],.04,t)
            add_text('Номер сектора',('EXIT  %02d'%(sec+1)),(x-.55*math.cos(t),y-.55*math.sin(t),z+2.85),.25,m['gold'],rotation=(math.pi/2,0,t-math.pi/2))
        # External access ramp to upper concourse.
        for j in range(18):
            rr=77+j*.85; zz=9.21-(j+1)*.49
            add_cube('Внешняя лестница',(rr*math.cos(t),.82*rr*math.sin(t),zz-.22),(.94,2.4,.48),m['concrete'],.02,t)
    add_cube('Партер',(0,0,-.2),(76,63,.4),m['floor'],.08)
    for sec in range(12):
        t=sec*math.tau/12
        for j in range(3):
            rr=37.5+j*.5; zz=(j+1)*.65/3
            add_cube('Вход из партера',(rr*math.cos(t),.82*rr*math.sin(t),zz-.12),(.6,1.8,.24),m['concrete'],.02,t)
        for j in range(4):
            rr=55.75+j*.5; zz=4.25+(j+1)*.34
            add_cube('Переход между ярусами',(rr*math.cos(t),.82*rr*math.sin(t),zz-.12),(.6,1.7,.24),m['concrete'],.02,t)
    for rad,z,dep,ma in ((14,.25,.5,'black'),(12,.65,.3,'metal'),(10.5,.9,.2,'amber'),(10,1.05,.2,'stage')): add_cylinder('Центральная сцена' if rad==10 else 'Ступень сцены',(0,-7,z),rad,dep,m[ma],128)
    mesh=bpy.data.meshes.new('Точки занятых кресел'); mesh.from_pydata(verts,[],[]); mesh.update(); emitter=bpy.data.objects.new('GN | занятые кресла',mesh); bpy.context.collection.objects.link(emitter); emitter.hide_render=True; emitter.hide_viewport=True
    print('Seats:',len(seats),'Occupied:',len(verts))
    return emitter

def build_roof_and_screen(m):
    add_cube('Медиакуб | корпус',(0,3,19),(23,18,8),m['black'],.35)
    for t,w,d in ((0,22,9),(math.pi,22,9),(math.pi/2,17,11.5),(-math.pi/2,17,11.5)):
        x=d*math.sin(t); y=3-d*math.cos(t)
        add_cube('LED | грань медиакуба',(x,y,19),(w,.12,7),m['screen'],.12,t)
        for z,txt,size in ((20.2,'THE INTERNATIONAL',1.0),(18.5,'GRAND FINAL  /  2026',.65)):
            add_text('Титр',txt,(x+.12*math.sin(t),y-.12*math.cos(t),z),size,m['gold'],rotation=(math.pi/2,0,t))
    for x in (-10,10):
        for y in (-4,10): add_cube('Подвес медиакуба',(x,y,27),(.16,.16,8),m['metal'])
    for i in range(24):
        t=i*math.tau/24
        add_limb('Радиальная ферма',(18*math.cos(t),15*math.sin(t),31),(76*math.cos(t),62*math.sin(t),25),.16,m['metal'])
        add_limb('Стойка крыши',(76*math.cos(t),62*math.sin(t),9),(76*math.cos(t),62*math.sin(t),25),.23,m['metal'])
    if STAGE>=2:
        for r,z in ((76,25),(72,28),(15,13)):
            add_curve('Кольцевая ферма',[(r*math.cos(i*math.tau/64),.82*r*math.sin(i*math.tau/64),z) for i in range(64)],.13,m['metal'] if r>20 else m['cyan'],True)
        for r,z in ((52.6,4.95),(71.4,9.9)):
            for sec in range(12):
                a=sec*math.tau/12+.035; b=(sec+1)*math.tau/12-.035
                add_curve('Поручень сектора',[(r*math.cos(a+(b-a)*i/16),.82*r*math.sin(a+(b-a)*i/16),z) for i in range(17)],.055,m['metal'])

def build_player_booth_shell(m, sign):
    cx = sign*8.5
    # Each team gets a fully framed glass room, with a continuous floor and top ring.
    add_cube('Пол игровой комнаты',(cx,0,0.24),(4.9,15.0,0.24),m['booth_floor'],0.10)
    outer_x, inner_x = sign*10.95, sign*6.05
    zc, height = 2.05, 3.65
    for x in (outer_x,inner_x):
        add_cube('Стеклянная стена комнаты',(x,0,zc),(0.055,14.5,height),m['glass'])
        for y in (-7.25,-4.85,-2.45,0,2.45,4.85,7.25):
            add_cube('Стойка стеклянной комнаты',(x,y,zc),(0.16,0.16,height+0.12),m['metal'],0.035)
    for y in (-7.25,7.25):
        if y>0:
            for dx in (-1.55,1.55): add_cube('Стекло у входа',(cx+dx,y,zc),(1.8,.055,height),m['glass'])
            add_cube('Дверь кабины | стекло',(cx,y,1.55),(1.15,.06,2.6),m['glass'],rotation=.35)
            add_cube('Ручка двери',(cx+.42,y-.13,1.4),(.08,.15,.32),m['metal'],.02)
        else: add_cube('Торцевая стеклянная стена',(cx,y,zc),(4.9,0.055,height),m['glass'])
        for x in (outer_x,inner_x):
            add_cube('Угловая стойка комнаты',(x,y,zc),(0.17,0.17,height+0.12),m['metal'],0.035)
    for j in range(5):
        yy=-5.2+j*2.6
        add_cube('LED панель игрока',(inner_x-sign*.08,yy,.65),(.12,2.42,.65),m['screen'],.04)
        add_text('Номер игрока',str(j+1),(inner_x-sign*.15,yy,.65),.34,m['gold'],rotation=(math.pi/2,0,-sign*math.pi/2))
    # Strong coloured top frame and entrance portal.
    for x in (outer_x,inner_x):
        add_cube('Верхняя балка комнаты',(x,0,3.92),(0.20,14.7,0.20),m['metal'],0.04)
    for y in (-7.25,7.25):
        add_cube('Верхняя торцевая балка',(cx,y,3.92),(4.9,0.20,0.20),m['metal'],0.04)
    accent = m['cyan'] if sign < 0 else m['red']
    for dx in (-2.15,2.15): add_cube('Световая полоса игровой комнаты',(cx+dx,0,3.83),(.10,13.8,.075),accent,.025)
    add_cube('Табличка команды',(cx,0,4.27),(3.3,0.10,0.34),m['black'],0.05)
    label = 'TEAM RADIANT' if sign < 0 else 'TEAM DIRE'
    add_text('Название команды '+label,label,(cx, -0.07,4.27),0.24,accent,rotation=(math.pi/2,0,0))


def build_workstation(m, sign, y, index):
    # Left team looks inward (+X); right team looks inward (-X).
    desk_x = sign*8.15
    player_x = desk_x + sign*0.86
    accent = m['cyan'] if sign < 0 else m['red']
    # Desk, steel legs, modesty panel.
    add_cube('Стол игрока %d'%index,(desk_x,y,1.15),(1.48,1.55,0.13),m['desk'],0.07)
    for dx in (-0.58,0.58):
        for dy in (-0.59,0.59):
            add_cube('Ножка игрового стола',(desk_x+dx,y+dy,0.63),(0.075,0.075,0.94),m['metal'],0.018)
    add_cube('Опора под столешницей',(desk_x,y,0.89),(1.15,0.12,0.12),m['black'],0.025)
    # Monitor with bright screen facing the player.
    mon_x = desk_x - sign*0.54
    add_cube('Монитор игрока %d | корпус'%index,(mon_x,y,1.79),(0.12,0.91,0.68),m['black'],0.055)
    screen_x = mon_x + sign*0.068
    add_cube('Монитор игрока %d | изображение'%index,(screen_x,y,1.80),(0.018,0.77,0.54),m['screen_glow'],0.018)
    add_cube('UI экрана | верхняя строка',(screen_x+sign*0.012,y,2.00),(0.012,0.60,0.025),accent,0.006)
    for j in range(3):
        add_cube('UI экрана | строка',(screen_x+sign*0.014,y-0.19+j*0.18,1.72),(0.012,0.38,0.022),m['ui'],0.005)
    add_limb('Стойка монитора',(mon_x,y,1.44),(mon_x,y,1.57),0.035,m['metal'])
    add_cube('Основание монитора',(mon_x,y,1.37),(0.42,0.32,0.055),m['metal'],0.025)
    # Keyboard, individual rows of keys and gaming mouse.
    kb_x = desk_x - sign*0.10
    add_cube('Механическая клавиатура',(kb_x,y+0.02,1.245),(0.34,0.62,0.045),m['black'],0.025)
    for row in range(3):
        for key in range(9):
            add_cube('Клавиша',(kb_x-sign*0.01,y-0.23+key*0.058,1.272),(0.022,0.042,0.012),m['key'],0.004)
    add_sphere('Игровая мышь',(desk_x-sign*0.55,y-0.36,1.27),(0.085,0.13,0.045),m['black'],12,8)
    add_curve('Кабель мыши',[(desk_x-sign*0.55,y-0.25,1.27),(desk_x-sign*0.48,y-0.08,1.25),(desk_x-sign*0.35,y+0.08,1.24)],0.012,m['metal'])
    # PC case with visible glass side and three RGB fans.
    pc_x = desk_x + sign*0.53
    add_cube('Игровой системный блок %d | корпус'%index,(pc_x,y+0.48,1.64),(0.46,0.53,0.82),m['pc_case'],0.07)
    panel_x = pc_x - sign*0.237
    add_cube('Боковая панель корпуса',(panel_x,y+0.48,1.66),(0.018,0.43,0.68),m['pc_glass'],0.015)
    for fy in (-0.12,0.10):
        fan = add_cylinder('RGB вентилятор корпуса',(panel_x-sign*0.018,y+0.48+fy,1.66),0.105,0.025,accent,32,rotation=(0,math.pi/2,0))
    add_cube('Световая полоса системного блока',(pc_x-sign*0.241,y+0.48,1.95),(0.02,0.30,0.025),accent,0.008)
    # Player chair with swivel post, five-star base and backrest.
    add_cylinder('Основание кресла',(player_x,y,0.17),0.36,0.09,m['black'],32)
    add_cylinder('Газлифт кресла',(player_x,y,0.44),0.075,0.48,m['metal'],20)
    add_cube('Сиденье игрового кресла',(player_x,y,0.68),(0.80,0.82,0.16),m['chair'],0.11,rotation=sign*math.pi/2)
    add_cube('Спинка игрового кресла',(player_x+sign*0.42,y,1.10),(0.20,0.84,0.95),m['chair'],0.10,rotation=0)
    add_cube('Вставка спинки кресла',(player_x+sign*0.535,y,1.12),(0.025,0.48,0.62),accent,0.015,rotation=0)
    # Player is a joined, low-poly humanoid mesh, not a sphere placeholder.
    shirt = m['shirt_blue'] if sign < 0 else m['shirt_red']
    proto = bpy.data.objects.get('Прототип игрока | '+('Radiant' if sign < 0 else 'Dire'))
    if proto is None:
        proto = create_humanoid('Прототип игрока | '+('Radiant' if sign < 0 else 'Dire'), m, shirt, m['pants'], m['skin'], m['hair'], include_seat=False)
        proto.location = (0,0,-200)
    human = proto.copy()
    human.data = proto.data.copy()
    human.name = 'Игрок за компьютером %d | %s'%(index, 'Radiant' if sign < 0 else 'Dire')
    bpy.context.collection.objects.link(human)
    human.location = (player_x,y,0.03)
    human.rotation_euler[2] = sign*math.pi/2
    human.scale=(.95,.95,.95)
    human.hide_render = False
    # Headset arch and ear cups make the player silhouette unmistakable.
    add_curve('Дуга игровой гарнитуры',[(player_x,y-.13,1.61),(player_x,y-.13,1.73),(player_x,y,1.82),(player_x,y+.13,1.73),(player_x,y+.13,1.61)],0.025,m['black'])
    for side in (-1,1):
        add_sphere('Наушник гарнитуры',(player_x,y+side*.13,1.61),(.08,.045,.085),m['black'],12,8)


def create_humanoid(name, m, shirt, pants, skin, hair, include_seat=False):
    parts = []
    # Body core and head.
    parts.append(add_sphere('Торс', (0,0,1.14), (0.23,0.15,0.30), shirt, 16, 12))
    parts.append(add_sphere('Таз', (0,-0.05,0.82), (0.21,0.17,0.16), pants, 14, 10))
    parts.append(add_limb('Шея',(0,0,1.39),(0,0,1.53),0.075,skin))
    parts.append(add_sphere('Голова',(0,0.025,1.68),(0.115,0.125,0.155),skin,16,12))
    parts.append(add_sphere('Волосы',(0,0.02,1.80),(0.119,0.13,0.065),hair,14,10))
    # Face on local +Y side.
    for sx in (-1,1):
        parts.append(add_sphere('Глаз',(sx*0.043,0.143,1.70),(0.014,0.009,0.012),m['eyes'],10,8))
    parts.append(add_cube('Рот',(0,0.151,1.615),(0.065,0.012,0.014),m['eyes']))
    parts.append(add_sphere('Нос',(0,.151,1.66),(.027,.035,.035),skin,12,8))
    for sx in (-1,1): parts.append(add_sphere('Ухо',(sx*.115,.025,1.67),(.027,.035,.055),skin,12,8))
    # Arms: shoulder, upper arm, forearm, hand. Hands are held forward at keyboard height.
    for sx in (-1,1):
        shoulder=(sx*0.235,0.00,1.34)
        elbow=(sx*0.235,0.32,1.29)
        wrist=(sx*0.205,0.60,1.22)
        parts.append(add_sphere('Плечевой сустав',shoulder,(0.095,0.095,0.10),shirt,12,8))
        parts.append(add_limb('Плечо',shoulder,elbow,0.082,shirt))
        parts.append(add_sphere('Локоть',elbow,(0.078,0.078,0.078),shirt,12,8))
        parts.append(add_limb('Предплечье',elbow,wrist,0.068,shirt))
        parts.append(add_sphere('Кисть',wrist,(0.075,0.09,0.055),skin,12,8))
    # Bent legs and shoes form a recognisable seated pose.
    for sx in (-1,1):
        hip=(sx*0.15,-0.06,0.79)
        knee=(sx*0.15,0.41,0.64)
        ankle=(sx*0.15,0.19,0.18)
        parts.append(add_limb('Бедро',hip,knee,0.125,pants))
        parts.append(add_sphere('Колено',knee,(0.12,0.12,0.12),pants,12,8))
        parts.append(add_limb('Голень',knee,ankle,0.095,pants))
        parts.append(add_cube('Кроссовок',(sx*0.15,0.34,0.105),(0.18,0.32,0.13),m['shoe'],0.035))
    if include_seat:
        parts.append(add_cube('Сиденье зрительского кресла',(0,-0.25,0.62),(0.58,0.50,0.13),m['audience_seat'],0.04))
        parts.append(add_cube('Спинка зрительского кресла',(0,-0.49,0.94),(0.58,0.14,0.78),m['audience_seat'],0.04))
        parts.append(add_limb('Опора кресла',(0,-0.25,0.18),(0,-0.25,0.55),0.045,m['metal']))
    bpy.ops.object.select_all(action='DESELECT')
    for p in parts:
        p.select_set(True)
    bpy.context.view_layer.objects.active = parts[0]
    bpy.ops.object.join()
    body = bpy.context.object
    body.name = name
    bpy.context.scene.cursor.location = (0,0,0)
    bpy.ops.object.origin_set(type='ORIGIN_CURSOR')
    body.location = (0,0,-200)
    body.rotation_euler = (0,0,0)
    body.scale = (1,1,1)
    return body


def build_player_rooms(m):
    for sign in (-1,1):
        for i, y in enumerate((-5.2,-2.6,0.0,2.6,5.2), start=1):
            build_workstation(m, sign, y, i)
    # A subtle central aisle ties the two rooms to the circular stage.
    add_cube('Центральный проход между командами',(0,0,0.27),(2.0,14.7,0.20),m['walkway'],0.08)
    for y in (-6.6,-4.0,-1.3,1.3,4.0,6.6):
        add_cube('Световой маркер прохода',(0,y,0.40),(1.35,0.075,0.035),m['gold'],0.018)


def build_material_details(m):
    # Outer concrete fascia, seating-color bands, LED signage and floor panels.
    for i in range(48):
        t = 2*math.pi*i/48
        x,y = 28.5*math.cos(t),20.9*math.sin(t)
        add_cube('Сектор внешнего кольца',(x,y,1.55),(1.4,0.32,0.28),m['seat'],0.045,rotation=t+math.pi/2)
    for x, ma in ((-15,m['cyan']),(15,m['red'])):
        add_cube('Световая колонна арены',(x,8.6,6.2),(0.18,0.18,8.0),ma,0.035)
    add_cylinder('Медальон центра сцены',(0,0,1.43),1.15,0.06,m['gold'],96)
    for r in (0.42,0.66,0.90):
        pts=[(r*math.cos(2*math.pi*i/96),r*math.sin(2*math.pi*i/96),1.48) for i in range(96)]
        add_curve('Знак центральной сцены',pts,0.025,m['cyan'],True)
    add_text('Название на сцене','THE INTERNATIONAL',(0,-1.6,1.50),0.42,m['gold'],rotation=(0,0,0))


def add_geometry_nodes_crowd(m, emitter):
    # Four seated, complete low-poly human meshes form a small variation library.
    crowd_collection = bpy.data.collections.new('GN | библиотека людей')
    bpy.context.scene.collection.children.link(crowd_collection)
    clothes = [m['person_blue'],m['person_red'],m['person_orange'],m['person_light'],m['person_gold'],m['person_green'],m['person_purple'],m['person_white']]
    for idx, shirt in enumerate(clothes):
        human = create_humanoid('GN | зритель %d'%idx, m, shirt, m['pants'], m['skin'], m['hair'], include_seat=False)
        # Seat-specific pose: lower hips to cushion, hands rest on thighs.
        for v in human.data.vertices:
            if v.co.z>.55: v.co.z=.55+(v.co.z-.55)*.76
            if v.co.y>.25 and v.co.z>.85: v.co.y=.25+(v.co.y-.25)*.35; v.co.z-=.16
        human.location = (0,0,-200-idx*3)
        for old in list(human.users_collection):
            old.objects.unlink(human)
        crowd_collection.objects.link(human)
    # Geometry Nodes: distribute points over the seating bands, orient each person inward,
    # choose a random clothing prototype and instance it. Original surface is not output.
    ng = bpy.data.node_groups.new('GN | Живые зрители стадиона','GeometryNodeTree')
    ng.interface.new_socket(name='Geometry',in_out='INPUT',socket_type='NodeSocketGeometry')
    ng.interface.new_socket(name='Geometry',in_out='OUTPUT',socket_type='NodeSocketGeometry')
    nodes, links = ng.nodes, ng.links
    group_in = nodes.new('NodeGroupInput')
    group_out = nodes.new('NodeGroupOutput')
    distribute = nodes.new('GeometryNodeMeshToPoints')
    distribute.mode = 'VERTICES'
    pos = nodes.new('GeometryNodeInputPosition')
    separate = nodes.new('ShaderNodeSeparateXYZ')
    combine = nodes.new('ShaderNodeCombineXYZ')
    combine.inputs['Z'].default_value = 0.0
    inward = nodes.new('ShaderNodeVectorMath')
    inward.operation = 'SCALE'
    inward.inputs['Scale'].default_value = -1.0
    align = nodes.new('FunctionNodeAlignEulerToVector')
    align.axis = 'Y'
    collection_info = nodes.new('GeometryNodeCollectionInfo')
    collection_info.inputs['Collection'].default_value = crowd_collection
    if hasattr(collection_info, 'separate_children'):
        collection_info.separate_children = True
    if hasattr(collection_info, 'reset_children'):
        collection_info.reset_children = True
    collection_info.inputs['Separate Children'].default_value = True
    collection_info.inputs['Reset Children'].default_value = True
    instance = nodes.new('GeometryNodeInstanceOnPoints')
    if instance.inputs.get('Pick Instance'):
        instance.inputs['Pick Instance'].default_value = True
    instance.inputs['Scale'].default_value = (0.82,0.82,0.82)
    random_index = nodes.new('FunctionNodeRandomValue')
    random_index.data_type = 'INT'
    next(x for x in random_index.inputs if x.name=='Min' and x.enabled and x.type=='INT').default_value = 0
    next(x for x in random_index.inputs if x.name=='Max' and x.enabled and x.type=='INT').default_value = 7
    links.new(group_in.outputs['Geometry'], distribute.inputs['Mesh'])
    links.new(distribute.outputs['Points'], instance.inputs['Points'])
    links.new(collection_info.outputs.get('Instances') or collection_info.outputs[0], instance.inputs['Instance'])
    links.new(next(x for x in random_index.outputs if x.enabled and x.type=='INT'), instance.inputs['Instance Index'])
    links.new(pos.outputs['Position'], separate.inputs['Vector'])
    links.new(separate.outputs['X'], combine.inputs['X'])
    links.new(separate.outputs['Y'], combine.inputs['Y'])
    links.new(combine.outputs['Vector'], inward.inputs[0])
    links.new(inward.outputs['Vector'], align.inputs['Vector'])
    links.new(align.outputs['Rotation'], instance.inputs['Rotation'])
    links.new(instance.outputs['Instances'], group_out.inputs['Geometry'])
    scale_random=nodes.new('FunctionNodeRandomValue'); scale_random.data_type='FLOAT'
    next(x for x in scale_random.inputs if x.name=='Min' and x.enabled and x.type=='VALUE').default_value=.93
    next(x for x in scale_random.inputs if x.name=='Max' and x.enabled and x.type=='VALUE').default_value=1.02
    links.new(next(x for x in scale_random.outputs if x.enabled and x.type=='VALUE'),instance.inputs['Scale'])
    for i,node in enumerate(nodes):
        node.location = ((i%5)*220, -(i//5)*260)
    mod = emitter.modifiers.new('Geometry Nodes | зрительские места','NODES')
    mod.node_group = ng
    # Keep the host surface out of the render; the modifier outputs only audience instances.
    emitter.hide_render = False
    emitter.hide_viewport = False
    print('[Arena] Crowd seats:',len(emitter.data.vertices))


def add_environment(m):
    add_cube('Пол под ареной',(0,0,-0.78),(190,150,0.45),m['floor'],0.1)
    add_cylinder('Внешнее основание стадиона',(0,0,-0.28),83.0,0.75,m['black'],256)
    for i in range(48):
        t=2*math.pi*i/48
        x,y=80.0*math.cos(t),59.0*math.sin(t)
        add_cube('Наружная колонна оболочки',(x,y,19.0),(0.72,0.72,38.0),m['metal'],0.10)
    # Entry portals and illuminated vomitories around the outer concourse.
    for i in range(16):
        t=2*math.pi*i/16
        x,y=70.0*math.cos(t),51.5*math.sin(t)
        portal=add_cube('Входной портал',(x,y,5.2),(6.0,0.85,9.0),m['black'],0.18,rotation=t+math.pi/2)
        add_cube('Подсветка входного портала',(x,y-0.48,9.6),(5.2,0.08,0.15),m['cyan'],0.025,rotation=t+math.pi/2)


def add_lights_and_camera(m, animate=False):
    world = bpy.data.worlds.new('Ночная атмосфера арены') if not bpy.data.worlds else bpy.data.worlds[0]
    world.use_nodes = True
    world.node_tree.nodes['Background'].inputs['Color'].default_value = (0.004,0.006,0.014,1)
    world.node_tree.nodes['Background'].inputs['Strength'].default_value = 0.28
    bpy.context.scene.world = world
    def area(name, loc, target, power, color, size):
        data=bpy.data.lights.new(name,'AREA')
        data.energy=power
        data.color=color
        data.shape='DISK'
        data.size=size
        ob=bpy.data.objects.new(name,data)
        bpy.context.collection.objects.link(ob)
        ob.location=loc
        ob.rotation_euler=(Vector(target)-ob.location).to_track_quat('-Z','Y').to_euler()
    for sign in (-1,1):
        area('Внутренний свет кабины',(sign*16.5,5,4.0),(sign*16.5,5,1.2),1800,(.72,.84,1),3)
    area('Ключевой свет над сценой',(0,-8,34),(0,0,1),95000,(0.72,0.84,1.0),18)
    area('Тёплый свет зрительских трибун',(0,0,42),(0,0,8),180000,(1.0,0.43,0.16),42)
    area('Контровой свет справа',(48,22,34),(0,0,9),16000,(0.18,0.42,1.0),22)
    area('Контровой свет слева',(-48,22,34),(0,0,9),16000,(1.0,0.18,0.10),22)
    for i in range(32):
        t=2*math.pi*i/32
        loc=(64*math.cos(t),47*math.sin(t),35.0)
        data=bpy.data.lights.new('Прожектор трибун %02d'%i,'SPOT')
        data.energy=24000
        data.color=(0.68,0.80,1.0) if i%2==0 else (1.0,0.38,0.16)
        data.spot_size=math.radians(62)
        data.spot_blend=0.62
        ob=bpy.data.objects.new(data.name,data)
        bpy.context.collection.objects.link(ob)
        ob.location=loc
        ob.rotation_euler=(Vector((42*math.cos(t),31*math.sin(t),12.0))-ob.location).to_track_quat('-Z','Y').to_euler()
    # Long-lens elevated establishing shot: the complete crowd bowl fills the frame.
    cam_data=bpy.data.cameras.new('Камера | кинематографичный общий план')
    cam=bpy.data.objects.new('Камера | кинематографичный общий план',cam_data)
    bpy.context.collection.objects.link(cam)
    cam.location=(0,-57,16)
    target=Vector((0,5,9.0))
    cam.rotation_euler=(target-cam.location).to_track_quat('-Z','Y').to_euler()
    cam_data.lens=22
    bpy.context.scene.camera=cam
    # Detail camera for the central stage, players and PC setups.
    cam2_data=bpy.data.cameras.new('Камера | сцена и игровые места')
    cam2=bpy.data.objects.new('Камера | сцена и игровые места',cam2_data)
    bpy.context.collection.objects.link(cam2)
    cam2.location=(31,-26,9)
    target2=Vector((0,0,2.0))
    cam2.rotation_euler=(target2-cam2.location).to_track_quat('-Z','Y').to_euler()
    cam2_data.lens=29
    for name,loc,target,lens in [('Камера | игроки',(-12,-5,3.0),(-16,5,1.8),35),('Камера | кресла',(8,-40,5),(2,-37,2),40),('Камера | вход',(79, -8,12),(74,0,9),28)]:
        d=bpy.data.cameras.new(name); o=bpy.data.objects.new(name,d); bpy.context.collection.objects.link(o); o.location=loc; o.rotation_euler=(Vector(target)-o.location).to_track_quat('-Z','Y').to_euler(); d.lens=lens
    if animate:
        scene=bpy.context.scene
        scene.frame_start=1
        scene.frame_end=240
        for frame, loc in ((1,(0,-57,16)),(80,(18,-54,19)),(160,(23,-43,16)),(240,(12,-29,10))):
            cam.location=loc
            cam.rotation_euler=(target-cam.location).to_track_quat('-Z','Y').to_euler()
            cam.keyframe_insert(data_path='location',frame=frame)
            cam.keyframe_insert(data_path='rotation_euler',frame=frame)
        scene.render.fps=30

def add_stage_effects(m):
    # Decorative moving glints and a few small beams around the central platform.
    random.seed(41)
    for i in range(42):
        x=random.uniform(-4.8,4.8)
        y=random.uniform(-4.8,4.8)
        if x*x+y*y > 25:
            continue
        z=random.uniform(1.7,3.7)
        r=random.uniform(0.025,0.055)
        ob=add_sphere('Световая искра %02d'%i,(x,y,z),(r,r,r),m['gold'],8,6)
        ob.keyframe_insert(data_path='location',frame=1)
        ob.location.z += random.uniform(0.25,0.9)
        ob.keyframe_insert(data_path='location',frame=40)



def upgrades(m, emitter, stage):
    # Array modifier for a row of decorative stage edge lights.
    ob=add_cube('Светильник | Array',(-4,-17,.3),(.22,.16,.12),m['gold'],.02)
    ar=ob.modifiers.new('Повтор светильников','ARRAY'); ar.count=9; ar.use_relative_offset=False; ar.use_constant_offset=True; ar.constant_offset_displace=(1,0,0)
    if stage>=2:
        bpy.ops.surface.primitive_nurbs_surface_surface_add(location=(0,12,8)); ob=bpy.context.object; ob.name='NURBS | навес технической зоны'; ob.scale=(3,2,.4); ob.data.materials.append(m['metal'])
        path=add_curve('Безье | маршрут камеры',[(0,-57,16),(18,-54,19),(23,-43,16),(12,-29,10)],0,None); path.hide_render=True
    if stage>=3:
        for key in ('concrete','floor','desk'):
            mat=m[key]; nt=mat.node_tree; p=nt.nodes.get('Principled BSDF'); noise=nt.nodes.new('ShaderNodeTexNoise'); noise.inputs['Scale'].default_value=38; bump=nt.nodes.new('ShaderNodeBump'); bump.inputs['Strength'].default_value=.22; bump.inputs['Distance'].default_value=.045; nt.links.new(noise.outputs['Fac'],bump.inputs['Height']); nt.links.new(bump.outputs['Normal'],p.inputs['Normal']); noise.location=(-550,0); bump.location=(-250,0)
        wood=make_mat('Дерево | процедурный шпон',(.19,.07,.025),rough=.48); nt=wood.node_tree; wave=nt.nodes.new('ShaderNodeTexWave'); wave.inputs['Scale'].default_value=7; wave.inputs['Distortion'].default_value=8; ramp=nt.nodes.new('ShaderNodeValToRGB'); ramp.color_ramp.elements[0].color=(.035,.012,.004,1); ramp.color_ramp.elements[1].color=(.35,.14,.035,1); nt.links.new(wave.outputs['Color'],ramp.inputs[0]); nt.links.new(ramp.outputs[0],nt.nodes.get('Principled BSDF').inputs['Base Color']); add_cube('Деревянная панель подиума',(0,-7,1.1),(5,.2,.4),wood,.03)
        # Procedural abstract broadcast graphic, not a copied game screenshot.
        nt=m['screen'].node_tree; noise=nt.nodes.new('ShaderNodeTexNoise'); noise.inputs['Scale'].default_value=9; ramp=nt.nodes.new('ShaderNodeValToRGB'); ramp.color_ramp.elements[0].color=(.005,.015,.05,1); ramp.color_ramp.elements[1].color=(.08,.65,.85,1); nt.links.new(noise.outputs['Fac'],ramp.inputs[0]); nt.links.new(ramp.outputs[0],nt.nodes.get('Principled BSDF').inputs['Emission Color'])
    if stage<3:
        for mat in m.values():
            mat.diffuse_color=(.55,.55,.55,1)
            p=mat.node_tree.nodes.get('Principled BSDF'); p.inputs['Base Color'].default_value=(.55,.55,.55,1); p.inputs['Emission Strength'].default_value=0; p.inputs['Alpha'].default_value=1


def build(stage=6, final=True):
    clear_scene()
    m = {
      'concrete':make_mat('Бетон | тёмно-серый',(0.13,0.16,0.21),rough=0.86),
      'metal':make_mat('Сталь | фермы и каркас',(0.075,0.10,0.15),metallic=0.82,rough=0.28),
      'black':make_mat('Чёрный композит',(0.008,0.012,0.022),metallic=0.42,rough=0.3),
      'stage':make_mat('Сцена | графит',(0.025,0.038,0.062),metallic=0.55,rough=0.28),
      'floor':make_mat('Пол арены',(0.018,0.023,0.035),rough=0.92),
      'booth_floor':make_mat('Пол игровых комнат',(0.035,0.05,0.072),metallic=0.24,rough=0.35),
      'desk':make_mat('Столешница | чёрный матовый',(0.018,0.024,0.036),metallic=0.22,rough=0.32),
      'chair':make_mat('Кресло игрока | чёрная кожа',(0.025,0.032,0.045),rough=0.47),
      'seat':make_mat('Кресла трибун | бордовый',(0.18,0.018,0.035),rough=0.72),
      'audience_seat':make_mat('Сиденья зрителей | тёмный текстиль',(0.07,0.085,0.12),rough=0.88),
      'amber':make_mat('LED | янтарный',(0.95,0.22,0.025),emission=(1.0,0.12,0.01),strength=3.5),
      'gold':make_mat('Золото | свет',(1.0,0.39,0.075),metallic=0.28,emission=(1.0,0.22,0.02),strength=4.0),
      'cyan':make_mat('Неоновый голубой',(0.012,0.38,0.78),emission=(0.01,0.25,1.0),strength=3.5),
      'red':make_mat('Неоновый красный',(0.7,0.018,0.028),emission=(1.0,0.012,0.018),strength=3.3),
      'screen':make_mat('LED экран | глубокий синий',(0.006,0.02,0.055),emission=(0.015,0.10,0.26),strength=1.8),
      'screen_glow':make_mat('Изображение монитора',(0.012,0.055,0.11),emission=(0.02,0.22,0.55),strength=2.0),
      'ui':make_mat('UI мониторов',(0.05,0.42,0.65),emission=(0.03,0.30,0.75),strength=1.6),
      'key':make_mat('Клавиши',(0.11,0.14,0.20),rough=0.65),
      'pc_case':make_mat('Системный блок | металл',(0.018,0.025,0.038),metallic=0.45,rough=0.34),
      'pc_glass':make_mat('Стекло корпуса ПК',(0.025,0.10,0.15),metallic=0.2,rough=0.16,transmission=0.55,alpha=0.48),
      'glass':make_mat('Стекло игровых комнат',(0.035,0.13,0.19),metallic=0.10,rough=0.12,transmission=0.72,alpha=0.12),
      'walkway':make_mat('Центральный проход',(0.03,0.04,0.06),metallic=0.2,rough=0.4),
      'shirt_blue':make_mat('Форма игроков | синяя',(0.015,0.16,0.48),rough=0.82),
      'shirt_red':make_mat('Форма игроков | красная',(0.52,0.025,0.035),rough=0.82),
      'person_blue':make_mat('Зрители | синие футболки',(0.025,0.16,0.35),rough=0.9),
      'person_red':make_mat('Зрители | красные футболки',(0.42,0.035,0.05),rough=0.9),
      'person_orange':make_mat('Зрители | оранжевые футболки',(0.58,0.18,0.035),rough=0.9),
      'person_light':make_mat('Зрители | светлые футболки',(0.32,0.37,0.44),rough=0.9),
      'person_gold':make_mat('Зрители | золотистые футболки',(0.58,0.31,0.045),rough=0.9),
      'person_green':make_mat('Зрители | зелёные футболки',(0.025,0.28,0.12),rough=0.9),
      'person_purple':make_mat('Зрители | фиолетовые футболки',(0.24,0.055,0.34),rough=0.9),
      'person_white':make_mat('Зрители | белые футболки',(0.56,0.58,0.60),rough=0.9),
      'pants':make_mat('Одежда | тёмные брюки',(0.025,0.034,0.052),rough=0.9),
      'skin':make_mat('Кожа персонажей',(0.48,0.29,0.20),rough=0.92),
      'hair':make_mat('Волосы',(0.018,0.014,0.013),rough=0.95),
      'eyes':make_mat('Глаза и детали лица',(0.008,0.009,0.012),rough=0.6),
      'shoe':make_mat('Обувь',(0.012,0.016,0.025),rough=0.85),
    }
    emitter = stadium_bowl(m)
    if stage >= 1:
        build_roof_and_screen(m)
        for sign in (-1,1):
            before=set(bpy.data.objects)
            build_player_booth_shell(m,sign)
            for i,y in enumerate((-5.2,-2.6,0,2.6,5.2),1): build_workstation(m,sign,y,i)
            for ob in set(bpy.data.objects)-before:
                if ob.location.z>-100: ob.location.x+=sign*8; ob.location.y+=5; ob.location.z+=.35
    upgrades(m, emitter, stage)
    if stage >= 4:
        add_lights_and_camera(m, animate=(stage>=5))
    else:
        # A basic camera is useful for screenshots even in the early modelling labs.
        cam_data=bpy.data.cameras.new('Камера | предварительный вид')
        cam=bpy.data.objects.new('Камера | предварительный вид',cam_data)
        bpy.context.collection.objects.link(cam)
        cam.location=(0,-57,16)
        target=Vector((0,5,9))
        cam.rotation_euler=(target-cam.location).to_track_quat('-Z','Y').to_euler()
        cam_data.lens=22
        bpy.context.scene.camera=cam
    if stage >= 6:
        add_geometry_nodes_crowd(m, emitter)
        add_stage_effects(m)
        source=add_cylinder('Эмиттер частиц | сценические искры',(0,0,1.52),2.8,.025,m['stage'],48)
        bpy.context.view_layer.objects.active=source
        try:
            bpy.ops.object.particle_system_add()
            ps=source.particle_systems[-1].settings
            ps.count=180; ps.frame_start=1; ps.frame_end=240; ps.lifetime=30; ps.normal_factor=1.5
            ps.effector_weights.gravity=.15
            spark=add_sphere('Прототип частицы',(0,0,-200),(.07,.07,.07),m['gold'],8,6)
            ps.render_type='OBJECT'; ps.instance_object=spark; ps.particle_size=.7
        except (AttributeError,RuntimeError):
            print('Legacy particles unavailable; animated glints remain')
    scene=bpy.context.scene
    set_compatible_engine(scene)
    scene.render.resolution_x=2560
    scene.render.resolution_y=1440
    scene.render.resolution_percentage=75
    scene.render.filepath='//Кинематографичная_арена_этап_%02d.png' % stage
    scene.render.image_settings.color_mode='RGBA'
    scene.render.resolution_percentage=100
    try:
        if 'AgX' in [item.name for item in bpy.types.ColorManagedViewSettings.bl_rna.properties['view_transform'].enum_items]:
            scene.view_settings.view_transform='AgX'
    except Exception:
        pass
    try:
        scene.render.engine = scene.render.engine
        if hasattr(scene, 'eevee'):
            scene.eevee.taa_render_samples = 64
    except Exception:
        pass
    if FINAL:
        scene.render.resolution_x=1920
        scene.render.resolution_y=1080
        scene.render.image_settings.file_format='PNG'
    if stage>=5:
        scene.render.fps=30
        scene.render.image_settings.file_format='FFMPEG'
        scene.render.ffmpeg.format='MPEG4'
        scene.render.ffmpeg.codec='H264'
        scene.render.filepath='//Arena_video.mp4'
    if FINAL:
        scene.render.image_settings.file_format='PNG'
        scene.render.filepath='//Arena_final.png'
    scene.frame_set(1)
    scene.render.resolution_percentage=60
    for screen in bpy.data.screens:
        for area in screen.areas:
            if area.type=='VIEW_3D':
                area.spaces.active.region_3d.view_perspective='CAMERA'
                area.spaces.active.overlay.show_overlays=False
                area.spaces.active.shading.type='SOLID' if stage<3 else 'MATERIAL' if stage==3 else 'SOLID'
                area.spaces.active.shading.color_type='MATERIAL' if stage>=3 else 'SINGLE'

    bpy.ops.object.select_all(action='DESELECT')
    focus=bpy.data.objects.get('Центральная сцена') or bpy.data.objects.get('Полигональный ярус трибун 01')
    if focus:
        focus.select_set(True)
        bpy.context.view_layer.objects.active=focus
    print('[Arena] COMPLETE | lab:',stage,'| objects:',len(scene.objects))


build(stage=STAGE, final=FINAL)
# Save manually with Ctrl+Shift+S; no existing project is overwritten.

