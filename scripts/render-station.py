"""Render the native tsCircuit station GLB as a high-resolution review image."""
from pathlib import Path
import sys

import bpy
from mathutils import Matrix, Vector

source, output = (Path(arg).resolve() for arg in sys.argv[sys.argv.index("--")+1:])
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=str(source))
scene = bpy.context.scene

# The native CLI GLB is Y-up in millimetres. Blender has already converted
# the up axis. Restore the assembly's original X direction for the image.
transform = Matrix.Diagonal((-0.001, 0.001, 0.001, 1.0))
for obj in scene.objects:
    if obj.parent is None:
        obj.matrix_world = transform @ obj.matrix_world
bpy.context.view_layer.update()
points = [obj.matrix_world @ Vector(corner) for obj in scene.objects
          if obj.type == "MESH" for corner in obj.bound_box]
low = Vector([min(v[i] for v in points) for i in range(3)])
high = Vector([max(v[i] for v in points) for i in range(3)])
center = (low + high) / 2

bpy.ops.object.camera_add(location=center + Vector((0.36, -0.70, 0.54)))
camera = bpy.context.object
camera.rotation_euler = (center-camera.location).to_track_quat("-Z", "Y").to_euler()
scene.camera = camera
camera.data.type = "ORTHO"
right, up, _ = camera.rotation_euler.to_matrix().transposed()
width = max((v-center).dot(right) for v in points) - min((v-center).dot(right) for v in points)
height = max((v-center).dot(up) for v in points) - min((v-center).dot(up) for v in points)
scene.render.resolution_x, scene.render.resolution_y = 1440, 1080
camera.data.ortho_scale = max(width, height*1440/1080)*1.11

bpy.ops.mesh.primitive_plane_add(size=200, location=(0, 0, low.z-0.0008))
floor = bpy.data.materials.new("Studio backdrop")
floor.diffuse_color = (0.165, 0.20, 0.24, 1)
bpy.context.object.data.materials.append(floor)
scene.world = bpy.data.worlds.new("Studio ambient")
scene.world.use_nodes = True
scene.world.node_tree.nodes["Background"].inputs[0].default_value = (0.35, 0.47, 0.64, 1)
scene.world.node_tree.nodes["Background"].inputs[1].default_value = 0.36


def light(name, offset, power, size, color):
    data = bpy.data.lights.new(name, "AREA")
    data.energy, data.size, data.color = power, size, color
    obj = bpy.data.objects.new(name, data)
    scene.collection.objects.link(obj)
    obj.location = center + Vector(offset)
    obj.rotation_euler = (center-obj.location).to_track_quat("-Z", "Y").to_euler()


light("Key", (-0.23, -0.25, 0.44), 13, 0.34, (1, 0.91, 0.81))
light("Fill", (0.43, -0.20, 0.34), 8, 0.52, (0.79, 0.88, 1))
light("Rim", (0.06, 0.34, 0.48), 17, 0.29, (0.76, 0.86, 1))
scene.render.engine = "CYCLES"
scene.cycles.samples = 40
scene.cycles.use_denoising = False
scene.view_settings.exposure = -0.55
scene.render.image_settings.file_format = "PNG"
scene.render.filepath = str(output)
bpy.ops.render.render(write_still=True)
