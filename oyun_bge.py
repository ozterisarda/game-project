"""UPBGE runtime adapter. Game rules stay in kurallar.py."""

import math
import time
from pathlib import Path

import bge

from kurallar import (
    ayarlari_oku,
    dalgalari_oku,
    konum_hesapla,
    kule_kur,
    seviye_oku,
    tick_ilerlet,
    yeni_oyun,
)


TICK_SECONDS = 0.1
TOWER_KEYS = {
    bge.events.ONEKEY: "simit",
    bge.events.TWOKEY: "caydanlik",
    bge.events.THREEKEY: "lokum",
}
START_KEYS = (bge.events.SPACEKEY, bge.events.ENTERKEY, bge.events.PADENTER)
TOWER_SPRITES = {
    "simit": "Sprite_Simit",
    "caydanlik": "Sprite_Caydanlik",
    "lokum": "Sprite_Lokum",
}
ALIEN_SPRITES = {
    "yesil": "Sprite_Yesil",
    "ufo": "Sprite_UFO",
    "robot": "Sprite_Robot",
}

_runtime = None


class GameRuntime:
    def __init__(self, controller):
        self.owner = controller.owner
        self.scene = bge.logic.getCurrentScene()
        bge.render.showMouse(True)
        for game_object in list(self.scene.objects):
            if game_object.get("preview", False):
                game_object.endObject()
        self.base_path = Path(bge.logic.expandPath("//"))
        configured_path = Path(self.owner.get("data_dir", "deneme_verileri/veri_1"))
        self.data_path = configured_path if configured_path.is_absolute() else self.base_path / configured_path

        self.level = seviye_oku(self.data_path / "seviye.json")
        self.settings = ayarlari_oku(self.data_path / "ayarlar.json")
        self.waves, self.wave_errors = dalgalari_oku(
            self.data_path / "dalgalar.json", self.settings
        )
        self.state = yeni_oyun(self.level, self.settings, self.waves)
        self.selected_tower = "simit"
        self.started = False
        self.pending_moves = []
        self.enemy_objects = {}
        self.tower_objects = {}
        self.projectiles = []
        self.last_notice = ""
        self.accumulator = 0.0
        self.last_frame = time.monotonic()
        if self.wave_errors:
            print(f"Skipped invalid wave records: {self.wave_errors}")

        self.camera = self.scene.active_camera
        self.hud = self.scene.objects["HudText"]
        self.help_text = self.scene.objects["HelpText"]
        self.status_text = self.scene.objects["StatusText"]
        scene_objects = {game_object.name: game_object for game_object in self.scene.objects}
        self.hud_panel = scene_objects.get("HudPanel")
        self.help_panel = scene_objects.get("HelpPanel")
        self.projectile_template = (
            "Sprite_Projectile" if "Sprite_Projectile" in scene_objects else "Sprite_Lokum"
        )
        self._frame_camera()
        self._build_level()
        self._set_text(self.help_text, "1 SIMIT   2 CAYDANLIK   3 LOKUM   |   YUVA SECMEK ICIN TIKLA")
        self._refresh_hud()

    def _frame_camera(self):
        points = self.level["yol"] + self.level["yuvalar"]
        min_x = min(point[0] for point in points)
        max_x = max(point[0] for point in points)
        min_y = min(point[1] for point in points)
        max_y = max(point[1] for point in points)
        width = max(max_x - min_x, 4.0) + 3.0
        height = max(max_y - min_y, 4.0) + 5.0
        aspect = 4.0 / 3.0
        self.camera.ortho_scale = max(width, height * aspect) * 1.08
        self.camera.worldPosition = (
            (min_x + max_x) / 2.0,
            (min_y + max_y + 3.0) / 2.0,
            35.0,
        )
        self.hud.blenderObject.data.size = 0.64
        self.status_text.blenderObject.data.size = 0.48
        self.help_text.blenderObject.data.size = 0.34
        self.hud.worldPosition = (min_x - 1.0, max_y + 2.1, 1.5)
        self.help_text.worldPosition = (min_x - 1.0, min_y - 2.3, 1.5)
        self.status_text.worldPosition = (min_x - 1.0, max_y + 1.3, 1.5)
        panel_width = max(max_x - min_x + 4.0, 12.0)
        center_x = (min_x + max_x) / 2.0
        if self.hud_panel is not None:
            self.hud_panel.worldPosition = (center_x, max_y + 1.75, 1.25)
            self.hud_panel.worldScale = (panel_width, 2.5, 1.0)
        if self.help_panel is not None:
            self.help_panel.worldPosition = (center_x, min_y - 2.0, 1.25)
            self.help_panel.worldScale = (panel_width, 1.1, 1.0)

    def _add_object(self, template, position, z):
        game_object = self.scene.addObject(template, self.owner, 0)
        game_object.worldPosition = (float(position[0]), float(position[1]), z)
        return game_object

    def _build_level(self):
        route = self.level["yol"]
        path_tiles = set()
        for start, end in zip(route, route[1:]):
            length = ((end[0] - start[0]) ** 2 + (end[1] - start[1]) ** 2) ** 0.5
            steps = max(1, int(length + 0.999999))
            for index in range(steps):
                ratio = (index + 0.5) / steps
                path_tiles.add(
                    (
                        round(start[0] + (end[0] - start[0]) * ratio, 3),
                        round(start[1] + (end[1] - start[1]) * ratio, 3),
                    )
                )
        for point in route:
            path_tiles.add((round(point[0], 3), round(point[1], 3)))

        for position in sorted(path_tiles):
            self._add_object("Sprite_PathTile", position, 0.04)

        for slot_number, position in enumerate(self.level["yuvalar"], start=1):
            marker = self._add_object("Sprite_Slot", position, 0.12)
            marker["yuva_no"] = slot_number

        self._add_object("Sprite_Samovar", route[-1], 0.18)
        self._build_garden_details(path_tiles)

    def _build_garden_details(self, path_tiles):
        points = self.level["yol"] + self.level["yuvalar"]
        min_x = int(min(point[0] for point in points)) - 2
        max_x = int(max(point[0] for point in points)) + 2
        min_y = int(min(point[1] for point in points)) - 2
        max_y = int(max(point[1] for point in points)) + 2
        slots = self.level["yuvalar"]

        for x in range(min_x, max_x + 1, 3):
            for y in range(min_y, max_y + 1, 3):
                near_route = any(
                    (x - path_x) ** 2 + (y - path_y) ** 2 < 2.2
                    for path_x, path_y in path_tiles
                )
                near_slot = any((x - slot[0]) ** 2 + (y - slot[1]) ** 2 < 2.0 for slot in slots)
                if not near_route and not near_slot:
                    self._add_object("Sprite_Tree", (x, y), 0.08)

    def _pressed(self, key):
        input_event = bge.logic.keyboard.inputs.get(key)
        return input_event is not None and input_event.activated

    def _handle_input(self):
        for key, tower_type in TOWER_KEYS.items():
            if self._pressed(key):
                self.selected_tower = tower_type

        if self._pressed(bge.events.RKEY):
            reset()
            self.scene.restart()
            return True

        if not self.started and any(self._pressed(key) for key in START_KEYS):
            self.started = True
            self.accumulator = 0.0
            self.last_frame = time.monotonic()
            self.last_notice = "OYUN BASLADI"

        mouse = bge.logic.mouse
        mouse_input = mouse.inputs.get(bge.events.LEFTMOUSE)
        if mouse_input is None or not mouse_input.activated:
            return False

        x, y = mouse.position
        slot = self.camera.getScreenRay(x, y, 1000, "yuva_no")
        if slot is None:
            return False
        slot_number = slot.get("yuva_no")
        if slot_number is None:
            return False
        self.pending_moves.append(
            {
                "tick": self.state["tick"],
                "yuva_no": int(slot_number),
                "tip": self.selected_tower,
            }
        )
        return False

    def _apply_prestart_builds(self):
        for move in self.pending_moves:
            self.last_notice = kule_kur(
                self.state, move["yuva_no"], move["tip"]
            )
        self.pending_moves.clear()
        self._sync_objects()

    def _spawn_projectiles(self, events, positions_before):
        spawned_types = {}
        for event in events:
            if event["olay"] != "DOGDU":
                continue
            details = dict(part.split("=", 1) for part in event["detay"].split())
            spawned_types[int(details["id"])] = details["tip"]

        for event in events:
            if event["olay"] != "VURDU":
                continue
            details = dict(part.split("=", 1) for part in event["detay"].split())
            slot_number = int(details["kule"])
            alien_id = int(details["hedef"])
            alien = next(
                (item for item in self.state["uzaylilar"] if item["id"] == alien_id),
                None,
            )
            if alien is not None:
                target = konum_hesapla(self.level["yol"], alien["ilerleme"])
            elif alien_id in positions_before:
                target = positions_before[alien_id]
            else:
                alien_type = spawned_types[alien_id]
                speed = self.settings["dusmanlar"][alien_type]["hiz"]
                target = konum_hesapla(self.level["yol"], speed)

            start = self.level["yuvalar"][slot_number - 1]
            projectile = self._add_object(self.projectile_template, start, 0.62)
            projectile.worldScale = (0.28, 0.28, 0.28)
            self.projectiles.append(
                {
                    "object": projectile,
                    "start": (float(start[0]), float(start[1])),
                    "target": target,
                    "elapsed": 0.0,
                    "duration": 0.18,
                }
            )
            self.last_notice = f"ATIS K{slot_number} -> H{alien_id}"

    def _update_projectiles(self, delta):
        active = []
        for projectile in self.projectiles:
            projectile["elapsed"] += delta
            progress = min(projectile["elapsed"] / projectile["duration"], 1.0)
            start = projectile["start"]
            target = projectile["target"]
            height = 0.62 + 0.18 * math.sin(progress * math.pi)
            projectile["object"].worldPosition = (
                start[0] + (target[0] - start[0]) * progress,
                start[1] + (target[1] - start[1]) * progress,
                height,
            )
            if progress >= 1.0:
                projectile["object"].endObject()
            else:
                active.append(projectile)
        self.projectiles = active

    @staticmethod
    def _set_text(text_object, value):
        text_object.blenderObject.data.body = value

    def _next_wave_text(self):
        pending = []
        for index, wave in enumerate(self.waves):
            spawned = self.state["dalgada_dogan"][index]
            if spawned < wave["adet"]:
                next_tick = wave["tick"] + spawned * wave["aralik"]
                pending.append((next_tick, wave["tip"]))
        if not pending:
            return "DALGA: TAMAMLANDI"
        next_tick, alien_type = min(pending)
        return f"SONRAKI: {alien_type.upper()} @ {next_tick}"

    def _refresh_hud(self):
        self._set_text(
            self.hud,
            f"PARA {self.state['para']}   CAY {self.state['cay']}   TICK {self.state['tick']}",
        )
        self._set_text(
            self.status_text,
            f"KULE: {self.selected_tower.upper()}   |   "
            + (f"HAZIR / SPACE-ENTER" if not self.started else self._next_wave_text())
            + (f"   |   {self.last_notice}" if self.last_notice else "")
            + (f"   |   HATALI DALGA: {len(self.wave_errors)}" if self.wave_errors else ""),
        )
        if not self.started:
            self._set_text(
                self.help_text,
                "1 SIMIT   2 CAYDANLIK   3 LOKUM   |   YUVA SEC   |   SPACE/ENTER: BASLAT",
            )
        elif self.state["durum"] != "DEVAM":
            self._set_text(self.help_text, f"{self.state['durum']}   |   R: YENIDEN BASLAT")
        else:
            self._set_text(
                self.help_text,
                "1 SIMIT   2 CAYDANLIK   3 LOKUM   |   YUVA SEC   |   R: YENIDEN BASLAT",
            )

    def _sync_objects(self):
        active_ids = set()
        for alien in self.state["uzaylilar"]:
            alien_id = alien["id"]
            active_ids.add(alien_id)
            game_object = self.enemy_objects.get(alien_id)
            if game_object is None:
                game_object = self._add_object(ALIEN_SPRITES[alien["tip"]], (0, 0), 0.42)
                self.enemy_objects[alien_id] = game_object
            x, y = konum_hesapla(self.level["yol"], alien["ilerleme"])
            game_object.worldPosition = (x, y, 0.42)

        for alien_id in list(self.enemy_objects):
            if alien_id not in active_ids:
                self.enemy_objects.pop(alien_id).endObject()

        for slot_number, tower in self.state["kuleler"].items():
            if slot_number in self.tower_objects:
                continue
            position = self.level["yuvalar"][slot_number - 1]
            game_object = self._add_object(TOWER_SPRITES[tower["tip"]], position, 0.34)
            game_object.worldScale = (0.9, 0.9, 0.9)
            self.tower_objects[slot_number] = game_object

    def update(self):
        if self._handle_input():
            return
        now = time.monotonic()
        frame_delta = min(now - self.last_frame, 0.5)
        self.last_frame = now

        if not self.started:
            if self.pending_moves:
                self._apply_prestart_builds()
            self._update_projectiles(frame_delta)
            self._refresh_hud()
            return

        self.accumulator += frame_delta
        while self.accumulator >= TICK_SECONDS and self.state["durum"] == "DEVAM":
            positions_before = {
                alien["id"]: konum_hesapla(self.level["yol"], alien["ilerleme"])
                for alien in self.state["uzaylilar"]
            }
            events = tick_ilerlet(self.state, self.pending_moves)
            self.pending_moves = []
            notices = [
                event
                for event in events
                if event["olay"] in ("KURULDU", "YUVA_DOLU", "PARA_YETERSIZ")
            ]
            if notices:
                self.last_notice = notices[-1]["olay"]
            self._spawn_projectiles(events, positions_before)
            self._sync_objects()
            self.accumulator -= TICK_SECONDS
            if self.state["durum"] == "DEVAM":
                self.state["tick"] += 1
            self._refresh_hud()

        self._update_projectiles(frame_delta)
        if self.state["durum"] == "DEVAM":
            self._refresh_hud()


def main():
    global _runtime
    controller = bge.logic.getCurrentController()
    if _runtime is None:
        _runtime = GameRuntime(controller)
    _runtime.update()


def reset():
    global _runtime
    _runtime = None
