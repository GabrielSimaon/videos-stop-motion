"""Primitivas e configuracao visual portavel; executar dentro do Blender."""
import bpy
from mathutils import Vector
from pathlib import Path
PALETTE={'creme':'F4E6CC','parede':'E9CFA9','azul':'6AACC1','azulescuro':'335E78','verde':'72A58A','amarelo':'F2C759','laranja':'E58C54','vinho':'9C4F66','branco':'FFF5E4','madeira':'C99461','marrom':'795444','preto':'36454A','aco':'647E8C'}
def reset(name):
    bpy.ops.wm.read_factory_settings(use_empty=True);bpy.context.scene.name=name

def material(color):
    h=PALETTE.get(color,color).lstrip('#')
    if len(h)!=6:raise ValueError('Cor deve ser nome da paleta ou RGB hexadecimal de 6 digitos')
    name='Massinha lisa | '+h
    if bpy.data.materials.get(name):return bpy.data.materials[name]
    rgb=[int(h[i:i+2],16)/255 for i in (0,2,4)];rgb=[x/12.92 if x<=.04045 else ((x+.055)/1.055)**2.4 for x in rgb]
    m=bpy.data.materials.new(name);m.use_nodes=True;m.diffuse_color=(*rgb,1)
    p=next(n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
    p.inputs['Base Color'].default_value=(*rgb,1)
    p.inputs['Roughness'].default_value=.86
    p.inputs['Metallic'].default_value=0.0
    if 'Specular IOR Level' in p.inputs:p.inputs['Specular IOR Level'].default_value=.14
    return m

def box(name,location,size,color='madeira',bevel=.07):
    if min(size)<=0:raise ValueError('Dimensoes devem ser positivas')
    bpy.ops.mesh.primitive_cube_add(size=1,location=location);o=bpy.context.object;o.name=name;o.dimensions=size
    bpy.ops.object.transform_apply(location=False,rotation=False,scale=True);o.data.materials.append(material(color))
    if bevel:
        b=o.modifiers.new('Bordas arredondadas','BEVEL');b.width=min(bevel,min(size)*.4);b.segments=3;o.modifiers.new('Normais suaves','WEIGHTED_NORMAL')
    return o

def sphere(name,location,radii,color='vinho'):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=24,ring_count=16,radius=1,location=location);o=bpy.context.object;o.name=name;o.scale=radii
    bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
    o.data.materials.append(material(color))
    for p in o.data.polygons:p.use_smooth=True
    return o

def rod(name,a,b,radius=.04,color='aco'):
    a,b=Vector(a),Vector(b)
    if (b-a).length<1e-6:raise ValueError('Extremos coincidentes')
    bpy.ops.mesh.primitive_cylinder_add(vertices=24,radius=radius,depth=(b-a).length,location=(a+b)/2);o=bpy.context.object;o.name=name;o.rotation_euler=(b-a).to_track_quat('Z','Y').to_euler();o.data.materials.append(material(color))
    v=o.modifiers.new('Borda suave','BEVEL');v.width=min(radius*.2,.025);v.segments=3;o.modifiers.new('Normais suaves','WEIGHTED_NORMAL');return o

def stage(width=10,depth=8,walls=True):
    from physics import passive
    base=box('Base do diorama',(0,0,-.22),(width+.4,depth+.4,.44),'madeira',.2)
    # O tampo superior e plano: o colisor nao inclui uma borda elevada inexistente.
    floor=box('Piso',(0,0,.025),(width+.15,depth+.15,.1),'creme');passive(floor)
    if walls:
        passive(box('Parede fundo',(0,depth/2,1.9),(width+.2,.2,3.8),'parede'))
        passive(box('Parede lateral',(-width/2,0,1.9),(.2,depth+.1,3.8),'parede'))
    outside=box('Solo externo',(0,0,-.5),(200,200,.1),'creme',0);passive(outside)
    return floor

def setup_scene(width=10,depth=8):
    s=bpy.context.scene;s.world=bpy.data.worlds.new('Ambiente suave');s.world.use_nodes=True
    bg=next(n for n in s.world.node_tree.nodes if n.type=='BACKGROUND');bg.inputs[0].default_value=(.66,.77,.9,1);bg.inputs[1].default_value=.4
    for name,power,size,loc in [('Luz principal',1400,7,(1,-5,10)),('Preenchimento',800,6,(-6,-1,7)),('Recorte',1000,5,(3,6,8))]:
        data=bpy.data.lights.new(name,'AREA');data.energy=power;data.shape='DISK';data.size=size;o=bpy.data.objects.new(name,data);s.collection.objects.link(o);o.location=loc;o.rotation_euler=(Vector((0,0,1))-o.location).to_track_quat('-Z','Y').to_euler()
    for name,loc,scale in [('Camera_Vertical',(10,-17,13),max(width,depth)*2.3),('Camera_Frontal',(0,-18,9),max(width,depth)*2.07),('Camera_Detalhe',(7,-12,7),max(width,depth)*1.61)]:
        data=bpy.data.cameras.new(name);data.type='ORTHO';data.ortho_scale=scale;o=bpy.data.objects.new(name,data);s.collection.objects.link(o);o.location=loc;o.rotation_euler=(Vector((0,.4,1.1))-o.location).to_track_quat('-Z','Y').to_euler()
    s.camera=bpy.data.objects['Camera_Vertical'];s.render.engine='CYCLES';s.cycles.samples=32;s.cycles.use_denoising=False;s.cycles.max_bounces=4
    s.render.resolution_x=1080;s.render.resolution_y=1920;s.render.resolution_percentage=100;s.render.fps=30;s.view_settings.view_transform='AgX'
    return s

def save_and_preview(blend,preview,percentage=50,samples=8):
    blend,preview=Path(blend).resolve(),Path(preview).resolve()
    if blend.suffix.lower()!='.blend' or preview.suffix.lower()!='.png':raise ValueError('Usar .blend e .png')
    if not 1<=percentage<=100 or samples<1:raise ValueError('Qualidade invalida')
    blend.parent.mkdir(parents=True,exist_ok=True);preview.parent.mkdir(parents=True,exist_ok=True)
    s=bpy.context.scene;s.render.image_settings.file_format='PNG';s.render.filepath=str(preview);bpy.ops.file.pack_all();bpy.ops.wm.save_as_mainfile(filepath=str(blend),compress=True)
    old=(s.render.resolution_percentage,s.cycles.samples)
    try:s.render.resolution_percentage=percentage;s.cycles.samples=samples;bpy.ops.render.render(write_still=True)
    finally:s.render.resolution_percentage,s.cycles.samples=old
