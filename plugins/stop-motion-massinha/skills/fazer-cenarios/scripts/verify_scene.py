"""Reabrir e conferir uma entrega. Usar Blender --python ... -- arquivo.blend."""
import argparse
import json
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import bpy
from mathutils import Vector
import clay_world as c
import physics as p

_PRIMITIVE_SHAPES = ('BOX', 'SPHERE', 'CYLINDER', 'CAPSULE', 'CONE')
_IGNORE_COLLIDER_KEYWORDS = (
    'backdrop', 'ceu', 'nuvem', 'tapete', 'rodape', 'luminaria', 'quadro',
    'folha', 'planta', 'faixa', 'junta', 'cortina', 'tijolo', 'base', 'solo',
    'teto', 'moldura', 'vidro', 'tela', 'feixe', 'fumaca', 'sombra', 'col_',
)


def _has_rb_ancestor(ob):
    cur = ob.parent
    while cur is not None:
        if cur.rigid_body is not None:
            return True
        cur = cur.parent
    return False


def _is_ignored_decor(name):
    low = name.lower()
    return any(kw in low for kw in _IGNORE_COLLIDER_KEYWORDS)


def verify(path, probe_support=None, allow_text=False, probe_xy=None, check_rest=True):
    path = Path(path).resolve()
    if not path.is_file() or path.suffix.lower() != '.blend':
        raise ValueError('Arquivo .blend inexistente')
    bpy.ops.wm.open_mainfile(filepath=str(path))
    s = bpy.context.scene
    errors = []
    warnings = []

    if not s.camera or s.camera.name not in s.objects:
        errors.append('Camera ativa ausente')
    if (s.render.resolution_x, s.render.resolution_y, s.render.resolution_percentage) != (1080, 1920, 100):
        errors.append('Saida nao esta em 1080x1920 a 100%')
    if not any(o.type == 'MESH' and not o.hide_render and len(o.data.polygons) for o in s.objects):
        errors.append('Sem geometria renderizavel')
    if not allow_text and any(o.type == 'FONT' and not o.hide_render for o in s.objects):
        errors.append('Texto renderizavel encontrado; conferir pedido ou usar --allow-text')
    if not s.rigidbody_world:
        errors.append('Rigid Body World ausente')
    elif not s.rigidbody_world.enabled:
        errors.append('Rigid Body World desativado')
    if not s.use_gravity or s.gravity.z >= 0:
        errors.append('Gravidade desativada ou apontando para cima')
    if abs(s.unit_settings.scale_length - 1) > 0.0001:
        errors.append('Escala metrica diferente do padrao 1; revisar parametrizacao')

    bodies = [o for o in s.objects if o.rigid_body]
    fixed = [o for o in bodies if o.rigid_body.type == 'PASSIVE']
    moving = [o for o in bodies if o.rigid_body.type == 'ACTIVE']
    if not fixed:
        errors.append('Sem superficies de colisao fixas')

    if s.rigidbody_world:
        w = s.rigidbody_world
        if w.substeps_per_frame * max(1, s.render.fps) < 120:
            warnings.append(f'Substeps baixos ({w.substeps_per_frame} @ {s.render.fps}fps < 120 Hz)')
        collection = w.collection
        if not collection:
            errors.append('Colecao de corpos do mundo fisico ausente')
        else:
            for ob in bodies:
                if ob.name not in collection.all_objects:
                    errors.append('Corpo fora da colecao de simulacao: ' + ob.name)
        constraints = w.constraints
        for ob in s.objects:
            if ob.rigid_body_constraint and (not constraints or ob.name not in constraints.all_objects):
                errors.append('Constraint fora da colecao de simulacao: ' + ob.name)

    for ob in bodies:
        r = ob.rigid_body
        if any(abs(v - 1) > 0.0001 for v in ob.scale):
            errors.append('Escala nao aplicada no corpo rigido: ' + ob.name)
        if r.type == 'ACTIVE' and r.mass <= 0:
            errors.append('Massa invalida: ' + ob.name)
        if r.use_margin and min(ob.dimensions) > 0 and r.collision_margin > min(ob.dimensions) / 2:
            errors.append('Margem excessiva: ' + ob.name)
        if r.collision_shape in _PRIMITIVE_SHAPES:
            off = p.origin_offset(ob)
            if off > 0.015:
                errors.append(
                    f'Origem deslocada do centro do bbox (causa colisor deslocado/explosao no Bullet): {ob.name} ({off:.3f}m)'
                )
        if r.collision_shape == 'COMPOUND':
            rb_children = [ch for ch in ob.children if ch.rigid_body is not None]
            if not rb_children:
                errors.append('COMPOUND sem filhos rigid_body: ' + ob.name)
            else:
                for ch in rb_children:
                    if s.rigidbody_world and s.rigidbody_world.collection and ch.name not in s.rigidbody_world.collection.all_objects:
                        errors.append('Filho COMPOUND fora da colecao fisica: ' + ch.name)
                    if not ch.hide_render and (ch.matrix_world.translation - ob.matrix_world.translation).length < 0.02:
                        warnings.append('Proxy COMPOUND visivel sobrepondo raiz (Z-fighting): ' + ch.name)

    for ob in s.objects:
        if ob.rigid_body_constraint:
            r = ob.rigid_body_constraint
            if not r.object1 or not r.object2 or not r.object1.rigid_body or not r.object2.rigid_body:
                errors.append('Constraint sem corpos validos: ' + ob.name)
        for mod in ob.modifiers:
            if mod.type == 'ARMATURE' and (not mod.object or mod.object.type != 'ARMATURE'):
                errors.append('Armadura ausente: ' + ob.name)
        if ob.type == 'MESH' and not ob.hide_render and ob.rigid_body is None and not _has_rb_ancestor(ob):
            if max(ob.dimensions) >= 0.70 and not _is_ignored_decor(ob.name):
                bb = [ob.matrix_world @ Vector(v) for v in ob.bound_box]
                if bb and min(v.z for v in bb) < 2.2:
                    warnings.append('Movel/estrutura grande sem colisor rigid_body: ' + ob.name)

    for image in bpy.data.images:
        if image.users and image.source == 'FILE' and not image.packed_file and not Path(bpy.path.abspath(image.filepath)).is_file():
            errors.append('Imagem ausente: ' + image.name)
    for mat in bpy.data.materials:
        if mat.users and mat.use_nodes and any(n.type in ('BUMP', 'TEX_NOISE') for n in mat.node_tree.nodes):
            errors.append('Material com ruido/bump: ' + mat.name)

    rest_report = []
    if check_rest and s.rigidbody_world and s.rigidbody_world.enabled and moving:
        active_roots = [
            o for o in moving
            if not (o.parent and o.parent.rigid_body and o.parent.rigid_body.collision_shape == 'COMPOUND')
            and not o.get('queda_intencional', False)
        ]
        if active_roots:
            p.invalidate_cache()
            f0 = s.frame_start
            f1 = min(f0 + 89, s.rigidbody_world.point_cache.frame_end)
            init_pose = {o.name: p.evaluated_transform(o) for o in active_roots}
            p.step_to(f1)
            for o in active_roots:
                p0, q0 = init_pose[o.name]
                p_end, q_end = p.evaluated_transform(o)
                dp = (p_end - p0).length
                drot = math.degrees(q0.rotation_difference(q_end).angle)
                rest_report.append({'object': o.name, 'dp': round(dp, 4), 'drot_deg': round(drot, 2)})
                if dp > 0.04 or drot > 8.0:
                    errors.append(f'Corpo ativo instavel em repouso: {o.name} (dp={dp:.3f}m, dRot={drot:.1f}deg)')
            p.invalidate_cache()

    probe = None
    if probe_support and not errors:
        support = s.objects.get(probe_support)
        if not support or not support.rigid_body or support.rigid_body.type != 'PASSIVE':
            errors.append('Suporte da sonda precisa ser corpo Passive')
        else:
            p.invalidate_cache()
            coords = [support.matrix_world @ Vector(v) for v in support.bound_box]
            top = max(v.z for v in coords)
            center = sum(coords, Vector()) / 8
            bounds = [(min(v[i] for v in coords), max(v[i] for v in coords)) for i in range(2)]
            candidates = (
                [tuple(probe_xy)] if probe_xy
                else [(center.x, center.y)] + [
                    (bounds[0][0] + fx * (bounds[0][1] - bounds[0][0]), bounds[1][0] + fy * (bounds[1][1] - bounds[1][0]))
                    for fx in (0.2, 0.8, 0.35, 0.65) for fy in (0.2, 0.8, 0.35, 0.65)
                ]
            )

            def blocked(x, y):
                for other in bodies:
                    if other == support:
                        continue
                    bb = [other.matrix_world @ Vector(v) for v in other.bound_box]
                    if max(v.z for v in bb) < top + 0.012 or min(v.z for v in bb) > top + 1.1:
                        continue
                    if min(v.x for v in bb) - 0.09 < x < max(v.x for v in bb) + 0.09 and min(v.y for v in bb) - 0.09 < y < max(v.y for v in bb) + 0.09:
                        return True
                return False

            free = next(((x, y) for x, y in candidates if not blocked(x, y)), None)
            if free is None:
                raise ValueError('Sem coluna livre para a sonda; escolher --probe-xy X Y em area desobstruida')
            ball = c.sphere('Sonda temporaria de verificacao', (free[0], free[1], top + 1), (0.08, 0.08, 0.08), 'vinho')
            p.active(ball, mass=0.2, shape='SPHERE')
            p.invalidate_cache()
            initial = p.evaluated_position(ball)
            p.step_to(min(90, s.rigidbody_world.point_cache.frame_end))
            final = p.evaluated_position(ball)
            success = initial.z - final.z > 0.5 and abs(final.z - (top + 0.08)) < 0.035
            probe = {'support': support.name, 'start': list(initial), 'rest': list(final), 'passed': success}
            if not success:
                errors.append('Sonda de queda/colisao falhou')

    return {
        'file': str(path),
        'valid': not errors,
        'errors': errors,
        'warnings': warnings,
        'fixed_bodies': len(fixed),
        'active_bodies': len(moving),
        'rest_check': rest_report,
        'motion_test_performed': probe is not None,
        'probe': probe,
        'review_required': [
            'Inspecao visual',
            'Colisoes concavas e mecanismos especificos',
            'Contato com personagens quando aplicavel',
        ],
    }


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('file')
    parser.add_argument('--report', type=Path, required=True)
    parser.add_argument('--probe-support')
    parser.add_argument('--allow-text', action='store_true')
    parser.add_argument('--probe-xy', nargs=2, type=float, metavar=('X', 'Y'))
    parser.add_argument('--no-rest-check', action='store_true')
    a = parser.parse_args(sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else [])
    r = verify(a.file, a.probe_support, a.allow_text, a.probe_xy, check_rest=not a.no_rest_check)
    a.report.parent.mkdir(parents=True, exist_ok=True)
    a.report.write_text(json.dumps(r, ensure_ascii=False, indent=2), encoding='utf-8')
    print(json.dumps(r, ensure_ascii=False), flush=True)
    if not r['valid']:
        raise RuntimeError('; '.join(r['errors']))
