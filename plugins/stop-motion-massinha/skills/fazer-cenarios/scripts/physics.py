"""Fisica nativa do Blender (Bullet). Configurar antes de animar/bakear os objetos."""
import math
import bpy
from mathutils import Quaternion, Vector

_PRIMITIVE_SHAPES = ('BOX', 'SPHERE', 'CYLINDER', 'CAPSULE', 'CONE')


def invalidate_cache():
    """Invalida o cache Bullet para forcar reavaliacao apos edicoes ou keyframes."""
    s = bpy.context.scene
    w = s.rigidbody_world
    if w and w.point_cache:
        fs = w.point_cache.frame_start
        w.point_cache.frame_start = fs + 1
        w.point_cache.frame_start = fs
        try:
            bpy.ops.ptcache.free_bake_all()
        except Exception:
            pass
    s.frame_set(s.frame_start)
    bpy.context.view_layer.update()


def world(end=180, fps=30, substeps=None, solver_iterations=25):
    """Inicializa o Rigid Body World em escala metrica (~240 Hz efetivo)."""
    s = bpy.context.scene
    s.unit_settings.system = 'METRIC'
    s.unit_settings.scale_length = 1.0
    s.gravity = (0.0, 0.0, -9.81)
    s.use_gravity = True
    if fps is not None:
        s.render.fps = int(fps)
        s.render.fps_base = 1.0
    if s.rigidbody_world is None:
        bpy.ops.rigidbody.world_add()
    w = s.rigidbody_world
    w.enabled = True
    w.substeps_per_frame = int(substeps) if substeps is not None else max(4, round(240 / max(1, s.render.fps)))
    w.solver_iterations = int(solver_iterations)
    w.point_cache.frame_start = 1
    w.point_cache.frame_end = int(end)
    s.frame_start = 1
    s.frame_end = int(end)
    invalidate_cache()
    return w


def origin_offset(ob):
    """Distancia entre a origem do objeto e o centro geometrico da bounding box."""
    bpy.context.view_layer.update()
    if not ob.bound_box:
        return 0.0
    center = sum((ob.matrix_world @ Vector(v) for v in ob.bound_box), Vector()) / 8.0
    return (center - ob.matrix_world.translation).length


def center_origin_bounds(ob):
    """Centraliza a origem no centro do bbox (preservando filhos), evitando colisor deslocado."""
    if ob.type != 'MESH':
        return ob
    if bpy.context.mode != 'OBJECT':
        bpy.ops.object.mode_set(mode='OBJECT')
    bpy.context.view_layer.objects.active = ob
    child_mats = [(ch, ch.matrix_world.copy()) for ch in ob.children]
    bpy.ops.object.select_all(action='DESELECT')
    ob.select_set(True)
    bpy.context.view_layer.objects.active = ob
    bpy.ops.object.origin_set(type='ORIGIN_GEOMETRY', center='BOUNDS')
    bpy.context.view_layer.update()
    for ch, wm in child_mats:
        ch.matrix_parent_inverse = ob.matrix_world.inverted()
        ch.matrix_world = wm
    bpy.context.view_layer.update()
    return ob


def _mesh_world_bounds_z(ob):
    """Retorna (min_z, max_z) em coordenadas de mundo incluindo filhos MESH."""
    bpy.context.view_layer.update()
    zs = []
    stack = [ob]
    while stack:
        cur = stack.pop()
        if cur.type == 'MESH' and cur.bound_box:
            for v in cur.bound_box:
                zs.append((cur.matrix_world @ Vector(v)).z)
        stack.extend(cur.children)
    if not zs:
        return ob.matrix_world.translation.z, ob.matrix_world.translation.z
    return min(zs), max(zs)


def surface_top_z(ob):
    """Retorna o topo em Z (em mundo) de uma superficie/suporte."""
    return _mesh_world_bounds_z(ob)[1]


def snap_to_surface(ob, support_z, gap=0.0005):
    """Apoia exatamente o objeto (e seus filhos) sobre support_z sem interpenetrar."""
    min_z, _ = _mesh_world_bounds_z(ob)
    dz = (float(support_z) + float(gap)) - min_z
    ob.location.z += dz
    bpy.context.view_layer.update()
    return ob


