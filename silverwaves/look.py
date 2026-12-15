# SPDX-License-Identifier: GPL-3.0-or-later
"""Public, lightweight display material and editable pose mixer."""
import bpy
from mathutils import Vector

NAME = 'Silver Waves'
KNOBS = ('胸前梳开 · Front', '后背梳开 · Back', '湿发 · Wet', '侧风 · Breeze')

def appearance(h):
    mat = bpy.data.materials.new('Silver Waves · Pearl')
    h.data.materials.append(mat)
    mat.diffuse_color = (.46,.49,.70,1.)
    mat.use_nodes = True
    nt=mat.node_tree
    nt.nodes.clear()
    def node(kind,x,y):
        q=nt.nodes.new('ShaderNode'+kind)
        q.location=(x,y)
        return q
    link=nt.links.new
    pigment=node('Attribute',-650,200)
    pigment.attribute_name='sw_tint'
    wet=node('Attribute',-650,-80)
    wet.attribute_name='sw_damp'
    def ramp(socket,x,y,a,b):
        q=node('Math',x,y)
        q.operation='MULTIPLY_ADD'
        link(wet.outputs['Fac'],q.inputs[0])
        q.inputs[1].default_value=b-a
        q.inputs[2].default_value=a
        link(q.outputs[0],socket)
    base=node('Emission',-130,310)
    link(pigment.outputs['Color'],base.inputs['Color'])
    ramp(base.inputs['Strength'],-395,75,1.,.36)
    gloss=node('BsdfHair',-130,20)
    gloss.component='Reflection'
    gloss.inputs['Color'].default_value=(.93,.96,1.,1.)
    gloss.inputs['RoughnessU'].default_value=.18
    gloss.inputs['RoughnessV'].default_value=.30
    blend=node('MixShader',150,240)
    link(base.outputs[0],blend.inputs[1])
    link(gloss.outputs[0],blend.inputs[2])
    ramp(blend.inputs[0],-125,555,.085,.165)
    view=node('LightPath',130,-100)
    diffuse=node('BsdfDiffuse',320,-100)
    diffuse.inputs['Color'].default_value=(.32,.33,.42,1.)
    final=node('MixShader',540,220)
    link(view.outputs['Is Camera Ray'],final.inputs[0])
    link(diffuse.outputs[0],final.inputs[1])
    link(blend.outputs[0],final.inputs[2])
    link(final.outputs[0],node('OutputMaterial',760,220).inputs[0])
    if hasattr(mat,'cycles'):
        mat.cycles.emission_sampling='NONE'

def morphs(h):
    mod=h.modifiers.new(NAME,'NODES')
    g=bpy.data.node_groups.new('Silver Waves · Pose mixer','GeometryNodeTree')
    mod.node_group=g
    g.interface.new_socket(name='Geometry',in_out='OUTPUT',socket_type='NodeSocketGeometry')
    g.interface.new_socket(name='Geometry',in_out='INPUT',socket_type='NodeSocketGeometry')
    for name in KNOBS:
        a=g.interface.new_socket(name=name,in_out='INPUT',socket_type='NodeSocketFloat')
        a.min_value=0.
        a.max_value=1.
        a.default_value=0.
        a.subtype='FACTOR'
        a.force_non_field=True
    def node(kind,x,y,**props):
        q=g.nodes.new(kind)
        q.location=(x,y)
        for k,v in props.items():
            setattr(q,k,v)
        return q
    inputs=node('NodeGroupInput',-1000,460).outputs
    link=g.links.new
    def attr(k,x,y,kind='FLOAT_VECTOR'):
        n=node('GeometryNodeInputNamedAttribute',x,y,data_type=kind)
        n.inputs['Name'].default_value='sw_'+k
        return n.outputs['Attribute']
    def mul(v,f,x,y):
        n=node('ShaderNodeVectorMath',x,y,operation='SCALE')
        link(v,n.inputs[0])
        link(f,n.inputs['Scale'])
        return n.outputs[0]
    def mix(a,b,t,x,y):
        n=node('ShaderNodeMix',x,y,data_type='VECTOR')
        by_id={s.identifier:s for s in n.inputs}
        link(t,by_id['Factor_Float'])
        link(a,by_id['A_Vector'])
        link(b,by_id['B_Vector'])
        return next(s for s in n.outputs if s.identifier=='Result_Vector')
    mask=attr('front',-995,-120,'FLOAT')
    strength=node('ShaderNodeMix',-780,160,data_type='FLOAT')
    link(mask,strength.inputs[0])
    link(inputs[KNOBS[1]],strength.inputs[2])
    link(inputs[KNOBS[0]],strength.inputs[3])
    offset=mul(attr('brush',-775,-130),strength.outputs[0],-535,158)
    offset=mix(offset,attr('wet',-525,-100),inputs[KNOBS[2]],-310,152)
    offset=mix(offset,attr('breeze',-310,-130),inputs[KNOBS[3]],-70,155)
    setpos=node('GeometryNodeSetPosition',170,455)
    link(inputs[0],setpos.inputs['Geometry'])
    link(offset,setpos.inputs['Offset'])
    store=node('GeometryNodeStoreNamedAttribute',400,455,data_type='FLOAT',domain='CURVE')
    store.inputs['Name'].default_value='sw_damp'
    link(inputs[KNOBS[2]],store.inputs['Value'])
    link(setpos.outputs[0],store.inputs['Geometry'])
    link(store.outputs[0],node('NodeGroupOutput',650,450).inputs[0])

