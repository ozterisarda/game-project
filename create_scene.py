"""Generate oyun.blend and its pixel-art sprite templates with UPBGE 0.50."""

import json
from pathlib import Path

import bpy


PIXEL = 1.0 / 16.0
PALETTE = {
    "G": (0.28, 0.68, 0.31, 1.0),
    "g": (0.13, 0.38, 0.20, 1.0),
    "L": (0.67, 0.84, 0.40, 1.0),
    "B": (0.12, 0.17, 0.16, 1.0),
    "W": (0.96, 0.91, 0.72, 1.0),
    "Y": (0.98, 0.76, 0.24, 1.0),
    "O": (0.88, 0.40, 0.20, 1.0),
    "R": (0.72, 0.20, 0.19, 1.0),
    "S": (0.63, 0.39, 0.22, 1.0),
    "T": (0.32, 0.20, 0.13, 1.0),
    "C": (0.30, 0.67, 0.78, 1.0),
    "P": (0.68, 0.46, 0.78, 1.0),
    "F": (0.95, 0.80, 0.54, 1.0),
}

SPRITES = {
    "Sprite_PathTile": [
        "SSSSSSSSSSSSSSSS",
        "SFFFFFFFFFFFFFFS",
        "SFSSFFSFFSFFSSFS",
        "SFFFFFFFFFFFFFFS",
        "SFFSSFFSFFSSFFFS",
        "SFFFFFFFFFFFFFFS",
        "SFSSFFSFFSFFSSFS",
        "SFFFFFFFFFFFFFFS",
        "SFFFFFFFFFFFFFFS",
        "SFSSFFSFFSFFSSFS",
        "SFFFFFFFFFFFFFFS",
        "SFFSSFFSFFSSFFFS",
        "SFFFFFFFFFFFFFFS",
        "SFSSFFSFFSFFSSFS",
        "SFFFFFFFFFFFFFFS",
        "SSSSSSSSSSSSSSSS",
    ],
    "Sprite_Slot": [
        "................",
        "......BBBB......",
        "....BBWWWWBB....",
        "...BW......WB...",
        "..BW..GGGG..WB..",
        ".BW..G....G..WB.",
        ".BW.G......G.WB.",
        "BW.G........G.WB",
        "BW.G........G.WB",
        ".BW.G......G.WB.",
        ".BW..G....G..WB.",
        "..BW..GGGG..WB..",
        "...BW......WB...",
        "....BBWWWWBB....",
        "......BBBB......",
        "................",
    ],
    "Sprite_Samovar": [
        ".......WW.......",
        "......WYYW......",
        ".......WW.......",
        ".....BBWWBB.....",
        "....BWWYYWWB....",
        "...BWWYYYYWWB...",
        "...BWWYYYYWWB...",
        "....BWWYYWWB....",
        ".....BWWWWB.....",
        "....BBWWWWBB....",
        "...BWWWWWWWWB...",
        "...BWWWWWWWWB...",
        "....BBBBBBBB....",
        "......B..B......",
        "......B..B......",
        ".....BB..BB.....",
    ],
    "Sprite_Tree": [
        ".......GG.......",
        ".....GGGGGG.....",
        "....GGLLGGGG....",
        "...GGGLLGGGGG...",
        "..GGGGGGLLGGGG..",
        "..GGLLGGGGGGGG..",
        ".GGGGGGGGLLGGGG.",
        ".GGGGLLGGGGGGGG.",
        "..GGGGGGGGGGGG..",
        "...GGGGGGGGGG...",
        "......SSSS......",
        "......STTS......",
        "......STTS......",
        "......STTS......",
        "......SSSS......",
        "................",
    ],
    "Sprite_Yesil": [
        "................",
        "......GGGG......",
        "....GGGGGGGG....",
        "...GGGGGGGGGG...",
        "..GGGGGGGGGGGG..",
        "..GGWWGGGGWWGG..",
        ".GGGWWGGGGWWGGG.",
        ".GGGGGGGGGGGGGG.",
        ".GGGGGGGGGGGGGG.",
        "..GGGGGGGGGGGG..",
        "...GGGGGGGGGG...",
        "...GGGG..GGGG...",
        "..GGGG....GGGG..",
        "..GGGG....GGGG..",
        ".GGGG......GGGG.",
        "................",
    ],
    "Sprite_UFO": [
        "................",
        "......CCCC......",
        ".....CWWWWC.....",
        "......CCCC......",
        "....CCCCCCCC....",
        "..CCCCCCCCCCCC..",
        ".CCWWCCCCCCWWCC.",
        "CCCCCCCCCCCCCCCC",
        ".CCCCCCCCCCCCCC.",
        "..CCCCCCCCCCCC..",
        "...CCCCCCCCCC...",
        "....CC....CC....",
        "................",
        "................",
        "................",
        "................",
    ],
    "Sprite_Robot": [
        "................",
        ".....BBBBBB.....",
        "....BWWWWWWB....",
        "...BWWWWWWWWB...",
        "...BWWB..BWWB...",
        "...BWWB..BWWB...",
        "...BWWWWWWWWB...",
        "...BWWRRRRWWB...",
        "....BWWWWWWB....",
        ".....BBBBBB.....",
        "....BB....BB....",
        "...BB......BB...",
        "...BB......BB...",
        "..BBB......BBB..",
        "................",
        "................",
    ],
    "Sprite_Simit": [
        "................",
        ".......SS.......",
        ".....SSSSSS.....",
        "....SSFFFFSS....",
        "...SSFWWFFFS...",
        "..SSFWWFFFFSS..",
        "..SSFFFFWWFSS..",
        ".SSFFFFWWFFSSS.",
        ".SSFFFFWWFFSSS.",
        "..SSFFFFWWFSS..",
        "..SSFWWFFFFSS..",
        "...SSFWWFFFS...",
        "....SSFFFFSS....",
        ".....SSSSSS.....",
        ".......SS.......",
        "................",
    ],
    "Sprite_Caydanlik": [
        ".......WW.......",
        "......WWWW......",
        ".....WYYYYW.....",
        "......WWWW......",
        "....WWWWWWWW....",
        "...WWYYYYYYWW...",
        "..WWYYYYYYYYWW..",
        ".WWYYYYYYYYYYWW.",
        ".WWYYYYYYYYYYWW.",
        "..WWYYYYYYYYWW..",
        "...WWYYYYYYWW...",
        "....WWWWWWWW....",
        ".....BBBBBB.....",
        "......B..B......",
        "......BBBB......",
        "................",
    ],
    "Sprite_Lokum": [
        "................",
        "....PPPPPPPP....",
        "...PWWPPPPWWP...",
        "..PWWPPPPPPWWP..",
        ".PPPPPPPPPPPPPP.",
        ".PPPPPPPPPPPPPP.",
        ".PPPPPPPPPPPPPP.",
        ".PPPPPPPPPPPPPP.",
        ".PPPPPPPPPPPPPP.",
        ".PPPPPPPPPPPPPP.",
        "..PWWPPPPPPWWP..",
        "...PWWPPPPWWP...",
        "....PPPPPPPP....",
        "................",
        "................",
        "................",
    ],
    "Sprite_Projectile": [
        "................",
        ".......YY.......",
        "......YOOY......",
        ".....YOOOOY.....",
        "....YOOYYOOY....",
        "...YOOYYYYOOY...",
        "..YOOYYYYYYOOY..",
        ".YOOYYYYYYYYOOY.",
        ".YOOYYYYYYYYOOY.",
        "..YOOYYYYYYOOY..",
        "...YOOYYYYOOY...",
        "....YOOYYOOY....",
        ".....YOOOOY.....",
        "......YOOY......",
        ".......YY.......",
        "................",
    ],
}


