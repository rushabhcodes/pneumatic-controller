"""Build original reference meshes for the USB-C receptacle and tactile switch."""
import bpy
from pathlib import Path

out = Path(__file__).resolve().parent.parent / "pcb" / "models"

def material(name,color,metallic=0):
    m=bpy.data.materials.new(name)
    m.use_nodes=True
    bsdf=m.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value=(*color,1)
    bsdf.inputs["Metallic"].default_value=metallic
    bsdf.inputs["Roughness"].default_value=.4
    return m

def box(name,point, dims, material, bevel=.07):
    x,y,z=point
    bpy.ops.mesh.primitive_cube_add(size=1,location=(x/1000,-y/1000,z/1000))
    o=bpy.context.object
    o.name=name
    o.dimensions=[i/1000 for i in dims]
    bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
    o.data.materials.append(material)
    b=o.modifiers.new("Rounded edges","BEVEL")
    b.width=bevel/1000
    b.segments=4
    o.modifiers.new("Weighted normals","WEIGHTED_NORMAL")

def save(name):
    bpy.ops.export_scene.gltf(filepath=str(out/f"{name}.glb"),export_format="GLB",export_apply=True)

bpy.ops.wm.read_factory_settings(use_empty=True)
steel=material("Contact shell",(0.55,.60,.66),.68)
gold=material("Plated contacts",(.68,.47,.13),.64)
plastic=material("Molded insert",(.045,.048,.052))
tan=material("Switch actuator",(.64,.61,.55))
# Face opens at local -Y. The solder lead row is on local +Y.
for s in (-1,1):
    box("Shell side",(s*4.23,0,1.68),(.42,7.5,3),steel,.2)
    for y in (-.82,3.10):
        box("Solder anchor",(s*5.08,y,.15),(1.8,1.5,.3),steel)
for z in (.22,3.10):
    box("Shell",(0,0,z),(8.8,7.5,.34),steel,.13)
box("Rear insulator",(0,2.88,1.69),(8.1,1.4,2.55),plastic,.14)
box("Contact tongue",(0,-.5,1.67),(6.6,5.4,.55),plastic,.15)
for i in range(12):
    box("Contact",((i-5.5)*.5,-.95,1.95),(.14,2.8,.07),gold,.02)
for x in (-3.2,-2.4,-1.75,-1.25,-.75,-.25,.25,.75,1.25,1.75,2.4,3.2):
    box("Solder lead",(x,3.62,.09),(.22,1.05,.18),steel,.02)
save("usb4110")
bpy.ops.object.select_all(action="SELECT")
bpy.ops.object.delete(use_global=False)
box("Tactile switch body",(0,0,.78),(6,3.5,1.5),plastic,.2)
box("Switch top plate",(0,0,1.5),(5.95,3.45,.24),steel,.15)
box("Switch actuator",(0,0,2.0),(3.3,1.9,1.0),tan,.33)
for x in (-3.6,3.6):
    box("Solder terminal",(x,0,.14),(1.6,.95,.28),steel)
save("pts636-switch")
