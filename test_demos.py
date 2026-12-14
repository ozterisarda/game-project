"""Run every supplied demo level and verify its generated result and log."""

import json
import subprocess
import sys
import tempfile
from pathlib import Path


ROOT = Path(__file__).resolve().parent
DEMO_ROOT = ROOT / "deneme_verileri"


def main() -> int:
    demo_directories = sorted(path for path in DEMO_ROOT.iterdir() if path.is_dir())
    if not demo_directories:
        print(f"No demo levels found in {DEMO_ROOT}", file=sys.stderr)
        return 1

    with tempfile.TemporaryDirectory(prefix="cay-garden-demos-") as temporary_directory:
        output_root = Path(temporary_directory)
        for demo in demo_directories:
            result_path = output_root / f"{demo.name}-sonuc.json"
            log_path = output_root / f"{demo.name}-log.csv"
            subprocess.run(
                [
                    sys.executable,
                    str(ROOT / "kurallar.py"),
                    str(demo),
                    str(result_path),
                    "--log",
                    str(log_path),
                ],
                cwd=ROOT,
                check=True,
            )

            result = json.loads(result_path.read_text(encoding="utf-8"))
            if result["durum"] != "KAZANDI":
                print(f"{demo.name}: expected KAZANDI, got {result['durum']}", file=sys.stderr)
                return 1
            if not log_path.is_file():
                print(f"{demo.name}: event log was not created", file=sys.stderr)
                return 1

            print(f"{demo.name}: {result['durum']} (tick {result['tick']})")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
