import bpy
import math
import os

from mathutils import Vector

# =====================================
# CONFIGURACION GENERAL
# =====================================

bpy.ops.object.select_all(action='SELECT')
bpy.ops.object.delete(use_global=False)

scene = bpy.context.scene
scene.render.engine = 'BLENDER_EEVEE_NEXT'

scene.render.resolution_x = 720
scene.render.resolution_y = 1280
scene.render.resolution_percentage = 100
scene.render.fps = 24
scene.frame_start = 1
scene.frame_end = 912

scene.render.image_settings.file_format = 'FFMPEG'
scene.render.ffmpeg.format = 'MPEG4'
scene.render.ffmpeg.codec = 'H264'
scene.render.ffmpeg.constant_rate_factor = 'HIGH'
scene.render.filepath = '/tmp/video_sin_audio.mp4'

scene.world.color = (0.025, 0.035, 0.07)

# Calidad visual
scene.render.image_settings.color_mode = 'RGB'
scene.view_settings.view_transform = 'AgX'

# =====================================
# MATERIALES
# =====================================

def material(name, color, metallic=0, roughness=0.45, emission=0):
    mat = bpy.data.materials.new(name)
    mat.diffuse_color = (*color, 1)
    mat.use_nodes = True

    bs = mat.node_tree.nodes.get("Principled BSDF")
    bs.inputs["Base Color"].default_value = (*color, 1)
    bs.inputs["Metallic"].default_value = metallic
    bs.inputs["Roughness"].default_value = roughness

    if emission > 0:
        bs.inputs["Emission Color"].default_value = (*color, 1)
        bs.inputs["Emission Strength"].default_value = emission

    return mat

navy = material("Azul noche", (0.018, 0.035, 0.09))
wall = material("Pared azul", (0.055, 0.09, 0.17))
wood = material("Madera", (0.20, 0.075, 0.035))
gold = material("Dorado", (0.95, 0.48, 0.08), 0.65, 0.25)
white = material("Marfil", (0.92, 0.90, 0.80))
black = material("Negro", (0.008, 0.012, 0.025))
blue = material("Luz azul", (0.04, 0.35, 0.95), 0.2, 0.25, 1.5)
pink = material("Luz rosa", (0.95, 0.08, 0.32), 0.1, 0.3, 1.0)
skin = material("Piel estilizada", (0.55, 0.27, 0.16))
shirt = material("Ropa", (0.08, 0.20, 0.42))
pillow = material("Almohada", (0.72, 0.78, 0.88))

# =====================================
# OBJETOS
# =====================================

def cube(name, loc, scale, mat, bevel=0.08):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc)
    obj = bpy.context.object
    obj.name = name
    obj.dimensions = scale
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    obj.data.materials.append(mat)

    if bevel:
        mod = obj.modifiers.new("Bordes suaves", 'BEVEL')
        mod.width = bevel
        mod.segments = 3
        obj.modifiers.new("Normales", 'WEIGHTED_NORMAL')

    return obj

def sphere(name, loc, scale, mat):
    bpy.ops.mesh.primitive_uv_sphere_add(
        segments=48, ring_count=32, location=loc
    )
    obj = bpy.context.object
    obj.name = name
    obj.scale = scale
    obj.data.materials.append(mat)
    bpy.ops.object.shade_smooth()
    return obj

def cylinder(name, loc, radius, depth, mat, rotation=(0, 0, 0)):
    bpy.ops.mesh.primitive_cylinder_add(
        vertices=64,
        radius=radius,
        depth=depth,
        location=loc,
        rotation=rotation
    )
    obj = bpy.context.object
    obj.name = name
    obj.data.materials.append(mat)
    bevel = obj.modifiers.new("Bordes pulidos", 'BEVEL')
    bevel.width = 0.035
    bevel.segments = 3
    obj.modifiers.new("Normales", 'WEIGHTED_NORMAL')
    return obj

# =====================================
# HABITACION
# =====================================

cube("Piso", (0, 0, -0.15), (9, 9, 0.3), wood)
cube("Pared trasera", (0, 2.5, 3), (9, 0.25, 6), wall)
cube("Pared izquierda", (-4.5, 0, 3), (0.25, 5, 6), navy)

# Ventana
cube("Marco ventana", (2.7, 2.32, 3.3), (2.5, 0.18, 2.4), gold)
cube("Cristal ventana", (2.7, 2.20, 3.3), (2.25, 0.06, 2.15), blue)
cube("Divisor ventana vertical", (2.7, 2.08, 3.3), (0.07, 0.1, 2.2), white)
cube("Divisor ventana horizontal", (2.7, 2.08, 3.3), (2.2, 0.1, 0.07), white)

# Cama
cube("Base cama", (0, -0.2, 0.45), (3.4, 4.1, 0.55), wood)
cube("Colchon", (0, -0.2, 0.8), (3.3, 4.0, 0.35), white)
cube("Almohada", (0, 1.1, 1.05), (1.5, 0.8, 0.28), pillow)

