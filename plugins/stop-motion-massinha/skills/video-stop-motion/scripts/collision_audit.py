"""Auditoria geometrica de colisoes (BVH), orientacao de dialogo e apoio no Blender."""
import argparse
import json
import math
import sys
from pathlib import Path

import bpy
import bmesh
from mathutils import Euler, Vector
from mathutils.bvhtree import BVHTree

RIG_METRICS = {
    'forward_axis': (0.0, -1.0, 0.0),
    'height': 2.22,
    'torso_radius': 0.50,
    'head_radius': 0.46,
    'feet_half_w': 0.485,
    'arm_reach': 1.29,
    'min_sep_idle': 1.15,
    'min_sep_dialogue': 1.40,
    'min_sep_behind': 0.92,
    'min_sep_hug': 0.78,
    'min_wall_dist': 0.55,
}

_SCENARIO_SKIP_PREFIXES = (
    'piso', 'base_diorama', 'solo_externo', 'ceu_', 'nuvem_',
    'tapete_', 'luminaria_', 'faixa_', 'junta_', 'rodape_',
    'proxy_', 'dobradi',
)


def facing_vec(rot_z_deg):
    """Vetor frontal no mundo para rigs que olham para -Y em rot_z = 0."""
    rad = math.radians(float(rot_z_deg))
    return Vector((math.sin(rad), -math.cos(rad), 0.0))


def face_target_deg(char_xy, target_xy, blend_camera=0.0, cam_xy=None):
    """Retorna rot_z_deg para o personagem olhar para target_xy (com blend opcional p/ camera)."""
    dx = float(target_xy[0]) - float(char_xy[0])
    dy = float(target_xy[1]) - float(char_xy[1])
    v = Vector((dx, dy, 0.0))
    if v.length < 1e-6:
        v = Vector((0.0, -1.0, 0.0))
    else:
        v.normalize()
    if blend_camera > 0.0 and cam_xy is not None:
        cx = float(cam_xy[0]) - float(char_xy[0])
        cy = float(cam_xy[1]) - float(char_xy[1])
        vc = Vector((cx, cy, 0.0))
        if vc.length > 1e-6:
            vc.normalize()
            w = max(0.0, min(1.0, float(blend_camera)))
            blended = v * (1.0 - w) + vc * w
            if blended.length > 1e-6:
                v = blended.normalized()
    return math.degrees(math.atan2(v.x, -v.y))


def safe_pair_positions(center_xy, separation=1.45, axis_deg=0.0):
    """Gera posicoes XY separadas por >= separation ao longo do eixo escolhido."""
    sep = max(float(separation), RIG_METRICS['min_sep_idle'])
    rad = math.radians(float(axis_deg))
    dx = 0.5 * sep * math.cos(rad)
    dy = 0.5 * sep * math.sin(rad)
    cx, cy = float(center_xy[0]), float(center_xy[1])
    return (cx - dx, cy - dy), (cx + dx, cy + dy)


def enforce_min_separation(char_xy_map, min_dist=None, iterations=8):
    """Afasta pares de personagens cujo XY esteja abaixo de min_dist."""
    md = float(min_dist) if min_dist is not None else RIG_METRICS['min_sep_idle']
    pts = {k: [float(v[0]), float(v[1])] for k, v in char_xy_map.items()}
    names = list(pts.keys())
    for _ in range(iterations):
        moved = False
        for i in range(len(names)):
            for j in range(i + 1, len(names)):
                a, b = pts[names[i]], pts[names[j]]
                dx, dy = b[0] - a[0], b[1] - a[1]
                d = math.hypot(dx, dy)
                if d < md:
                    if d < 1e-6:
                        nx, ny = 1.0, 0.0
                    else:
                        nx, ny = dx / d, dy / d
                    push = 0.5 * (md - d + 0.01)
                    a[0] -= nx * push
                    a[1] -= ny * push
                    b[0] += nx * push
                    b[1] += ny * push
                    moved = True
        if not moved:
            break
    return {k: (v[0], v[1]) for k, v in pts.items()}


