"""Pure-Python rules and simulation for Aliens in the Tea Garden."""

from __future__ import annotations

import argparse
import csv
import json
import math
import re
from copy import deepcopy
from pathlib import Path
from typing import Any


ALIEN_TYPES = ("yesil", "ufo", "robot")
TOWER_TYPES = ("simit", "caydanlik", "lokum")
MAX_TICKS = 2000


def _read_json(path: str | Path) -> Any:
    try:
        with Path(path).open("r", encoding="utf-8-sig") as file:
            return json.load(file)
    except json.JSONDecodeError as error:
        raise ValueError(f"Invalid JSON in {path}: {error}") from error


def _is_number(value: Any) -> bool:
    return isinstance(value, (int, float)) and not isinstance(value, bool) and math.isfinite(value)


def _is_int(value: Any) -> bool:
    return type(value) is int


def _require_int(value: Any, name: str, minimum: int | None = None) -> None:
    if not _is_int(value) or (minimum is not None and value < minimum):
        suffix = f" >= {minimum}" if minimum is not None else ""
        raise ValueError(f"{name} must be an integer{suffix}")


def _require_number(value: Any, name: str, minimum: float | None = None) -> None:
    if not _is_number(value) or (minimum is not None and value < minimum):
        suffix = f" >= {minimum}" if minimum is not None else ""
        raise ValueError(f"{name} must be a finite number{suffix}")


def _require_object(value: Any, name: str) -> dict[str, Any]:
    if not isinstance(value, dict):
        raise ValueError(f"{name} must be a JSON object")
    return value


def _validate_point_list(value: Any, name: str, minimum_length: int) -> list[list[float]]:
    if not isinstance(value, list) or len(value) < minimum_length:
        raise ValueError(f"{name} must contain at least {minimum_length} points")
    points = []
    for index, point in enumerate(value, start=1):
        if (
            not isinstance(point, (list, tuple))
            or len(point) != 2
            or not all(_is_number(coordinate) for coordinate in point)
        ):
            raise ValueError(f"{name} point {index} must contain two finite coordinates")
        points.append([float(point[0]), float(point[1])])
    return points


def seviye_oku(yol: str | Path) -> dict[str, Any]:
    """Load a level and validate its route, slots, starting money, and tea."""
    data = _require_object(_read_json(yol), "level")
    required = ("yol", "yuvalar", "para", "cay")
    missing = [key for key in required if key not in data]
    if missing:
        raise ValueError(f"Level is missing fields: {', '.join(missing)}")

    route = _validate_point_list(data["yol"], "yol", 2)
    slots = _validate_point_list(data["yuvalar"], "yuvalar", 1)
    _require_int(data["para"], "para", 0)
    _require_int(data["cay"], "cay", 0)

    result = deepcopy(data)
    result["yol"] = route
    result["yuvalar"] = slots
    return result


def ayarlari_oku(yol: str | Path) -> dict[str, Any]:
    """Load alien and tower settings used by the simulation."""
    data = _require_object(_read_json(yol), "settings")
    for section in ("dusmanlar", "kuleler"):
        if section not in data or not isinstance(data[section], dict):
            raise ValueError(f"Settings must contain an object named {section}")

    for alien_type in ALIEN_TYPES:
        alien = data["dusmanlar"].get(alien_type)
        if not isinstance(alien, dict):
            raise ValueError(f"Missing alien settings: {alien_type}")
        for key in ("can", "zirh", "odul"):
            _require_int(alien.get(key), f"dusmanlar.{alien_type}.{key}", 0)
        _require_number(alien.get("hiz"), f"dusmanlar.{alien_type}.hiz", 0.000001)

    for tower_type in TOWER_TYPES:
        tower = data["kuleler"].get(tower_type)
        if not isinstance(tower, dict):
            raise ValueError(f"Missing tower settings: {tower_type}")
        for key in ("maliyet", "hasar"):
            _require_int(tower.get(key), f"kuleler.{tower_type}.{key}", 0)
        _require_int(tower.get("bekleme"), f"kuleler.{tower_type}.bekleme", 1)
        _require_number(tower.get("menzil"), f"kuleler.{tower_type}.menzil", 0)
        if tower_type == "caydanlik":
            _require_number(tower.get("alan"), "kuleler.caydanlik.alan", 0)
        if tower_type == "lokum":
            _require_int(tower.get("yavaslatma"), "kuleler.lokum.yavaslatma", 1)

    return deepcopy(data)