def _material(name, color):
    material = bpy.data.materials.new(name)
    material.diffuse_color = color
    shader = material.node_tree.nodes.get("Principled BSDF")
    if shader is not None:
        shader.inputs["Base Color"].default_value = color
        shader.inputs["Roughness"].default_value = 1.0
    return material


def _pixel_mesh(name, rows, collection, collision=False):
    height = len(rows)
    width = max(len(row) for row in rows)
    vertices = []
    faces = []
    face_materials = []
    materials = []
    palette_materials = {}

    for row_index, row in enumerate(rows):
        for column, pixel in enumerate(row.center(width, ".")):
            if pixel == ".":
                continue
            material = palette_materials.get(pixel)
            if material is None:
                material = _material(f"Pixel_{pixel}", PALETTE[pixel])
                palette_materials[pixel] = material
                materials.append(material)
            x = (column - width / 2.0) * PIXEL
            y = (height / 2.0 - row_index - 1) * PIXEL
            z = 0.02
            half = PIXEL * 0.48
            offset = len(vertices)
            vertices.extend(
                (
                    (x - half, y - half, z),
                    (x + half, y - half, z),
                    (x + half, y + half, z),
                    (x - half, y + half, z),
                )
            )
            faces.append((offset, offset + 1, offset + 2, offset + 3))
            face_materials.append(list(palette_materials).index(pixel))

    mesh = bpy.data.meshes.new(f"{name}_Mesh")
    mesh.from_pydata(vertices, [], faces)
    mesh.update()
    obj = bpy.data.objects.new(name, mesh)
    collection.objects.link(obj)
    for material in materials:
        mesh.materials.append(material)
    for polygon, material_index in zip(mesh.polygons, face_materials):
        polygon.material_index = material_index

    obj.location = (1000.0, 1000.0, -20.0)
    obj["template"] = True
    if collision:
        obj.game.physics_type = "STATIC"
        obj.game.use_collision_bounds = True
        obj.game.collision_bounds_type = "BOX"
    return obj