def waypoint_path(start_xy, end_xy, obstacles, u):
    """Interpola de start_xy ate end_xy contornando obstaculos (ox, oy, raio) sem atravessar."""
    u = max(0.0, min(1.0, float(u)))
    sx, sy = float(start_xy[0]), float(start_xy[1])
    ex, ey = float(end_xy[0]), float(end_xy[1])
    x = sx + (ex - sx) * u
    y = sy + (ey - sy) * u
    if u <= 0.0 or u >= 1.0 or not obstacles:
        return (x, y)

    seg_dx, seg_dy = ex - sx, ey - sy
    seg_len2 = seg_dx * seg_dx + seg_dy * seg_dy
    if seg_len2 < 1e-8:
        return (x, y)
    seg_len = math.sqrt(seg_len2)
    dir_x, dir_y = seg_dx / seg_len, seg_dy / seg_len
    perp_x, perp_y = -dir_y, dir_x

    for ox, oy, rad in obstacles:
        t = ((float(ox) - sx) * seg_dx + (float(oy) - sy) * seg_dy) / seg_len2
        t_clamped = max(0.0, min(1.0, t))
        cx = sx + seg_dx * t_clamped
        cy = sy + seg_dy * t_clamped
        off_x = cx - float(ox)
        off_y = cy - float(oy)
        dist = math.hypot(off_x, off_y)
        clearance = float(rad) + 0.15
        if 0.02 < t < 0.98 and dist < clearance:
            side = (off_x * perp_x + off_y * perp_y)
            sign = 1.0 if side >= 0.0 else -1.0
            span = 0.45
            t0 = max(0.0, t - span)
            t1 = min(1.0, t + span)
            if t0 < u < t1:
                w = math.sin(math.pi * (u - t0) / max(1e-5, t1 - t0))
                push = (clearance - dist) * w * sign
                x += perp_x * push
                y += perp_y * push
    return (x, y)


def collect_char_meshes(arm_obj):
    """Lista todas as malhas visiveis associadas a uma armadura."""
    meshes = []
    seen = set()
    for ob in bpy.data.objects:
        if ob.type != 'MESH' or ob.hide_render or ob.name in seen:
            continue
        is_child = (ob.parent == arm_obj)
        has_mod = any(m.type == 'ARMATURE' and m.object == arm_obj for m in ob.modifiers)
        if is_child or has_mod:
            meshes.append(ob)
            seen.add(ob.name)
    return meshes


def _eval_world_geom(obj, depsgraph):
    eo = obj.evaluated_get(depsgraph)
    me = eo.to_mesh()
    mw = eo.matrix_world
    verts = [mw @ v.co for v in me.vertices]
    polys = [tuple(p.vertices) for p in me.polygons]
    eo.to_mesh_clear()
    return verts, polys


def world_bvh(obj, depsgraph):
    """Constroi BVHTree em coordenadas de mundo para a malha avaliada."""
    verts, polys = _eval_world_geom(obj, depsgraph)
    if not verts or not polys:
        return None
    return BVHTree.FromPolygons(verts, polys)


def _merged_bvh(objs, depsgraph):
    all_verts = []
    all_polys = []
    for ob in objs:
        verts, polys = _eval_world_geom(ob, depsgraph)
        if not verts or not polys:
            continue
        base = len(all_verts)
        all_verts.extend(verts)
        for p in polys:
            all_polys.append(tuple(idx + base for idx in p))
    if not all_verts or not all_polys:
        return None, None, None
    xs = [v.x for v in all_verts]
    ys = [v.y for v in all_verts]
    zs = [v.z for v in all_verts]
    bmin = (min(xs), min(ys), min(zs))
    bmax = (max(xs), max(ys), max(zs))
    return BVHTree.FromPolygons(all_verts, all_polys), bmin, bmax


def _aabb_overlap(bmin_a, bmax_a, bmin_b, bmax_b, tol=0.0):
    return (
        bmax_a[0] + tol >= bmin_b[0] and bmax_b[0] + tol >= bmin_a[0]
        and bmax_a[1] + tol >= bmin_b[1] and bmax_b[1] + tol >= bmin_a[1]
        and bmax_a[2] + tol >= bmin_b[2] and bmax_b[2] + tol >= bmin_a[2]
    )


def _default_scenario_objs(scene, char_mesh_names, excluded_names):
    objs = []
    for ob in scene.objects:
        if ob.type != 'MESH' or ob.hide_render:
            continue
        if ob.name in char_mesh_names or ob.name in excluded_names:
            continue
        low = ob.name.lower()
        if any(low.startswith(pref) for pref in _SCENARIO_SKIP_PREFIXES):
            continue
        if ob.rigid_body is not None or max(ob.dimensions) >= 0.40:
            objs.append(ob)
    return objs