def studio(scene):
    scene.render.engine='CYCLES'
    scene.render.resolution_x,scene.render.resolution_y=1080,1350
    scene.render.resolution_percentage=100
    scene.cycles.samples=48
    scene.cycles.max_bounces=4
    scene.cycles_curves.shape='THICK'
    scene.cycles_curves.subdivisions=2
    scene.view_settings.view_transform='AgX'
    scene.view_settings.exposure=-.45
    scene.world=bpy.data.worlds.new('Slate')
    scene.world.use_nodes=True
    bg=scene.world.node_tree.nodes.get('Background')
    bg.inputs[0].default_value=(.29,.30,.33,1)
    bg.inputs[1].default_value=.38
    def put(data,p,z):
        o=bpy.data.objects.new(data.name,data)
        scene.collection.objects.link(o)
        o.location=p
        o.rotation_euler=(Vector((0,0,z))-o.location).to_track_quat('-Z','Y').to_euler()
        return o
    for name,p,w,size in [('Key',(-1.3,-1.7,1.5),230,.60),('Fill',(1.6,-1.3,.9),48,1.6),
                          ('Rim L',(-1,1.4,1.5),160,.6),('Rim R',(1.1,1.3,1.3),138,.6)]:
        light=bpy.data.lights.new(name,'AREA')
        light.energy=w
        light.size=size
        put(light,p,.65)
    for name,y,z,scale in [('Back',3,.429,1.41),('Front',-3,.576,1.14)]:
        cam=bpy.data.cameras.new('Silver Waves · '+name)
        cam.type='ORTHO'
        cam.ortho_scale=scale
        scene.camera=put(cam,(0,y,z),z)

def detail(scene,hair):
    """Denoise skin, preserve high-frequency strand contrast in the new studio."""
    layer=scene.view_layers[0]
    hair.pass_index=1
    layer.use_pass_object_index=True
    scene.cycles.use_denoising=False
    scene.cycles.use_adaptive_sampling=False
    scene.cycles.filter_width=1.
    layer.cycles.denoising_store_passes=True
    nodes=bpy.data.node_groups.new('Silver Waves · Detail','CompositorNodeTree')
    scene.compositing_node_group=nodes
    nodes.interface.new_socket(name='Image',in_out='OUTPUT',socket_type='NodeSocketColor')
    scene.render.use_compositing=True
    def make(kind,x,y):
        q=nodes.nodes.new(kind)
        q.location=(x,y)
        return q
    link=nodes.links.new
    passes=make('CompositorNodeRLayers',-520,260)
    passes.scene=scene
    passes.layer=layer.name
    bpy.context.view_layer.update()
    rgb=passes.outputs.get('Image') or passes.outputs['Combined']
    denoise=make('CompositorNodeDenoise',-160,150)
    link(rgb,denoise.inputs['Image'])
    for slot in ['Normal','Albedo']:
        opt=passes.outputs.get('Denoising '+slot)
        if opt is not None:
            link(opt,denoise.inputs[slot])
    matte=make('CompositorNodeIDMask',-230,460)
    matte.inputs['Index'].default_value=1
    link(next(x for x in passes.outputs if x.name in ('Object Index','IndexOB','Object Index Pass')),matte.inputs[0])
    blend=make('ShaderNodeMath',20,490)
    blend.operation='MULTIPLY'
    blend.inputs[1].default_value=.42
    link(matte.outputs[0],blend.inputs[0])
    output=make('ShaderNodeMix',240,265)
    output.data_type='RGBA'
    io={s.identifier:s for s in output.inputs}
    link(blend.outputs[0],io['Factor_Float'])
    link(denoise.outputs[0],io['A_Color'])
    link(rgb,io['B_Color'])
    link(next(s for s in output.outputs if s.identifier=='Result_Color'),make('NodeGroupOutput',470,265).inputs[0])