# Personaje estilizado durmiendo
sphere("Cabeza personaje", (0, 1.0, 1.55), (0.52, 0.48, 0.48), skin)
sphere("Cabello", (0, 1.12, 1.83), (0.53, 0.48, 0.24), black)
cube("Cuerpo personaje", (0, -0.15, 1.25), (1.35, 2.2, 0.48), shirt)

# Ojos cerrados
cube("Ojo izquierdo", (-0.19, 0.54, 1.62), (0.15, 0.025, 0.025), black, 0.01)
cube("Ojo derecho", (0.19, 0.54, 1.62), (0.15, 0.025, 0.025), black, 0.01)

# =====================================
# RELOJ DESPERTADOR
# =====================================

clock_x = -1.6
clock_y = -1.6
clock_z = 2.0

cylinder(
    "Cuerpo reloj",
    (clock_x, clock_y, clock_z),
    0.82, 0.35, gold,
    (math.radians(90), 0, 0)
)

cylinder(
    "Esfera reloj",
    (clock_x, clock_y - 0.20, clock_z),
    0.70, 0.05, white,
    (math.radians(90), 0, 0)
)

# Agujas
hour = cube(
    "Aguja hora",
    (clock_x, clock_y - 0.25, clock_z + 0.12),
    (0.055, 0.035, 0.36),
    black, 0.02
)

minute = cube(
    "Aguja minutos",
    (clock_x + 0.15, clock_y - 0.28, clock_z),
    (0.32, 0.035, 0.05),
    black, 0.02
)

hour.keyframe_insert(data_path="rotation_euler", frame=1)
hour.rotation_euler[1] = math.radians(-35)
hour.keyframe_insert(data_path="rotation_euler", frame=912)

minute.keyframe_insert(data_path="rotation_euler", frame=1)
minute.rotation_euler[1] = math.radians(360)
minute.keyframe_insert(data_path="rotation_euler", frame=912)

# Campanas del reloj
sphere("Campana izquierda", (clock_x - 0.48, clock_y, 2.75), (0.25, 0.25, 0.17), gold)
sphere("Campana derecha", (clock_x + 0.48, clock_y, 2.75), (0.25, 0.25, 0.17), gold)

# =====================================
# LUCES CINEMATOGRAFICAS
# =====================================

def area_light(name, loc, power, color, size, target):
    bpy.ops.object.light_add(type='AREA', location=loc)
    light = bpy.context.object
    light.name = name
    light.data.energy = power
    light.data.color = color
    light.data.shape = 'DISK'
    light.data.size = size
    light.rotation_euler = (
        Vector(target) - light.location
    ).to_track_quat('-Z', 'Y').to_euler()
    return light

area_light("Luz principal", (1, -4, 6), 900, (0.65, 0.78, 1.0), 5, (0, 0, 1))
area_light("Luz calida", (-4, -1, 3), 650, (1.0, 0.45, 0.18), 3, (0, 0, 1))
area_light("Luz ventana", (3, 1, 4), 1000, (0.15, 0.35, 1.0), 3, (0, 0, 1))

# =====================================
# CAMARA ANIMADA
# =====================================

bpy.ops.object.camera_add(location=(0, -9, 4.1))
camera = bpy.context.object
scene.camera = camera
camera.data.lens = 48

def point_camera(obj, target):
    obj.rotation_euler = (
        Vector(target) - obj.location
    ).to_track_quat('-Z', 'Y').to_euler()

point_camera(camera, (0, 0, 1.5))

camera.location = (0, -9, 4.1)
point_camera(camera, (0, 0, 1.5))
camera.keyframe_insert(data_path="location", frame=1)
camera.keyframe_insert(data_path="rotation_euler", frame=1)

camera.location = (-1.0, -7.5, 3.2)
point_camera(camera, (-0.5, 0, 1.8))
camera.keyframe_insert(data_path="location", frame=456)
camera.keyframe_insert(data_path="rotation_euler", frame=456)

camera.location = (-2.3, -6.0, 2.8)
point_camera(camera, (-1.5, -1.5, 2.0))
camera.keyframe_insert(data_path="location", frame=912)
camera.keyframe_insert(data_path="rotation_euler", frame=912)

# Interpolacion suave
for obj in [camera, hour, minute]:
    if obj.animation_data and obj.animation_data.action:
        for fc in obj.animation_data.action.fcurves:
            for key in fc.keyframe_points:
                key.interpolation = 'BEZIER'

# =====================================
# EFECTOS Y RENDER
# =====================================

scene.render.image_settings.file_format = 'FFMPEG'
scene.render.film_transparent = False
scene.render.resolution_percentage = 100

scene.camera.data.dof.use_dof = True
scene.camera.data.dof.focus_object = hour
scene.camera.data.dof.aperture_fstop = 5.6

scene.render.filepath = '/tmp/video_sin_audio.mp4'

scene.frame_set(1)

print("INICIANDO RENDER CINEMATOGRAFICO...")
bpy.ops.render.render(animation=True)
print("RENDER TERMINADO")