def _ensure_in_rb_collection(ob):
    w = bpy.context.scene.rigidbody_world
    if w and w.collection and ob.name not in w.collection.objects:
        w.collection.objects.link(ob)


def _body(
    ob,
    kind,
    shape,
    friction=0.72,
    restitution=0.04,
    linear_damping=0.20,
    angular_damping=0.30,
    margin=None,
    auto_center_origin=True,
):
    if ob.type != 'MESH':
        raise ValueError('Rigid body exige malha')
    if bpy.context.mode != 'OBJECT':
        bpy.ops.object.mode_set(mode='OBJECT')
    bpy.ops.object.select_all(action='DESELECT')
    ob.select_set(True)
    bpy.context.view_layer.objects.active = ob
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    if auto_center_origin and shape in _PRIMITIVE_SHAPES and origin_offset(ob) > 1e-4:
        center_origin_bounds(ob)
    if bpy.context.scene.rigidbody_world is None:
        world()
    if ob.rigid_body is None:
        bpy.ops.rigidbody.object_add()
    _ensure_in_rb_collection(ob)
    r = ob.rigid_body
    r.type = kind
    r.collision_shape = shape
    r.friction = float(friction)
    r.restitution = float(restitution)
    r.linear_damping = float(linear_damping)
    r.angular_damping = float(angular_damping)
    if margin is not None:
        r.use_margin = True
        r.collision_margin = float(margin)
    elif shape in ('CONVEX_HULL', 'MESH'):
        r.use_margin = True
        r.collision_margin = 0.001
    else:
        r.use_margin = False
        r.collision_margin = 0.0
    if shape in ('CONVEX_HULL', 'MESH'):
        has_bevel = any(m.type == 'BEVEL' for m in ob.modifiers)
        r.mesh_source = 'BASE' if has_bevel else 'FINAL'
    ob['papel_fisico'] = 'fixo' if kind == 'PASSIVE' else 'solto'
    return r


def passive(ob, shape='BOX', kinematic=False, **kw):
    """Configura corpo rigido PASSIVE (ou kinematic=True quando animado)."""
    r = _body(ob, 'PASSIVE', shape, **kw)
    r.kinematic = bool(kinematic)
    if kinematic:
        ob['papel_fisico'] = 'cinematico'
    return r


def active(ob, mass=1.0, shape='CONVEX_HULL', **kw):
    """Configura corpo rigido ACTIVE com parametros estaveis para massinha fosca."""
    if mass <= 0:
        raise ValueError('Massa deve ser positiva')
    r = _body(ob, 'ACTIVE', shape, **kw)
    r.mass = float(mass)
    r.use_deactivation = True
    r.deactivate_linear_velocity = 0.15
    r.deactivate_angular_velocity = 0.20
    r.use_start_deactivated = False
    return r


def compound(root, collider_parts, visual_parts=(), mass=6.0, hide_proxies=True, child_shape='BOX', **kw):
    """Monta conjunto movel COMPOUND com proxies de colisao ocultos e visual separado."""
    bpy.context.view_layer.update()
    active(root, mass=mass, shape='COMPOUND', auto_center_origin=False, **kw)
    part_mass = max(0.1, float(mass) / max(1, len(collider_parts)))
    for item in collider_parts:
        if isinstance(item, tuple):
            part, sh = item
        else:
            part, sh = item, child_shape
        active(part, mass=part_mass, shape=sh, **kw)
        bpy.context.view_layer.update()
        wm = part.matrix_world.copy()
        part.parent = root
        part.matrix_parent_inverse = root.matrix_world.inverted()
        part.matrix_world = wm
        if hide_proxies:
            part.hide_render = True
            part.display_type = 'WIRE'
            part.hide_viewport = False
    for vis in visual_parts:
        if vis.rigid_body is not None:
            bpy.ops.object.select_all(action='DESELECT')
            vis.select_set(True)
            bpy.context.view_layer.objects.active = vis
            bpy.ops.rigidbody.object_remove()
        bpy.context.view_layer.update()
        wm = vis.matrix_world.copy()
        vis.parent = root
        vis.matrix_parent_inverse = root.matrix_world.inverted()
        vis.matrix_world = wm
    invalidate_cache()
    return root