def _create_ground(scene):
    material = _material("Garden_Green", (0.22, 0.48, 0.25, 1.0))
    bpy.ops.mesh.primitive_plane_add(size=200.0, location=(0.0, 0.0, -0.02))
    ground = bpy.context.object
    ground.name = "GardenGround"
    ground.data.materials.append(material)


def _create_camera(scene):
    camera_data = bpy.data.cameras.new("TopDownCamera")
    camera = bpy.data.objects.new("Camera", camera_data)
    scene.collection.objects.link(camera)
    camera.location = (0.0, 0.0, 35.0)
    camera.rotation_euler = (0.0, 0.0, 0.0)
    camera_data.type = "ORTHO"
    camera_data.ortho_scale = 26.0
    camera_data.lens = 50.0
    scene.camera = camera
    scene.render.resolution_x = 960
    scene.render.resolution_y = 720
    scene.render.resolution_percentage = 100
    return camera


def _create_light(scene):
    light_data = bpy.data.lights.new("GardenSun", type="SUN")
    light_data.energy = 2.0
    light = bpy.data.objects.new("GardenSun", light_data)
    scene.collection.objects.link(light)
    light.location = (0.0, 0.0, 15.0)
    light.rotation_euler = (0.0, 0.0, 0.0)


def _create_text(scene, name, body, color, size):
    curve = bpy.data.curves.new(name, type="FONT")
    curve.body = body
    curve.size = size
    curve.extrude = 0.0
    obj = bpy.data.objects.new(name, curve)
    scene.collection.objects.link(obj)
    obj.data.materials.append(_material(f"{name}_Material", color))
    obj.location = (0.0, 0.0, 1.0)
    return obj