def audit_frame_collisions(
    scene,
    char_arms,
    scenario_objs=None,
    unheld_props=None,
    floor_z=0.08,
    dialogue_pairs=(),
    hug_pairs=(),
    sitting_chars=(),
    min_overlap_pairs=12,
):
    """Audita intersecoes personagem-personagem, chao, cenario, props e orientacao."""
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()

    arms = []
    for item in char_arms:
        ob = bpy.data.objects.get(item) if isinstance(item, str) else item
        if ob and ob.type == 'ARMATURE' and not ob.hide_render:
            arms.append(ob)

    char_data = {}
    char_mesh_names = set()
    for arm in arms:
        meshes = collect_char_meshes(arm)
        if not meshes:
            continue
        for m in meshes:
            char_mesh_names.add(m.name)
        bvh, bmin, bmax = _merged_bvh(meshes, dg)
        if bvh is not None:
            char_data[arm.name] = {
                'arm': arm,
                'bvh': bvh,
                'bmin': bmin,
                'bmax': bmax,
                'loc': arm.matrix_world.translation.copy(),
            }

    hug_set = set()
    for a, b in hug_pairs:
        na = a if isinstance(a, str) else a.name
        nb = b if isinstance(b, str) else b.name
        hug_set.add(frozenset((na, nb)))
    sitting_set = {c if isinstance(c, str) else c.name for c in sitting_chars}

    issues = []
    char_names = list(char_data.keys())

    # 1) Personagem x Personagem
    for i in range(len(char_names)):
        for j in range(i + 1, len(char_names)):
            na, nb = char_names[i], char_names[j]
            da, db = char_data[na], char_data[nb]
            is_hug = frozenset((na, nb)) in hug_set
            dist_xy = math.hypot(da['loc'].x - db['loc'].x, da['loc'].y - db['loc'].y)
            if is_hug:
                if dist_xy < RIG_METRICS['min_sep_hug'] - 0.06:
                    issues.append({
                        'type': 'char_vs_char_hug_too_close',
                        'chars': [na, nb],
                        'dist_xy': round(dist_xy, 3),
                        'min_expected': RIG_METRICS['min_sep_hug'],
                    })
                continue
            if dist_xy < RIG_METRICS['min_sep_behind']:
                issues.append({
                    'type': 'char_vs_char_too_close',
                    'chars': [na, nb],
                    'dist_xy': round(dist_xy, 3),
                    'min_expected': RIG_METRICS['min_sep_behind'],
                })
            if _aabb_overlap(da['bmin'], da['bmax'], db['bmin'], db['bmax']):
                ov = da['bvh'].overlap(db['bvh'])
                if len(ov) >= min_overlap_pairs:
                    issues.append({
                        'type': 'char_vs_char_overlap',
                        'chars': [na, nb],
                        'overlap_pairs': len(ov),
                        'dist_xy': round(dist_xy, 3),
                    })

    # 2) Personagem x Chao
    for name, d in char_data.items():
        min_z = d['bmin'][2]
        if min_z < floor_z - 0.015:
            issues.append({
                'type': 'char_sunk_floor',
                'char': name,
                'min_z': round(min_z, 4),
                'floor_z': floor_z,
            })
        elif name not in sitting_set and min_z > floor_z + 0.05:
            issues.append({
                'type': 'char_floating_floor',
                'char': name,
                'min_z': round(min_z, 4),
                'floor_z': floor_z,
            })

    # 3) Personagem x Cenario
    prop_names = set()
    prop_pairs = []
    if unheld_props:
        for item in unheld_props:
            pobj, sup_z = item
            po = bpy.data.objects.get(pobj) if isinstance(pobj, str) else pobj
            if po and not po.hide_render:
                prop_names.add(po.name)
                prop_pairs.append((po, float(sup_z)))

    sc_list = list(scenario_objs) if scenario_objs is not None else _default_scenario_objs(scene, char_mesh_names, prop_names)
    sc_bvhs = []
    for sob in sc_list:
        if sob.hide_render:
            continue
        sbvh, sbmin, sbmax = _merged_bvh([sob], dg)
        if sbvh is not None:
            sc_bvhs.append((sob.name, sbvh, sbmin, sbmax))

    for cname, cd in char_data.items():
        for sname, sbvh, sbmin, sbmax in sc_bvhs:
            if _aabb_overlap(cd['bmin'], cd['bmax'], sbmin, sbmax):
                ov = cd['bvh'].overlap(sbvh)
                if len(ov) >= min_overlap_pairs:
                    issues.append({
                        'type': 'char_vs_scenario',
                        'char': cname,
                        'scenario_obj': sname,
                        'overlap_pairs': len(ov),
                    })

    # 4) Apoio dos Props soltos
    for po, sup_z in prop_pairs:
        verts, _ = _eval_world_geom(po, dg)
        if not verts:
            continue
        min_z = min(v.z for v in verts)
        if min_z < sup_z - 0.015:
            issues.append({
                'type': 'prop_buried',
                'prop': po.name,
                'min_z': round(min_z, 4),
                'support_z': sup_z,
            })
        elif min_z > sup_z + 0.025:
            issues.append({
                'type': 'prop_floating',
                'prop': po.name,
                'min_z': round(min_z, 4),
                'support_z': sup_z,
            })

    # 5) Orientacao em dialogo
    for item_a, item_b in dialogue_pairs:
        aa = bpy.data.objects.get(item_a) if isinstance(item_a, str) else item_a
        ab = bpy.data.objects.get(item_b) if isinstance(item_b, str) else item_b
        if not aa or not ab or aa.hide_render or ab.hide_render:
            continue
        va = aa.matrix_world.translation
        vb = ab.matrix_world.translation
        dir_ab = Vector((vb.x - va.x, vb.y - va.y, 0.0))
        if dir_ab.length < 1e-5:
            continue
        dir_ab.normalize()
        fwd_a = facing_vec(math.degrees(aa.matrix_world.to_euler('XYZ').z))
        fwd_b = facing_vec(math.degrees(ab.matrix_world.to_euler('XYZ').z))
        dot_a = fwd_a.dot(dir_ab)
        dot_b = fwd_b.dot(-dir_ab)
        if dot_a <= 0.25 or dot_b <= 0.25:
            issues.append({
                'type': 'dialogue_facing',
                'chars': [aa.name, ab.name],
                'dot_a': round(dot_a, 3),
                'dot_b': round(dot_b, 3),
            })

    return {
        'passed': len(issues) == 0,
        'issues': issues,
        'stats': {
            'visible_chars': len(char_data),
            'scenario_objs_checked': len(sc_bvhs),
            'props_checked': len(prop_pairs),
            'dialogue_pairs_checked': len(dialogue_pairs),
        },
    }


