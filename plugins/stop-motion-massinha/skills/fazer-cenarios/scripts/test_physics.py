"""Smoke test real: queda, piso, dobradica de quina, composto, snap e bake."""
import argparse
import json
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import bpy
import bmesh
from mathutils import Vector
import clay_world as c
import physics as p

args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
parser = argparse.ArgumentParser()
parser.add_argument('--outdir', type=Path, required=True)
parser.add_argument('--render', action='store_true')
a = parser.parse_args(args)
a.outdir.mkdir(parents=True, exist_ok=True)

# 1) Mundo, piso, bola, porta com origem na quina e atuadores
c.reset('Teste real de fisica')
p.world(end=180)
floor = c.stage()
c.setup_scene()
floor_top = p.surface_top_z(floor)

ball = c.sphere('Bola de teste', (-1.5, 0.0, 2.0), (0.2, 0.2, 0.2))
p.active(ball, mass=0.8, shape='SPHERE')
ball['queda_intencional'] = True

column = c.box('Suporte da porta', (2.4, 2.0, floor_top + 1.0), (0.2, 0.3, 2.0), 'madeira')
p.passive(column)

# Porta construida com pivo na borda (padrao Portao_Folha): p.active centraliza a origem!
gate_mesh = bpy.data.meshes.new('Porta_Quina_Mesh')
bm = bmesh.new()
ret = bmesh.ops.create_cube(bm, size=1.0)
bmesh.ops.scale(bm, vec=(1.2, 0.1, 1.8), verts=ret['verts'])
bmesh.ops.translate(bm, vec=(-0.6, 0.0, 0.9), verts=ret['verts'])
bm.to_mesh(gate_mesh)
bm.free()
gate = bpy.data.objects.new('Porta de teste', gate_mesh)
gate.location = Vector((2.28, 2.0, floor_top + 0.02))
bpy.context.scene.collection.objects.link(gate)
gate.data.materials.append(c.material('verde'))
p.active(gate, mass=10.0, shape='BOX')
constraint = p.hinge(gate, column, (2.28, 2.0, floor_top + 0.92), min_angle=-5, max_angle=100)

# Cone convexo apoiado exatamente no piso via snap_to_surface (sem salto +3mm)
cone_mesh = bpy.data.meshes.new('Cone_Teste_Mesh')
bm = bmesh.new()
bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=20, radius1=0.2, radius2=0.06, depth=0.5)
bm.to_mesh(cone_mesh)
bm.free()
cone = bpy.data.objects.new('Cone apoiado', cone_mesh)
cone.location = Vector((-2.8, 0.8, 0.5))
bpy.context.scene.collection.objects.link(cone)
cone.data.materials.append(c.material('laranja'))
p.active(cone, mass=1.5, shape='CONVEX_HULL')
p.snap_to_surface(cone, floor_top)

# Cadeira composta via p.compound (visual separado + proxies WIRE ocultos)
chair_root = c.box('Cadeira composta', (0.2, -0.8, 0.48), (0.50, 0.48, 0.07), 'azul')
chair_parts = [
    c.box('Cadeira_Col_Assento', (0.2, -0.8, 0.48), (0.48, 0.46, 0.06), 'azul'),
    c.box('Cadeira_Col_Encosto', (0.2, -1.01, 0.76), (0.48, 0.07, 0.50), 'azul'),
    c.box('Cadeira_Col_Pe_FL', (0.0, -0.60, 0.25), (0.07, 0.07, 0.40), 'madeira'),
    c.box('Cadeira_Col_Pe_FR', (0.4, -0.60, 0.25), (0.07, 0.07, 0.40), 'madeira'),
    c.box('Cadeira_Col_Pe_BL', (0.0, -0.99, 0.25), (0.07, 0.07, 0.40), 'madeira'),
    c.box('Cadeira_Col_Pe_BR', (0.4, -0.99, 0.25), (0.07, 0.07, 0.40), 'madeira'),
]
p.compound(chair_root, chair_parts, mass=6.0)
p.snap_to_surface(chair_root, floor_top)
seat_top = p.surface_top_z(chair_parts[0])

# Bloco que cai no assento da cadeira para comprovar que nao atravessa
seat_box = c.box('Bloco no assento', (0.2, -0.8, seat_top + 0.5), (0.18, 0.18, 0.18), 'amarelo')
p.active(seat_box, mass=0.3, shape='BOX')
seat_box['queda_intencional'] = True

# Atuadores cinematicos (empurram a bola e abrem a porta apos frame 120)
pusher = c.box('Atuador de teste', (-2.4, 0.0, floor_top + 0.15), (0.25, 0.5, 0.3), 'azul')
p.passive(pusher, kinematic=True)
pusher.keyframe_insert(data_path='location', frame=1)
pusher.keyframe_insert(data_path='location', frame=120)
pusher.location.x = -0.3
pusher.keyframe_insert(data_path='location', frame=160)
pusher.location.x = -2.4

gate_pusher = c.box('Atuador porta', (1.65, 2.55, floor_top + 0.8), (0.25, 0.25, 0.4), 'aco')
p.passive(gate_pusher, kinematic=True)
gate_pusher.keyframe_insert(data_path='location', frame=1)
gate_pusher.keyframe_insert(data_path='location', frame=120)
gate_pusher.location.y = 1.35
gate_pusher.keyframe_insert(data_path='location', frame=165)

p.invalidate_cache()
ball_0 = p.evaluated_position(ball)
gate_0, gate_q0 = p.evaluated_transform(gate)
cone_0 = p.evaluated_position(cone)
chair_0, chair_q0 = p.evaluated_transform(chair_root)