def _create_panel(scene, name):
    mesh = bpy.data.meshes.new(f"{name}_Mesh")
    mesh.from_pydata(
        [(-0.5, -0.5, 0.0), (0.5, -0.5, 0.0), (0.5, 0.5, 0.0), (-0.5, 0.5, 0.0)],
        [],
        [(0, 1, 2, 3)],
    )
    mesh.materials.append(_material(f"{name}_Material", (0.035, 0.075, 0.08, 1.0)))
    obj = bpy.data.objects.new(name, mesh)
    scene.collection.objects.link(obj)
    obj.location = (0.0, 0.0, 1.25)
    obj["ui_panel"] = True
    return obj


def _create_controller(scene):
    controller = bpy.data.objects.new("GameController", None)
    scene.collection.objects.link(controller)
    controller["data_dir"] = "deneme_verileri/veri_1"
    controller.empty_display_size = 0.5

    bpy.context.view_layer.objects.active = controller
    controller.select_set(True)
    print("Adding logic sensor...", flush=True)
    bpy.ops.logic.sensor_add(type="ALWAYS", name="EveryLogicTick", object=controller.name)
    print("Adding Python controller...", flush=True)
    bpy.ops.logic.controller_add(type="PYTHON", name="RunGame", object=controller.name)

    sensor = controller.game.sensors["EveryLogicTick"]
    python_controller = controller.game.controllers["RunGame"]
    print("Linking logic bricks...", flush=True)
    sensor.link(python_controller)
    sensor.use_pulse_true_level = True
    print("Configuring Python controller...", flush=True)
    python_controller.mode = "SCRIPT"
    controller_script = bpy.data.texts.new("RunGameText")
    controller_script.write(
        "import os, sys\n"
        "import bge\n"
        "project_dir = bge.logic.expandPath('//')\n"
        "if project_dir not in sys.path:\n"
        "    sys.path.insert(0, project_dir)\n"
        "import oyun_bge\n"
        "oyun_bge.main()\n"
    )
    python_controller.text = controller_script
    controller.select_set(False)
    return controller


def _route_tiles(route):
    tiles = set()
    for start, end in zip(route, route[1:]):
        length = ((end[0] - start[0]) ** 2 + (end[1] - start[1]) ** 2) ** 0.5
        steps = max(1, int(length + 0.999999))
        for index in range(steps):
            ratio = (index + 0.5) / steps
            tiles.add(
                (
                    round(start[0] + (end[0] - start[0]) * ratio, 3),
                    round(start[1] + (end[1] - start[1]) * ratio, 3),
                )
            )
    for point in route:
        tiles.add((round(point[0], 3), round(point[1], 3)))
    return tiles


def _preview_object(scene, template_name, index, position, z):
    source = bpy.data.objects[template_name]
    obj = bpy.data.objects.new(f"Preview_{template_name}_{index}", source.data)
    scene.collection.objects.link(obj)
    obj.location = (float(position[0]), float(position[1]), z)
    obj["preview"] = True
    return obj