def create_char_proxies(arm_obj, scene):
    """Cria proxies kinematic invisiveis para objetos fisicos baterem no personagem."""
    if scene.rigidbody_world is None:
        bpy.ops.rigidbody.world_add()
    specs = [
        ('Hips', (0.62, 0.45, 0.42), 'BOX'),
        ('Chest', (0.70, 0.48, 0.48), 'BOX'),
        ('Head', (0.65, 0.65, 0.65), 'SPHERE'),
        ('Hand.L', (0.24, 0.24, 0.24), 'SPHERE'),
        ('Hand.R', (0.24, 0.24, 0.24), 'SPHERE'),
    ]
    proxies = {}
    for bname, size, shape in specs:
        if bname not in arm_obj.pose.bones:
            continue
        pname = f'Proxy_{arm_obj.name}_{bname}'
        me = bpy.data.meshes.new(pname + '_Mesh')
        bm = bmesh.new()
        bmesh.ops.create_cube(bm, size=1.0)
        bmesh.ops.scale(bm, vec=size, verts=bm.verts)
        bm.to_mesh(me)
        bm.free()
        ob = bpy.data.objects.new(pname, me)
        scene.collection.objects.link(ob)
        ob.hide_render = True
        ob.display_type = 'WIRE'
        bpy.ops.object.select_all(action='DESELECT')
        ob.select_set(True)
        bpy.context.view_layer.objects.active = ob
        bpy.ops.rigidbody.object_add()
        if scene.rigidbody_world.collection and ob.name not in scene.rigidbody_world.collection.objects:
            scene.rigidbody_world.collection.objects.link(ob)
        r = ob.rigid_body
        r.type = 'PASSIVE'
        r.kinematic = True
        r.collision_shape = shape
        r.use_margin = False
        proxies[bname] = ob
    sync_char_proxies(proxies, arm_obj)
    return proxies


def sync_char_proxies(proxies, arm_obj):
    """Sincroniza os proxies kinematic com a pose atual dos ossos no frame."""
    bpy.context.view_layer.update()
    for bname, ob in proxies.items():
        pb = arm_obj.pose.bones.get(bname)
        if not pb:
            continue
        mw = arm_obj.matrix_world @ pb.matrix
        ob.location = mw.translation
        ob.rotation_mode = 'QUATERNION'
        ob.rotation_quaternion = mw.to_quaternion()