def dalgalari_oku(
    yol: str | Path, ayarlar: dict[str, Any]
) -> tuple[list[dict[str, Any]], list[tuple[int, str]]]:
    """Read valid wave records, reporting and skipping malformed records."""
    records = _read_json(yol)
    if not isinstance(records, list):
        raise ValueError("dalgalar.json must contain a list")

    valid: list[dict[str, Any]] = []
    errors: list[tuple[int, str]] = []
    known_types = ayarlar["dusmanlar"]
    required = ("tick", "tip", "adet", "aralik")

    for number, record in enumerate(records, start=1):
        if not isinstance(record, dict) or any(key not in record for key in required):
            errors.append((number, "eksik alan"))
            continue
        if not isinstance(record["tip"], str) or record["tip"] not in known_types:
            errors.append((number, "bilinmeyen tip"))
            continue
        if (
            not _is_int(record["tick"])
            or record["tick"] < 0
            or not _is_int(record["adet"])
            or record["adet"] < 1
            or not _is_int(record["aralik"])
            or record["aralik"] < 1
        ):
            errors.append((number, "gecersiz sayi"))
            continue
        valid.append({key: record[key] for key in required})

    return valid, errors


def _parse_integer(token: str) -> int | None:
    if not re.fullmatch(r"[+-]?\d+", token):
        return None
    return int(token)


def hamleleri_oku(
    yol: str | Path, seviye: dict[str, Any], ayarlar: dict[str, Any]
) -> tuple[list[dict[str, Any]], list[tuple[int, str]]]:
    """Read valid KUR commands, preserving physical line numbers for errors."""
    valid: list[dict[str, Any]] = []
    errors: list[tuple[int, str]] = []
    previous_tick: int | None = None

    with Path(yol).open("r", encoding="utf-8-sig") as file:
        for line_number, raw_line in enumerate(file, start=1):
            tokens = raw_line.split()
            if not tokens:
                continue

            if len(tokens) >= 2 and tokens[1] != "KUR":
                errors.append((line_number, "bilinmeyen komut"))
                continue
            if len(tokens) < 4:
                errors.append((line_number, "eksik parametre"))
                continue
            if len(tokens) > 4:
                errors.append((line_number, "fazla parametre"))
                continue

            tick = _parse_integer(tokens[0])
            slot_number = _parse_integer(tokens[2])
            if tick is None or tick < 0 or slot_number is None or slot_number < 0:
                errors.append((line_number, "gecersiz sayi"))
                continue

            tower_type = tokens[3]
            if tower_type not in ayarlar["kuleler"]:
                errors.append((line_number, "bilinmeyen kule"))
                continue
            if slot_number < 1 or slot_number > len(seviye["yuvalar"]):
                errors.append((line_number, "gecersiz yuva"))
                continue
            if previous_tick is not None and tick < previous_tick:
                errors.append((line_number, "sira hatasi"))
                continue

            valid.append(
                {
                    "tick": tick,
                    "yuva_no": slot_number,
                    "tip": tower_type,
                    "satir": line_number,
                }
            )
            previous_tick = tick

    return valid, errors


def yeni_oyun(
    seviye: dict[str, Any], ayarlar: dict[str, Any], dalgalar: list[dict[str, Any]]
) -> dict[str, Any]:
    """Create the mutable simulation state for one game."""
    return {
        "seviye": deepcopy(seviye),
        "ayarlar": deepcopy(ayarlar),
        "dalgalar": deepcopy(dalgalar),
        "dalgada_dogan": [0 for _ in dalgalar],
        "tick": 0,
        "para": seviye["para"],
        "cay": seviye["cay"],
        "uzaylilar": [],
        "kuleler": {},
        "sonraki_id": 1,
        "oldurulen": {alien_type: 0 for alien_type in ALIEN_TYPES},
        "basarisiz_hamleler": 0,
        "durum": "DEVAM",
    }


