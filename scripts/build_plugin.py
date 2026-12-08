"""Build the directory ZIP from the existing AlphAI plugin and these canonical skills."""

import argparse
import json
import tempfile
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

ROOT = Path(__file__).resolve().parents[1]


def resources(directory):
    for path in directory.rglob("*"):
        parts = path.relative_to(directory).parts
        if any(part.startswith(".") or part == "__pycache__" for part in parts):
            continue
        if path.is_file() and path.suffix not in {".pyc", ".pyo"}:
            yield path


def build(base, output):
    manifest = json.loads((base / "plugin.json").read_text(encoding="utf-8"))
    if manifest["name"] != "alphai":
        raise ValueError("The base package must be the existing alphai plugin")
    files = {name: base / name for name in ("plugin.json", "mcp.json")}
    files["LICENSE"] = ROOT / "LICENSE"
    skills = ROOT / "skills"
    for directory in ("assets", "skills"):
        for path in resources(base / directory):
            key = path.relative_to(base)
            if directory == "skills" and (skills / key.parts[1] / "SKILL.md").is_file():
                continue  # Replace a bundled skill and all of its old resources together.
            files[key.as_posix()] = path
    for skill in sorted(skills.glob("*/SKILL.md")):
        for path in resources(skill.parent):
            files[path.relative_to(ROOT).as_posix()] = path

    output.mkdir(parents=True, exist_ok=True)
    target = output / f"alphai-plugin-{manifest['version']}.zip"
    with tempfile.TemporaryDirectory(dir=output) as temp:
        staged = Path(temp) / target.name
        with ZipFile(staged, "w") as archive:
            for name, path in sorted(files.items()):
                entry = ZipInfo(name, date_time=(1980, 1, 1, 0, 0, 0))
                entry.create_system = 3
                entry.external_attr = 0o100644 << 16
                archive.writestr(entry, path.read_bytes(), compress_type=ZIP_DEFLATED)
        staged.replace(target)
    return target


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--base", type=Path, required=True, help="published plugin source directory with the release manifest")
    parser.add_argument("--output-dir", type=Path, default=ROOT / "dist")
    args = parser.parse_args()
    print(build(args.base, args.output_dir))
