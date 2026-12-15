# SPDX-License-Identifier: GPL-3.0-or-later
"""Silver Waves. One supported source GLB, one editable native Curves object."""
import hashlib
import io
import json
from pathlib import Path
import bpy
import numpy as np
from bpy_extras.io_utils import ImportHelper
from . import format as fmt
from . import look

def convert(source, stride, poses, wm):
    verts=fmt.source(source)
    folder=Path(__file__).parent/'blocks'
    index=json.loads((folder/'index.json').read_text('utf8'))
    if len(index)!=14:
        raise ValueError('Incomplete style data / 发型数据不完整')
    result={}
    counts=[]
    cursor=base=0
    for i,(name,n,p,checksum) in enumerate(index):
        if name!='strand_%02d.npz'%i:
            raise ValueError('Unexpected style block')
        blob=(folder/name).read_bytes()
        if hashlib.sha256(blob).hexdigest()!=checksum:
            raise ValueError('损坏的数据 / Damaged style block: '+name)
        with np.load(io.BytesIO(blob), allow_pickle=False) as archive:
            sizes, part=fmt.unpack(verts,archive,stride,base,poses)
        if not (4<=sizes.min()<=sizes.max()<=68):
            raise ValueError('Invalid strand lengths')
        counts.append(sizes)
        stop=cursor+int(sizes.sum())
        for k,v in part.items():
            if k not in result:
                capacity=(170240+stride-1)//stride
                if k!='sw_front':
                    capacity=7170464 if stride==1 else capacity*68
                result[k]=np.empty((capacity,)+v.shape[1:],'f')
            if k=='sw_front':
                start=(base+stride-1)//stride
                result[k][start:start+len(sizes)]=v
            else:
                result[k][cursor:stop]=v
        base+=n
        cursor=stop
        wm.progress_update(i+1)
    sizes=np.concatenate(counts)
    if base!=170240 or len(sizes)!=(170240+stride-1)//stride:
        raise ValueError('Curve count mismatch')
    cv=bpy.data.hair_curves.new('Silver Waves · Hair 26')
    h=None
    try:
        cv.add_curves(sizes.tolist())
        for key,buf in result.items():
            is_group=key=='sw_front'
            x=buf[:len(sizes) if is_group else cursor]
            if not np.isfinite(x).all():
                raise ValueError('Invalid strand data')
            typ,prop={1:('FLOAT','value'),3:('FLOAT_VECTOR','vector'),4:('FLOAT_COLOR','color')}[1 if x.ndim==1 else x.shape[1]]
            a=cv.attributes.get(key) or cv.attributes.new(key,typ,'CURVE' if is_group else 'POINT')
            a.data.foreach_set(prop,x.ravel())
        result.clear()
        h=bpy.data.objects.new('Silver Waves · Hair 26',cv)
        h['sw_curves']=len(sizes)
        h['sw_stride']=stride
        look.appearance(h)
        if poses:
            look.morphs(h)
        return h
    except Exception:
        if h is not None:
            bpy.data.objects.remove(h,do_unlink=True)
        bpy.data.hair_curves.remove(cv)
        raise

class SW_OT_import(bpy.types.Operator,ImportHelper):
    bl_idname='import_curve.silver_waves'
    bl_label='生成银蓝大波浪 · Silver Waves'
    bl_description='Select the original long wavy hair GLB to generate editable strand curves'
    bl_options={'REGISTER','UNDO'}
    filename_ext='.glb'
    filter_glob:bpy.props.StringProperty(default='*.glb', options={'HIDDEN'})
    density:bpy.props.EnumProperty(name='发量 / Density',items=[
        ('FULL','完整 / Full · 170,240','Full-density strands'),
        ('LIGHT','轻量 / Light · 14,187','One in twelve strands for preview')],default='FULL')
    target:bpy.props.EnumProperty(name='导入到 / Target',items=[
        ('STUDIO','新摄影棚 / New studio','Create a separate scene with cameras and lights'),
        ('HERE','当前场景 / Hair only','Add only the hair in model coordinates at the origin')], default='STUDIO')
    paired:bpy.props.BoolProperty(name='配套人物 / Paired model',description='Use the matching bald GLB in the same folder when available',default=True)
    poses:bpy.props.BoolProperty(name='造型滑块 / Pose controls',description='Include keyframeable baked brush, wet and breeze poses',default=True)

    def draw(self, context):
        layout=self.layout
        layout.label(text=fmt.HAIR_NAME,icon='CURVES_DATA')
        layout.prop(self,'target')
        if self.target=='STUDIO':
            layout.prop(self,'paired')
            if self.paired:
                layout.label(text=fmt.BODY_NAME)
        layout.prop(self,'density')
        layout.prop(self,'poses')

    def execute(self,context):
        if context.mode!='OBJECT':
            self.report({'ERROR'},'请切到物体模式 / Switch to Object Mode')
            return {'CANCELLED'}
        path=Path(bpy.path.abspath(self.filepath))
        model=path.parent/fmt.BODY_NAME
        studio=self.target=='STUDIO'
        include=studio and self.paired and model.is_file()
        prev=context.window.scene
        new=None
        hair=None
        wm=context.window_manager
        wm.progress_begin(0,16)
        try:
            if include:
                with model.open('rb') as f:
                    fmt.check(f,fmt.BODY)
            hair=convert(path,1 if self.density=='FULL' else 12,self.poses,wm)
            if studio:
                new=bpy.data.scenes.new('Silver Waves · Studio')
                context.window.scene=new
                if include:
                    status=bpy.ops.import_scene.gltf(filepath=str(model))
                    if 'FINISHED' not in status:
                        raise RuntimeError('GLB import failed')
                    for obj in new.objects:
                        if obj.type=='MESH':
                            obj.name='Silver Waves · Model'
                            obj.data.polygons.foreach_set('use_smooth',np.ones(len(obj.data.polygons),dtype=bool))
                look.studio(new)
            wm.progress_update(15)
            scene=context.window.scene
            scene.collection.objects.link(hair)
            if studio:
                look.detail(scene,hair)
            for ob in context.selected_objects:
                ob.select_set(False)
            hair.select_set(True)
            context.view_layer.objects.active=hair
            if studio:
                for area in context.screen.areas:
                    if area.type=='VIEW_3D':
                        space=area.spaces.active
                        space.region_3d.view_perspective='CAMERA'
                        space.region_3d.view_camera_zoom=0
            if studio and self.paired and not include:
                self.report({'WARNING'},'已生成独立头发，未找到配套人物 / Hair only. Paired GLB not found')
            else:
                self.report({'INFO'},f"Silver Waves · {hair['sw_curves']:,} strands")
            return {'FINISHED'}
        except Exception as e:
            if new is not None:
                context.window.scene=prev
                for ob in list(new.objects):
                    if ob!=hair and len(ob.users_scene)==1:
                        bpy.data.objects.remove(ob,do_unlink=True)
                bpy.data.scenes.remove(new)
            if hair is not None:
                cv=hair.data
                bpy.data.objects.remove(hair,do_unlink=True)
                if cv.users==0:
                    bpy.data.hair_curves.remove(cv)
            self.report({'ERROR'},str(e))
            return {'CANCELLED'}
        finally:
            wm.progress_end()