def kule_kur(durum: dict[str, Any], yuva_no: int, tip: str) -> str:
    """Attempt to build a tower and return the event name."""
    if tip not in durum["ayarlar"]["kuleler"]:
        return "BILINMEYEN_KULE"
    if not _is_int(yuva_no) or yuva_no < 1 or yuva_no > len(durum["seviye"]["yuvalar"]):
        return "GECERSIZ_YUVA"
    if yuva_no in durum["kuleler"]:
        durum["basarisiz_hamleler"] += 1
        return "YUVA_DOLU"

    settings = durum["ayarlar"]["kuleler"][tip]
    if durum["para"] < settings["maliyet"]:
        durum["basarisiz_hamleler"] += 1
        return "PARA_YETERSIZ"

    durum["para"] -= settings["maliyet"]
    durum["kuleler"][yuva_no] = {
        "yuva_no": yuva_no,
        "tip": tip,
        "son_atisa": None,
    }
    return "KURULDU"


def _segment_length(start: list[float], end: list[float]) -> float:
    return math.hypot(end[0] - start[0], end[1] - start[1])


def _path_length(route: list[list[float]]) -> float:
    return sum(_segment_length(route[index - 1], route[index]) for index in range(1, len(route)))


def konum_hesapla(yol: list[list[float]], ilerleme: float) -> tuple[float, float]:
    """Return the point at an accumulated Euclidean distance along a route."""
    if not yol:
        raise ValueError("yol must contain at least one point")
    if not _is_number(ilerleme):
        raise ValueError("ilerleme must be a finite number")
    if ilerleme <= 0 or len(yol) == 1:
        return float(yol[0][0]), float(yol[0][1])

    remaining = float(ilerleme)
    for index in range(1, len(yol)):
        start = yol[index - 1]
        end = yol[index]
        length = _segment_length(start, end)
        if length == 0:
            continue
        if remaining <= length:
            ratio = remaining / length
            return (
                float(start[0] + (end[0] - start[0]) * ratio),
                float(start[1] + (end[1] - start[1]) * ratio),
            )
        remaining -= length

    return float(yol[-1][0]), float(yol[-1][1])


def _alien_position(durum: dict[str, Any], alien: dict[str, Any]) -> tuple[float, float]:
    return konum_hesapla(durum["seviye"]["yol"], alien["ilerleme"])


def _distance(first: tuple[float, float], second: tuple[float, float]) -> float:
    return math.hypot(first[0] - second[0], first[1] - second[1])


def hedef_sec(durum: dict[str, Any], yuva_no: int) -> dict[str, Any] | None:
    """Select the furthest living, unreached alien in a tower's range."""
    tower = durum["kuleler"].get(yuva_no)
    if tower is None:
        return None
    tower_settings = durum["ayarlar"]["kuleler"][tower["tip"]]
    slot = durum["seviye"]["yuvalar"][yuva_no - 1]
    candidates = []

    for alien in durum["uzaylilar"]:
        if alien["can"] <= 0 or alien["ilerleme"] >= _path_length(durum["seviye"]["yol"]):
            continue
        if _distance((float(slot[0]), float(slot[1])), _alien_position(durum, alien)) <= tower_settings["menzil"]:
            candidates.append(alien)

    if not candidates:
        return None
    return max(candidates, key=lambda alien: (alien["ilerleme"], -alien["id"]))


def hasar_hesapla(kule_ayari: dict[str, Any], uzayli: dict[str, Any], ayarlar: dict[str, Any]) -> int:
    """Calculate damage after applying the target alien's armor."""
    del ayarlar
    return max(1, int(kule_ayari["hasar"]) - int(uzayli["zirh"]))


def _event(tick: int, name: str, detail: str) -> dict[str, Any]:
    return {"tick": tick, "olay": name, "detay": detail}


def _spawn_for_tick(durum: dict[str, Any], tick: int, events: list[dict[str, Any]]) -> None:
    for index, wave in enumerate(durum["dalgalar"]):
        spawned = durum["dalgada_dogan"][index]
        if spawned >= wave["adet"] or tick < wave["tick"]:
            continue
        if (tick - wave["tick"]) % wave["aralik"] != 0:
            continue

        alien_settings = durum["ayarlar"]["dusmanlar"][wave["tip"]]
        alien = {
            "id": durum["sonraki_id"],
            "tip": wave["tip"],
            "can": alien_settings["can"],
            "zirh": alien_settings["zirh"],
            "odul": alien_settings["odul"],
            "hiz": alien_settings["hiz"],
            "ilerleme": 0.0,
            "yavaslatma_kalan": 0,
        }
        durum["uzaylilar"].append(alien)
        durum["sonraki_id"] += 1
        durum["dalgada_dogan"][index] += 1
        events.append(_event(tick, "DOGDU", f"id={alien['id']} tip={alien['tip']}"))