def hinge(door, support, pivot, min_angle=0, max_angle=100, axis='Z', disable_collisions=True):
    """Cria dobradica HINGE no eixo escolhido ('X', 'Y' ou 'Z') com limites em graus."""
    if door.rigid_body is None:
        raise ValueError('Porta precisa de rigid body ativo')
    if support.rigid_body is None:
        raise ValueError('Suporte precisa de rigid body')
    if door.rigid_body.type != 'ACTIVE':
        raise ValueError('Porta deve ser ativa')
    if bpy.context.mode != 'OBJECT':
        bpy.ops.object.mode_set(mode='OBJECT')
    rot_map = {
        'Z': (0.0, 0.0, 0.0),
        'X': (0.0, math.pi / 2.0, 0.0),
        'Y': (-math.pi / 2.0, 0.0, 0.0),
    }
    ax_key = str(axis).upper()
    if ax_key not in rot_map:
        raise ValueError("Eixo da dobradica deve ser 'X', 'Y' ou 'Z'")
    bpy.ops.object.empty_add(type='PLAIN_AXES', location=pivot, rotation=rot_map[ax_key])
    o = bpy.context.object
    o.name = 'Dobradiça | ' + door.name
    bpy.ops.rigidbody.constraint_add()
    w = bpy.context.scene.rigidbody_world
    if w and w.constraints and o.name not in w.constraints.objects:
        w.constraints.objects.link(o)
    c = o.rigid_body_constraint
    c.type = 'HINGE'
    c.object1 = door
    c.object2 = support
    c.disable_collisions = bool(disable_collisions)
    c.use_limit_ang_z = True
    c.limit_ang_z_lower = math.radians(min_angle)
    c.limit_ang_z_upper = math.radians(max_angle)
    invalidate_cache()
    return o


def evaluated_position(ob):
    """Retorna a posicao mundial avaliada pelo depsgraph no frame atual."""
    return ob.evaluated_get(bpy.context.evaluated_depsgraph_get()).matrix_world.translation.copy()


def evaluated_transform(ob):
    """Retorna (location, quaternion) avaliados pelo depsgraph no frame atual."""
    mw = ob.evaluated_get(bpy.context.evaluated_depsgraph_get()).matrix_world
    return mw.translation.copy(), mw.to_quaternion().copy()


def step_to(frame):
    """Avanca a simulacao quadro a quadro em sequencia ate o frame alvo."""
    s = bpy.context.scene
    if frame < s.frame_current:
        s.frame_set(s.frame_start)
    for f in range(s.frame_current + 1, frame + 1):
        s.frame_set(f)
    bpy.context.view_layer.update()


def bake_shot_physics(active_objects, frame_start, frame_end, kinematic_updater=None):
    """Simula Bullet para o intervalo [frame_start, frame_end] e grava loc/quat por frame."""
    s = bpy.context.scene
    if s.rigidbody_world is None:
        world(end=frame_end)
    w = s.rigidbody_world
    w.enabled = True
    w.point_cache.frame_start = int(frame_start)
    w.point_cache.frame_end = int(frame_end)
    s.frame_start = int(frame_start)
    s.frame_end = int(frame_end)
    invalidate_cache()

    trajectories = {ob.name: {} for ob in active_objects}
    for f in range(int(frame_start), int(frame_end) + 1):
        if kinematic_updater is not None:
            kinematic_updater(f)
        s.frame_set(f)
        bpy.context.view_layer.update()
        dg = bpy.context.evaluated_depsgraph_get()
        for ob in active_objects:
            mw = ob.evaluated_get(dg).matrix_world
            trajectories[ob.name][str(f)] = {
                'loc': list(mw.translation),
                'quat': list(mw.to_quaternion()),
            }
    s.frame_set(int(frame_start))
    bpy.context.view_layer.update()
    return trajectories


def apply_baked_pose(ob, traj_for_ob, frame):
    """Aplica a pose gravada (loc + quaternion) de um objeto para o frame desejado."""
    if not traj_for_ob:
        return
    key = str(int(round(frame)))
    if key not in traj_for_ob:
        keys = sorted(int(k) for k in traj_for_ob.keys())
        if not keys:
            return
        nearest = min(keys, key=lambda k: abs(k - frame))
        key = str(nearest)
    pose = traj_for_ob[key]
    ob.location = Vector(pose['loc'])
    ob.rotation_mode = 'QUATERNION'
    ob.rotation_quaternion = Quaternion(pose['quat'])