def pose_channels(ob):
    if not ob or ob.type!='CURVES' or 'sw_curves' not in ob:
        return []
    mod=ob.modifiers.get(look.NAME)
    if not mod or mod.type!='NODES' or not mod.node_group:
        return []
    table={item.name:item.identifier for item in mod.node_group.interface.items_tree if item.name in look.KNOBS}
    if len(table)!=len(look.KNOBS):
        return []
    return [getattr(mod.properties.inputs,table[name]) for name in look.KNOBS]

class SW_OT_showcase(bpy.types.Operator):
    bl_idname='object.silver_waves_preview'
    bl_label='添加造型演示 / Animate poses'
    bl_description='在未动画的头发上从当前帧开始插入 10 秒造型关键帧 / Add a ten-second pose reel on unanimated hair'
    bl_options={'REGISTER','UNDO'}

    @classmethod
    def poll(cls,context):
        h=context.active_object
        return bool(pose_channels(h)) and h.animation_data is None

    def execute(self,context):
        sc=context.scene
        start=sc.frame_current
        channels=pose_channels(context.active_object)
        fps=sc.render.fps/sc.render.fps_base
        for sec,state in [(0,'0000'),(1.1,'1000'),(2.2,'1100'),(3,'1100'),
                          (4.6,'0000'),(5.6,'0010'),(6.5,'0010'),(7.4,'0000'),
                          (8.5,'0001'),(10,'0000')]:
            frame=start+round(fps*sec)
            for c,v in zip(channels,state):
                c.value=float(v)
                c.keyframe_insert(data_path='value',frame=frame,group='Silver Waves')
        sc.frame_end=max(sc.frame_end,frame)
        sc.frame_set(start)
        return {'FINISHED'}

class SW_PT_waves(bpy.types.Panel):
    bl_label='银蓝大波浪 · Silver Waves'
    bl_idname='SW_PT_waves'
    bl_space_type='VIEW_3D'
    bl_region_type='UI'
    bl_category='Silver Waves'

    def draw(self,context):
        layout=self.layout
        layout.operator(SW_OT_import.bl_idname,icon='IMPORT',text='从 GLB 生成 / Convert')
        layout.label(text=fmt.HAIR_NAME)
        ob=context.active_object
        if not ob or ob.type!='CURVES' or 'sw_curves' not in ob:
            layout.label(text='选中转换后的头发 / Select hair')
            return
        layout.separator()
        layout.label(text=f"{ob['sw_curves']:,} 发丝 / strands",icon='CURVES_DATA')
        channels=pose_channels(ob)
        if not channels:
            return
        for name,prop in zip(look.KNOBS,channels):
            layout.prop(prop,'value',text=name,slider=True)
        layout.operator(SW_OT_showcase.bl_idname,icon='PLAY')
        layout.label(text='悬停按 I 插帧 / I to keyframe')
        layout.label(text='湿发、风姿态会覆盖梳开造型')
        layout.label(text='Wet and breeze blend over brushing')

def menu(self,context):
    self.layout.operator(SW_OT_import.bl_idname,text='Silver Waves · Hair 26 (.glb)')

def register():
    bpy.utils.register_class(SW_OT_import)
    bpy.utils.register_class(SW_OT_showcase)
    bpy.utils.register_class(SW_PT_waves)
    bpy.types.TOPBAR_MT_file_import.append(menu)

def unregister():
    bpy.types.TOPBAR_MT_file_import.remove(menu)
    bpy.utils.unregister_class(SW_PT_waves)
    bpy.utils.unregister_class(SW_OT_showcase)
    bpy.utils.unregister_class(SW_OT_import)