def _move_aliens(durum: dict[str, Any], tick: int) -> None:
    for alien in durum["uzaylilar"]:
        speed = alien["hiz"]
        if alien["yavaslatma_kalan"] > 0:
            speed *= 0.5
            alien["yavaslatma_kalan"] -= 1
        alien["ilerleme"] += speed


def _fire_towers(durum: dict[str, Any], tick: int, events: list[dict[str, Any]]) -> None:
    route_length = _path_length(durum["seviye"]["yol"])

    for slot_number in sorted(durum["kuleler"]):
        tower = durum["kuleler"][slot_number]
        tower_settings = durum["ayarlar"]["kuleler"][tower["tip"]]
        last_shot = tower["son_atisa"]
        if last_shot is not None and tick - last_shot < tower_settings["bekleme"]:
            continue

        target = hedef_sec(durum, slot_number)
        if target is None:
            continue

        targets = [target]
        if tower["tip"] == "caydanlik":
            target_position = _alien_position(durum, target)
            radius = tower_settings["alan"]
            slot = durum["seviye"]["yuvalar"][slot_number - 1]
            tower_position = (float(slot[0]), float(slot[1]))
            targets = [
                alien
                for alien in durum["uzaylilar"]
                if alien["can"] > 0
                and alien["ilerleme"] < route_length
                and _distance(tower_position, _alien_position(durum, alien))
                <= tower_settings["menzil"]
                and _distance(target_position, _alien_position(durum, alien)) <= radius
            ]

        for alien in targets:
            if alien["can"] <= 0 or alien["ilerleme"] >= route_length:
                continue
            damage = hasar_hesapla(tower_settings, alien, durum["ayarlar"])
            alien["can"] -= damage
            if tower["tip"] == "lokum":
                alien["yavaslatma_kalan"] = max(
                    alien["yavaslatma_kalan"], tower_settings["yavaslatma"]
                )
            events.append(
                _event(
                    tick,
                    "VURDU",
                    f"kule={slot_number} hedef={alien['id']} hasar={damage}",
                )
            )

        tower["son_atisa"] = tick


def _remove_dead(durum: dict[str, Any], tick: int, events: list[dict[str, Any]]) -> None:
    alive = []
    for alien in durum["uzaylilar"]:
        if alien["can"] <= 0:
            durum["para"] += alien["odul"]
            durum["oldurulen"][alien["tip"]] = durum["oldurulen"].get(alien["tip"], 0) + 1
            events.append(_event(tick, "OLDU", f"id={alien['id']} odul={alien['odul']}"))
        else:
            alive.append(alien)
    durum["uzaylilar"] = alive


def _remove_reached(durum: dict[str, Any], tick: int, events: list[dict[str, Any]]) -> None:
    route_length = _path_length(durum["seviye"]["yol"])
    still_on_route = []
    for alien in durum["uzaylilar"]:
        if alien["ilerleme"] >= route_length:
            durum["cay"] = max(0, durum["cay"] - 1)
            events.append(_event(tick, "ULASTI", f"id={alien['id']} cay={durum['cay']}"))
        else:
            still_on_route.append(alien)
    durum["uzaylilar"] = still_on_route


