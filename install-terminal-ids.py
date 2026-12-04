#!/usr/bin/env python3
"""Add copyable hc addresses to Sheet pane headers in a personal layout,
and a popup (ctrl+shift+g) that goes to a terminal by its address."""

import argparse
from datetime import datetime
import json
import os
from pathlib import Path
import shutil
import subprocess
from tempfile import NamedTemporaryFile, TemporaryDirectory


SHEET_PANE = "sheet-pane"
TERMINAL_ID_PANE = "sheet-pane-terminal-ids"
FINDER = "terminal-finder"
FINDER_SOURCE = Path(__file__).resolve().parent / "mods" / FINDER
FINDER_KEY = "ctrl-shift-g"
FINDER_COMMAND = f"mod.open:{FINDER}"
# Herdr writes these beside a mod's code; they are not part of the mod.
GENERATED = ("gpui-kit.d.ts", "jsconfig.json")


def replace(source, before, after):
    if source.count(before) != 1:
        raise ValueError(f"expected one occurrence of {before.strip().splitlines()[0][:90]!r}")
    return source.replace(before, after, 1)


def patch_pane(source):
    source = replace(source, "theme, home }", "theme, home, notify }")
    return replace(source,
        "      .child(div().flex_none().truncate().max_w(260)",
        '''      .when(Boolean(p.terminal), el => el.child(div()
        .id(`ph-terminal-id-${pane}`)
        .flex_none().max_w(140).truncate().px(4).rounded(4)
        .text_color(t.dim).cursor_pointer()
        .hover(s => s.bg(t.hover).text_color(t.foreground))
        .tooltip(`Copy Herdr terminal ID (${p.terminal})`)
        .accessibility_label(`Copy Herdr terminal ID ${p.terminal}`)
        .on_click((_e, cx) => {
          cx.stop_propagation();
          cx.write_to_clipboard(p.terminal);
          notify({ title: "Terminal ID copied", body: p.terminal, timeout: 1600 });
        })
        .child(p.terminal)))
      .child(div().flex_none().truncate().max_w(260)''')


def blocks(block):
    yield block
    for key in ("children", "floating"):
        for child in block.get(key, []):
            yield from blocks(child)


def update_layout(layout):
    headers = []
    for block in blocks(layout):
        content = block.get("content", {})
        header = content.get("pane", {}).get("header", {}).get("content", {})
        if header.get("mod") in (SHEET_PANE, TERMINAL_ID_PANE):
            headers.append(header)
        # Restore stock tabs for layouts that ran the first Terminal IDs installer.
        if content.get("mod") == "sheet-tabs-terminal-ids":
            content["mod"] = "sheet-tabs"
    if not headers:
        raise ValueError("the layout must use a Sheet pane header")
    for header in headers:
        header["mod"] = TERMINAL_ID_PANE


def build_mod(stage, home):
    source = home / "mods" / SHEET_PANE
    target = stage / TERMINAL_ID_PANE
    shutil.copytree(source, target, ignore=shutil.ignore_patterns("*.d.ts", "jsconfig.json", "node_modules", ".DS_Store"))
    entry = target / "main.js"
    try:
        patched = patch_pane(entry.read_text())
    except ValueError as error:
        raise ValueError(f"the shipped {SHEET_PANE} view has changed: {error}") from error
    entry.write_text(f"// Derived from Herdr's shipped {SHEET_PANE} view (Apache-2.0).\n{patched}")
    manifest = target / "mod.json"
    settings = json.loads(manifest.read_text())
    settings["place"] = "none"
    settings["title"] = settings.get("title", SHEET_PANE) + " with terminal IDs"
    manifest.write_text(json.dumps(settings, ensure_ascii=False, indent=2) + "\n")
    return target


def write_json(path, value):
    with NamedTemporaryFile(mode="w", dir=path.parent, prefix=".terminal-ids-", delete=False) as out:
        json.dump(value, out, ensure_ascii=False, indent=2)
        out.write("\n")
    Path(out.name).replace(path)


def bind_finder(keys):
    """Bind the finder's key, refusing to take it from anything else."""
    for scope, bindings in keys.items():
        bound = bindings.get(FINDER_KEY) if isinstance(bindings, dict) else None
        if bound not in (None, FINDER_COMMAND):
            raise ValueError(f"{FINDER_KEY} is already bound to {bound!r} in keys.json ({scope}); free it first")
    global_keys = keys.setdefault("global", {})
    if global_keys.get(FINDER_KEY) == FINDER_COMMAND:
        return False
    global_keys[FINDER_KEY] = FINDER_COMMAND
    return True


def install(home, name):
    if not name or Path(name).name != name or name in (".", "..", "main", "terminals", "win98"):
        raise ValueError("choose a personal layout, such as custom")
    path = home / "layouts" / f"{name}.json"
    layout = json.loads(path.read_text())
    update_layout(layout)
    keys_path = home / "keys.json"
    keys = json.loads(keys_path.read_text()) if keys_path.exists() else {}
    # Fail on a taken key before anything is written.
    keys_changed = bind_finder(keys)
    env = dict(os.environ, HERDR_APP_HOME=str(home))
    with TemporaryDirectory(prefix="herdr-terminal-ids-") as temp:
        stage = Path(temp)
        mod = build_mod(stage, home)
        finder = stage / FINDER
        shutil.copytree(FINDER_SOURCE, finder, ignore=shutil.ignore_patterns(*GENERATED, ".DS_Store"))
        # Checked here, so a broken copy never replaces a working one.
        for checked in (mod, finder):
            subprocess.run(["herdr-app", "check", str(checked)], env=env, check=True)
        backup = home / "backups" / datetime.now().strftime("terminal-ids-%Y%m%d-%H%M%S-%f")
        backup.mkdir(parents=True)
        shutil.copy2(path, backup / path.name)
        if keys_path.exists():
            shutil.copy2(keys_path, backup / keys_path.name)
        for built in (mod, finder):
            target = home / "mods" / built.name
            if target.exists():
                shutil.copytree(target, backup / target.name)
            shutil.copytree(built, target, dirs_exist_ok=True)
        write_json(path, layout)
        if keys_changed:
            write_json(keys_path, keys)
    print(f"Installed terminal IDs in the {name} layout. Press {FINDER_KEY} to go to a terminal by ID. Backup: {backup}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--home", type=Path, default=Path(os.environ.get("HERDR_APP_HOME", "~/.config/herdr-app")).expanduser())
    parser.add_argument("--layout", default="custom", help="personal Sheet layout to update (default: custom)")
    args = parser.parse_args()
    try:
        install(args.home.resolve(), args.layout)
    except (OSError, ValueError, subprocess.CalledProcessError) as error:
        parser.exit(1, f"Terminal IDs: {error}\n")


if __name__ == "__main__":
    main()
