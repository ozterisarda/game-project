import json
import tempfile
import unittest
from pathlib import Path

import kurallar


ROOT = Path(__file__).resolve().parents[1]
DEMO = ROOT / "deneme_verileri" / "veri_1"


class RulesTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.level = kurallar.seviye_oku(DEMO / "seviye.json")
        cls.settings = kurallar.ayarlari_oku(DEMO / "ayarlar.json")

    def test_route_position_interpolates_by_distance(self):
        self.assertEqual(kurallar.konum_hesapla([[0, 0], [3, 0], [3, 4]], 5), (3.0, 2.0))
        self.assertEqual(kurallar.konum_hesapla([[0, 0], [3, 0]], 20), (3.0, 0.0))

    def test_target_tie_prefers_the_lower_alien_id(self):
        level = {"yol": [[0, 0], [10, 0]], "yuvalar": [[5, 1]], "para": 100, "cay": 10}
        state = kurallar.yeni_oyun(level, self.settings, [])
        state["kuleler"][1] = {"yuva_no": 1, "tip": "simit", "son_atisa": None}
        alien = {
            "tip": "yesil",
            "can": 10,
            "zirh": 0,
            "odul": 5,
            "hiz": 1.0,
            "ilerleme": 5.0,
            "yavaslatma_kalan": 0,
        }
        state["uzaylilar"] = [dict(alien, id=2), dict(alien, id=1)]

        self.assertEqual(kurallar.hedef_sec(state, 1)["id"], 1)

    def test_wave_reader_skips_unknown_shape_and_invalid_counts(self):
        records = [
            {"tick": 0, "tip": [], "adet": 1, "aralik": 1},
            {"tick": 0, "tip": "yesil", "adet": 0, "aralik": 1},
        ]
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "dalgalar.json"
            path.write_text(json.dumps(records), encoding="utf-8")
            valid, errors = kurallar.dalgalari_oku(path, self.settings)

        self.assertEqual(valid, [])
        self.assertEqual(errors, [(1, "bilinmeyen tip"), (2, "gecersiz sayi")])

    def test_command_lines_keep_physical_numbers_and_ignore_invalid_tick_order(self):
        contents = "\n0 KUR 1 simit\n2 KUR 1 unknown\n1 KUR 2 simit\n"
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "hamleler.txt"
            path.write_text(contents, encoding="utf-8")
            moves, errors = kurallar.hamleleri_oku(path, self.level, self.settings)

        self.assertEqual([move["tick"] for move in moves], [0, 1])
        self.assertEqual(errors, [(3, "bilinmeyen kule")])

    def test_area_tower_does_not_hit_an_alien_outside_its_range(self):
        settings = json.loads(json.dumps(self.settings))
        settings["kuleler"]["caydanlik"].update(
            {"menzil": 2.0, "alan": 1.6, "hasar": 2, "bekleme": 1}
        )
        level = {
            "yol": [[0, 0], [10, 0]],
            "yuvalar": [[0, 0]],
            "para": 100,
            "cay": 10,
        }
        state = kurallar.yeni_oyun(level, settings, [])
        state["kuleler"][1] = {"yuva_no": 1, "tip": "caydanlik", "son_atisa": None}
        alien_template = {
            "tip": "yesil",
            "can": 20,
            "zirh": 0,
            "odul": 5,
            "hiz": 1.0,
            "yavaslatma_kalan": 0,
        }
        state["uzaylilar"] = [
            dict(alien_template, id=1, ilerleme=1.0),
            dict(alien_template, id=2, ilerleme=2.5),
        ]

        kurallar.tick_ilerlet(state, [])

        aliens = {alien["id"]: alien for alien in state["uzaylilar"]}
        self.assertEqual(aliens[1]["can"], 18)
        self.assertEqual(aliens[2]["can"], 20)

    def test_simulation_stops_after_tick_1999(self):
        settings = json.loads(json.dumps(self.settings))
        settings["dusmanlar"]["yesil"]["hiz"] = 0.1
        level = {"yol": [[0, 0], [300, 0]], "yuvalar": [[1, 1]], "para": 0, "cay": 10}
        result, _log = kurallar.oyunu_oynat(
            level,
            settings,
            [{"tick": 0, "tip": "yesil", "adet": 1, "aralik": 1}],
            [],
            {"hamle": [], "dalga": []},
        )

        self.assertEqual((result["durum"], result["tick"]), ("SURE_DOLDU", 1999))


if __name__ == "__main__":
    unittest.main()