def _create_preview(scene):
    level_path = Path(bpy.path.abspath("//")) / "deneme_verileri" / "veri_1" / "seviye.json"
    with level_path.open("r", encoding="utf-8-sig") as file:
        level = json.load(file)
    route = level["yol"]
    slots = level["yuvalar"]

    path_tiles = _route_tiles(route)
    for index, position in enumerate(sorted(path_tiles)):
        _preview_object(scene, "Sprite_PathTile", index, position, 0.04)
    for slot_number, position in enumerate(slots, start=1):
        marker = _preview_object(scene, "Sprite_Slot", slot_number, position, 0.12)
        marker["yuva_no"] = slot_number
    _preview_object(scene, "Sprite_Samovar", 0, route[-1], 0.18)
    points = route + slots
    bounds = (
        int(min(point[0] for point in points)) - 2,
        int(max(point[0] for point in points)) + 2,
        int(min(point[1] for point in points)) - 2,
        int(max(point[1] for point in points)) + 2,
    )
    index = 0
    for x in range(bounds[0], bounds[1] + 1, 3):
        for y in range(bounds[2], bounds[3] + 1, 3):
            near_route = any(
                (x - path_x) ** 2 + (y - path_y) ** 2 < 2.2
                for path_x, path_y in path_tiles
            )
            near_slot = any((x - slot[0]) ** 2 + (y - slot[1]) ** 2 < 2.0 for slot in slots)
            if not near_route and not near_slot:
                _preview_object(scene, "Sprite_Tree", index, (x, y), 0.08)
                index += 1

    min_x = min(point[0] for point in points)
    max_x = max(point[0] for point in points)
    min_y = min(point[1] for point in points)
    max_y = max(point[1] for point in points)
    camera = scene.camera
    camera.location = ((min_x + max_x) / 2.0, (min_y + max_y + 3.0) / 2.0, 35.0)
    camera.data.ortho_scale = max(max_x - min_x + 3.0, (max_y - min_y + 5.0) * 4.0 / 3.0) * 1.08
    bpy.data.objects["HudText"].location = (min_x - 1.0, max_y + 2.1, 1.5)
    bpy.data.objects["StatusText"].location = (min_x - 1.0, max_y + 1.3, 1.5)
    bpy.data.objects["HelpText"].location = (min_x - 1.0, min_y - 2.3, 1.5)
    panel_width = max(max_x - min_x + 4.0, 12.0)
    hud_panel = bpy.data.objects["HudPanel"]
    hud_panel.location = ((min_x + max_x) / 2.0, max_y + 1.75, 1.25)
    hud_panel.scale = (panel_width, 2.5, 1.0)
    help_panel = bpy.data.objects["HelpPanel"]
    help_panel.location = ((min_x + max_x) / 2.0, min_y - 2.0, 1.25)
    help_panel.scale = (panel_width, 1.1, 1.0)

    screen = bpy.context.screen
    if screen is not None:
        for area in screen.areas:
            if area.type == "VIEW_3D":
                area.spaces.active.region_3d.view_perspective = "CAMERA"


def build():
    scene = bpy.context.scene
    scene.render.engine = "BLENDER_EEVEE"
    scene.world.color = (0.12, 0.22, 0.14)

    print("Preparing scene...", flush=True)
    previous_templates = bpy.data.collections.get("TEMPLATES_DISABLED")
    if previous_templates is not None:
        bpy.data.collections.remove(previous_templates, do_unlink=True)
    for obj in list(bpy.data.objects):
        bpy.data.objects.remove(obj, do_unlink=True)

    scene = bpy.context.scene
    _create_ground(scene)
    print("Created ground.", flush=True)
    _create_camera(scene)
    print("Created camera.", flush=True)
    _create_light(scene)
    print("Created lighting.", flush=True)
    _create_text(scene, "HudText", "PARA 0   CAY 0   TICK 0", (0.98, 0.95, 0.84, 1.0), 0.64)
    _create_text(scene, "StatusText", "KULE: SIMIT   |   HAZIR", (1.0, 0.82, 0.35, 1.0), 0.48)
    _create_text(scene, "HelpText", "1 SIMIT   2 CAYDANLIK   3 LOKUM   |   YUVA SECMEK ICIN TIKLA   |   SPACE/ENTER: BASLAT",
                 (0.98, 0.96, 0.88, 1.0), 0.34)
    _create_panel(scene, "HudPanel")
    _create_panel(scene, "HelpPanel")

    templates = bpy.data.collections.new("TEMPLATES_DISABLED")
    scene.collection.children.link(templates)
    templates.hide_viewport = True
    for name, rows in SPRITES.items():
        _pixel_mesh(name, rows, templates, collision=name == "Sprite_Slot")

    print("Created sprite templates.", flush=True)
    _create_preview(scene)
    print("Created level preview.", flush=True)
    _create_controller(scene)
    print("Created game controller.", flush=True)
    bpy.ops.wm.save_as_mainfile(filepath=bpy.path.abspath("//oyun.blend"))
    print("Created oyun.blend with pixel-art templates and an UPBGE Python controller.")


if __name__ == "__main__":
    build()