def _run_selftest(blend_path):
    bpy.ops.wm.open_mainfile(filepath=str(blend_path))
    s = bpy.context.scene
    for o in s.objects:
        if o.type == 'ARMATURE' or o.name.startswith(('Capacete', 'Prancheta', 'Balde', 'Marreta', 'Escada', 'Lanterna', 'Mochila')):
            o.hide_render = True

    arm_a = bpy.data.objects['Azul_Novato_Controles']
    arm_b = bpy.data.objects['Pedreiro_Controles']
    for arm in (arm_a, arm_b):
        arm.hide_render = False
        arm.rotation_mode = 'XYZ'
        if arm.animation_data:
            arm.animation_data.action = None
        for ch in collect_char_meshes(arm):
            ch.hide_render = False

    # Cria piso e 2 props simples
    def _mk_box(name, loc, size):
        me = bpy.data.meshes.new(name + '_M')
        bm = bmesh.new()
        bmesh.ops.create_cube(bm, size=1.0)
        bmesh.ops.scale(bm, vec=size, verts=bm.verts)
        bm.to_mesh(me)
        bm.free()
        ob = bpy.data.objects.new(name, me)
        ob.location = Vector(loc)
        s.collection.objects.link(ob)
        return ob

    _mk_box('Piso', (0, 0, 0.0), (10, 10, 0.16))
    prop_buried = _mk_box('Caixa_Enterrada', (0.0, 2.5, 0.10), (0.3, 0.3, 0.3))
    prop_float = _mk_box('Caixa_Flutuante', (0.8, 2.5, 0.40), (0.3, 0.3, 0.3))

    # Caso 1 (QUEBRADO): colados a 0.50 m, angulos invertidos (olhando pra fora!), prop enterrado + flutuando
    arm_a.location = Vector((-0.25, 0.0, 0.08))
    arm_a.rotation_euler = Euler((0, 0, math.radians(-45)), 'XYZ')
    arm_b.location = Vector((0.25, 0.0, 0.08))
    arm_b.rotation_euler = Euler((0, 0, math.radians(45)), 'XYZ')
    bad = audit_frame_collisions(
        s,
        [arm_a, arm_b],
        scenario_objs=[],
        unheld_props=[(prop_buried, 0.08), (prop_float, 0.08)],
        floor_z=0.08,
        dialogue_pairs=[(arm_a, arm_b)],
    )
    bad_types = {iss['type'] for iss in bad['issues']}
    assert not bad['passed'], 'Caso quebrado deveria falhar'
    for req in ('char_vs_char_too_close', 'char_vs_char_overlap', 'prop_buried', 'prop_floating', 'dialogue_facing'):
        assert req in bad_types, (f'Faltou detectar {req}', bad_types)

    # Caso 2 (CORRIGIDO): separados a 1.55 m, face_target_deg com blend_camera, props apoiados em Z=0.08
    (ax, ay), (bx, by) = safe_pair_positions((0.0, 0.0), separation=1.55)
    cam_xy = (0.0, -4.5)
    arm_a.location = Vector((ax, ay, 0.08))
    arm_a.rotation_euler = Euler((0, 0, math.radians(face_target_deg((ax, ay), (bx, by), 0.2, cam_xy))), 'XYZ')
    arm_b.location = Vector((bx, by, 0.08))
    arm_b.rotation_euler = Euler((0, 0, math.radians(face_target_deg((bx, by), (ax, ay), 0.2, cam_xy))), 'XYZ')
    prop_buried.location.z = 0.08 + 0.15 + 0.0005
    prop_float.location.z = 0.08 + 0.15 + 0.0005
    good = audit_frame_collisions(
        s,
        [arm_a, arm_b],
        scenario_objs=[],
        unheld_props=[(prop_buried, 0.08), (prop_float, 0.08)],
        floor_z=0.08,
        dialogue_pairs=[(arm_a, arm_b)],
    )
    assert good['passed'], ('Caso corrigido deveria passar', good)
    print(json.dumps({'selftest': True, 'bad_detected': sorted(bad_types), 'good': good}, ensure_ascii=False), flush=True)


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--selftest', action='store_true')
    parser.add_argument(
        '--blend',
        default=r'C:\Users\GabrielBoladao\.gemini\antigravity\scratch\manual_do_novato_otario\personagens\Novato_Elenco_Animacoes.blend',
    )
    a = parser.parse_args(sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:])
    if a.selftest:
        _run_selftest(a.blend)