def tick_ilerlet(durum: dict[str, Any], hamleler: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Apply one complete tick in the six assignment-defined phases."""
    if durum["durum"] != "DEVAM":
        return []

    tick = durum["tick"]
    events: list[dict[str, Any]] = []

    for move in hamleler:
        if move["tick"] != tick:
            continue
        result = kule_kur(durum, move["yuva_no"], move["tip"])
        events.append(_event(tick, result, f"yuva={move['yuva_no']} kule={move['tip']}"))

    _spawn_for_tick(durum, tick, events)
    _move_aliens(durum, tick)
    _fire_towers(durum, tick, events)
    _remove_dead(durum, tick, events)
    _remove_reached(durum, tick, events)
    oyun_durumu_guncelle(durum)
    return events


def _waves_finished(durum: dict[str, Any]) -> bool:
    return all(
        spawned >= wave["adet"]
        for spawned, wave in zip(durum["dalgada_dogan"], durum["dalgalar"])
    )


def oyun_durumu_guncelle(durum: dict[str, Any]) -> str:
    """Apply the documented end-of-tick priority and return the game status."""
    if durum["durum"] != "DEVAM":
        return durum["durum"]
    if durum["cay"] <= 0:
        durum["durum"] = "KAYBETTI"
    elif _waves_finished(durum) and not durum["uzaylilar"]:
        durum["durum"] = "KAZANDI"
    elif durum["tick"] >= MAX_TICKS - 1:
        durum["durum"] = "SURE_DOLDU"
    return durum["durum"]


def _result(durum: dict[str, Any], errors: dict[str, list[Any]]) -> dict[str, Any]:
    return {
        "durum": durum["durum"],
        "tick": durum["tick"],
        "para": durum["para"],
        "cay": durum["cay"],
        "oldurulen": {alien_type: durum["oldurulen"].get(alien_type, 0) for alien_type in ALIEN_TYPES},
        "kurulan_kuleler": {
            str(slot_number): tower["tip"]
            for slot_number, tower in sorted(durum["kuleler"].items())
        },
        "basarisiz_hamleler": durum["basarisiz_hamleler"],
        "hatali_hamleler": [list(error) for error in errors.get("hamle", [])],
        "hatali_dalgalar": [list(error) for error in errors.get("dalga", [])],
    }


def oyunu_oynat(
    seviye: dict[str, Any],
    ayarlar: dict[str, Any],
    dalgalar: list[dict[str, Any]],
    hamleler: list[dict[str, Any]],
    hatalar: dict[str, list[Any]],
) -> tuple[dict[str, Any], list[dict[str, Any]]]:
    """Run ticks until defeat, victory, or the 2000-tick time limit."""
    state = yeni_oyun(seviye, ayarlar, dalgalar)
    log: list[dict[str, Any]] = []

    for tick in range(MAX_TICKS):
        state["tick"] = tick
        log.extend(tick_ilerlet(state, hamleler))
        if state["durum"] != "DEVAM":
            break

    return _result(state, hatalar), log


def _round_json_numbers(value: Any) -> Any:
    if isinstance(value, float):
        return round(value, 2)
    if isinstance(value, list):
        return [_round_json_numbers(item) for item in value]
    if isinstance(value, dict):
        return {key: _round_json_numbers(item) for key, item in value.items()}
    return value


def sonuc_yaz(sonuc: dict[str, Any], yol: str | Path) -> None:
    """Write a JSON result, rounding floating-point values to two decimals."""
    with Path(yol).open("w", encoding="utf-8", newline="\n") as file:
        json.dump(_round_json_numbers(sonuc), file, ensure_ascii=False, indent=2)
        file.write("\n")


def log_yaz(log: list[dict[str, Any]], yol: str | Path) -> None:
    """Write the event log as UTF-8 CSV with tick, event, and detail columns."""
    with Path(yol).open("w", encoding="utf-8-sig", newline="") as file:
        writer = csv.writer(file)
        writer.writerow(("tick", "olay", "detay"))
        for event in log:
            writer.writerow((event["tick"], event["olay"], event["detay"]))


def _run_cli(arguments: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Run an Aliens in the Tea Garden level.")
    parser.add_argument("veri_klasoru", help="Folder containing the four input files")
    parser.add_argument("sonuc", nargs="?", default="sonuc.json", help="Result JSON path")
    parser.add_argument("--log", default="log.csv", help="Event CSV path (default: log.csv)")
    args = parser.parse_args(arguments)

    folder = Path(args.veri_klasoru)
    level = seviye_oku(folder / "seviye.json")
    settings = ayarlari_oku(folder / "ayarlar.json")
    waves, wave_errors = dalgalari_oku(folder / "dalgalar.json", settings)
    moves, move_errors = hamleleri_oku(folder / "hamleler.txt", level, settings)
    result, log = oyunu_oynat(
        level,
        settings,
        waves,
        moves,
        {"hamle": move_errors, "dalga": wave_errors},
    )
    sonuc_yaz(result, args.sonuc)
    log_yaz(log, args.log)
    print(f"{result['durum']} (tick {result['tick']}) -> {args.sonuc}, {args.log}")
    return 0


if __name__ == "__main__":
    raise SystemExit(_run_cli())