p.step_to(90)
ball_90 = p.evaluated_position(ball)
gate_90, gate_q90 = p.evaluated_transform(gate)
cone_90 = p.evaluated_position(cone)
chair_90, chair_q90 = p.evaluated_transform(chair_root)
seat_box_90 = p.evaluated_position(seat_box)

assert ball_0.z - ball_90.z > 1.0, 'Gravidade nao moveu a bola'
assert abs(ball_90.z - (floor_top + 0.20)) < 0.025, ('Bola nao apoiou no piso', list(ball_90))
gate_rest_dp = (gate_90 - gate_0).length
gate_rest_drot = math.degrees(gate_q0.rotation_difference(gate_q90).angle)
assert gate_rest_dp < 0.02 and gate_rest_drot < 2.0, ('Porta de quina instavel em repouso', gate_rest_dp, gate_rest_drot)
cone_drift = abs(cone_90.z - cone_0.z)
assert cone_drift < 0.003, ('Cone snapado saltou/afundou', cone_drift)
chair_rest_dp = (chair_90 - chair_0).length
assert chair_rest_dp < 0.005, ('Cadeira composta derivou em repouso', chair_rest_dp)
assert abs(seat_box_90.z - (seat_top + 0.09)) < 0.015, ('Bloco atravessou assento da cadeira', seat_box_90.z, seat_top)
assert p.evaluated_position(floor).z == floor.location.z

p.step_to(120)
ball_120 = p.evaluated_position(ball)
assert (ball_120 - ball_90).length < 0.015, 'Objeto instavel em repouso'

p.step_to(180)
ball_pushed = p.evaluated_position(ball)
_, gate_q180 = p.evaluated_transform(gate)
gate_swing_deg = math.degrees(gate_q0.rotation_difference(gate_q180).angle)
assert ball_pushed.x - ball_120.x > 0.4, ('Colisao do empurrao nao moveu a bola', list(ball_pushed))
assert gate_swing_deg > 15.0, ('Dobradica nao abriu com o empurrao', gate_swing_deg)

# Salva o arquivo limpo no frame 1 (sem objetos temporarios extras) para validacao pelo verify_scene.py
p.invalidate_cache()
if a.render:
    c.save_and_preview(a.outdir / 'teste_fisica.blend', a.outdir / 'teste_fisica.png', percentage=20, samples=4)
else:
    bpy.ops.wm.save_as_mainfile(filepath=str((a.outdir / 'teste_fisica.blend').resolve()), compress=True)

# 2) Teste isolado de empurrao da cadeira composta + bake_shot_physics
c.reset('Teste composto e bake')
p.world(end=90)
fl2 = c.stage()
fl2_top = p.surface_top_z(fl2)
ch2 = c.box('Cadeira_Push', (0.0, 0.0, 0.48), (0.50, 0.48, 0.07), 'azul')
ch2_parts = [
    c.box('Ch2_Assento', (0.0, 0.0, 0.48), (0.48, 0.46, 0.06), 'azul'),
    c.box('Ch2_Encosto', (0.0, -0.21, 0.76), (0.48, 0.07, 0.50), 'azul'),
    c.box('Ch2_PeFL', (-0.20, 0.20, 0.25), (0.07, 0.07, 0.40), 'madeira'),
    c.box('Ch2_PeFR', (0.20, 0.20, 0.25), (0.07, 0.07, 0.40), 'madeira'),
    c.box('Ch2_PeBL', (-0.20, -0.19, 0.25), (0.07, 0.07, 0.40), 'madeira'),
    c.box('Ch2_PeBR', (0.20, -0.19, 0.25), (0.07, 0.07, 0.40), 'madeira'),
]
p.compound(ch2, ch2_parts, mass=6.0)
p.snap_to_surface(ch2, fl2_top)

ch_pusher = c.box('Empurrador_Cadeira', (-0.65, 0.0, fl2_top + 0.42), (0.25, 0.45, 0.45), 'vinho')
p.passive(ch_pusher, kinematic=True)
ch_pusher.keyframe_insert('location', frame=1)
ch_pusher.location.x = 0.45
ch_pusher.keyframe_insert('location', frame=50)

drop_box = c.box('Caixa_Bake', (1.5, 0.0, fl2_top + 1.2), (0.30, 0.30, 0.30), 'amarelo')
p.active(drop_box, mass=1.0, shape='BOX')

traj = p.bake_shot_physics([ch2, drop_box], 1, 60)
ch2_end = Vector(traj['Cadeira_Push']['60']['loc'])
box_end = Vector(traj['Caixa_Bake']['60']['loc'])
assert ch2_end.x > 0.35, ('Cadeira composta nao deslizou ao ser empurrada', list(ch2_end))
assert abs(box_end.z - (fl2_top + 0.15)) < 0.015, ('Caixa bakeada nao pousou no piso', list(box_end))

report = {
    'gravity': True,
    'floor_collision': True,
    'stable': True,
    'push_collision': True,
    'hinge': True,
    'hinge_rest_dp': round(gate_rest_dp, 4),
    'hinge_rest_drot_deg': round(gate_rest_drot, 2),
    'hinge_swing_deg': round(gate_swing_deg, 2),
    'snap_convex_rest': True,
    'snap_convex_drift': round(cone_drift, 5),
    'compound_rest': True,
    'compound_ball_support': True,
    'compound_push': True,
    'compound_push_dx': round(ch2_end.x, 3),
    'baked_drop': True,
    'baked_drop_z': round(box_end.z, 4),
    'saved_resolution': [1080, 1920],
}
(a.outdir / 'physics_report.json').write_text(json.dumps(report, indent=2), encoding='utf-8')
print(json.dumps(report), flush=True)
