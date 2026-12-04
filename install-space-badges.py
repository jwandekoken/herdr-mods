#!/usr/bin/env python3
"""Install or update the Space Badges sidebar in this computer's Herdr app.

Copies mods/spaces-badges into the Herdr home, checks it, and writes the
`custom` layout: the layout in use (or another one, with --base) with
its Spaces block set to this mod. Whatever it replaces is backed up first.
It needs only the Python standard library and `herdr-app`.
"""

import argparse
from datetime import datetime
import json
from pathlib import Path
import shutil
import subprocess
from tempfile import NamedTemporaryFile

MOD = "spaces-badges"
LAYOUT = "custom"
SOURCE = Path(__file__).resolve().parent / "mods" / MOD
# Herdr writes these beside a mod's code; they are not part of the mod.
GENERATED = {"gpui-kit.d.ts", "jsconfig.json"}


def walk(block):
    yield block
    for child in block.get("children", []):
        yield from walk(child)
    for child in block.get("floating", []):
        yield from walk(child)


def space_block(layout):
    """The layout's one Spaces block, still showing the shipped mod or this one."""
    matches = [block for block in walk(layout) if block.get("id") == "spaces"]
    if len(matches) != 1:
        raise SystemExit("The Spaces block changed. Inspect the base layout before installing.")
    return matches[0]


def badges_layout(layout):
    content = space_block(layout).get("content", {})
    props = content.get("props", {})
    if content.get("mod") == "sheet-side" and props.get("part") == "spaces":
        del props["part"]
        if not props:
            del content["props"]
        marks = layout.get("options", {}).get("space_marks", {})
        if any(choice.get("value") == "letter" for choice in marks.get("choices", [])):
            marks["default"] = "letter"
    elif content.get("mod") not in ("spaces", MOD):
        raise SystemExit("The Spaces block changed. Inspect the base layout before installing.")
    content["mod"] = MOD
    return layout


def current_layout(home):
    """The layout in use, so installing on top of the Tibia one keeps it."""
    name = None
    try:
        # The app's own report first; shared.json is the fallback when it is closed.
        result = subprocess.run(["herdr-app", "status"], capture_output=True, text=True, check=True)
        name = json.loads(result.stdout).get("layout")
    except (OSError, ValueError, subprocess.CalledProcessError):
        pass
    if not (isinstance(name, str) and (home / "layouts" / f"{name}.json").is_file()):
        try:
            name = json.loads((home / "shared.json").read_text()).get("layout")
        except (OSError, ValueError):
            return "main"
    return name if isinstance(name, str) and (home / "layouts" / f"{name}.json").is_file() else "main"


def write_json(path, value):
    with NamedTemporaryFile(mode="w", dir=path.parent, prefix=".spaces-badges-", delete=False) as file:
        json.dump(value, file, indent=2, ensure_ascii=False)
        file.write("\n")
    Path(file.name).replace(path)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--home", type=Path, default=Path.home() / ".config/herdr-app",
                        help="Herdr home (default: ~/.config/herdr-app)")
    parser.add_argument("--base", help="layout to build from (default: the layout in use)")
    args = parser.parse_args()
    home = args.home

    if not shutil.which("herdr-app"):
        raise SystemExit("herdr-app is not on PATH.")
    base_name = args.base or current_layout(home)
    base_file = home / "layouts" / f"{base_name}.json"
    if not base_file.is_file():
        raise SystemExit(f"{base_file} is missing. Start Herdr once, or pass a shipped --base.")
    # Fail on a changed layout before anything is written.
    layout = badges_layout(json.loads(base_file.read_text()))

    # Checked here, so a broken copy never replaces a working one.
    subprocess.run(["herdr-app", "check", str(SOURCE)], check=True)

    stamp = datetime.now().strftime("%Y%m%d-%H%M%S-%f")
    # Backups stay outside mods/, where Herdr would load them as mods.
    backup = home / "backups" / f"{MOD}-{stamp}"
    target = home / "mods" / MOD
    layout_file = home / "layouts" / f"{LAYOUT}.json"
    if target.exists():
        shutil.copytree(target, backup / MOD)
    if layout_file.exists():
        backup.mkdir(parents=True, exist_ok=True)
        shutil.copy2(layout_file, backup / layout_file.name)

    target.mkdir(parents=True, exist_ok=True)
    # Code last: Herdr reloads the mod while files arrive.
    paths = sorted((path for path in SOURCE.iterdir()
                    if not path.name.startswith(".") and path.name not in GENERATED),
                   key=lambda path: path.name == "main.js")
    for path in paths:
        if path.is_dir():
            shutil.rmtree(target / path.name, ignore_errors=True)
            shutil.copytree(path, target / path.name)
        else:
            shutil.copy2(path, target / path.name)
    write_json(layout_file, layout)

    if backup.exists():
        print(f"Previous files saved in {backup}")
    print("Installed. Switch to it with:\n"
          f"  herdr-app do layout.switch '{{\"name\":\"{LAYOUT}\"}}'")
    print(f"Built from the {base_name} layout.")


if __name__ == "__main__":
    main()
