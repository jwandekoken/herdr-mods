#!/usr/bin/env python3
"""Add copyable hc addresses to Sheet pane headers in a personal layout."""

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


def write_layout(path, layout):
    with NamedTemporaryFile(mode="w", dir=path.parent, prefix=".terminal-ids-", delete=False) as out:
        json.dump(layout, out, ensure_ascii=False, indent=2)
        out.write("\n")
    Path(out.name).replace(path)


def install(home, name):
    if not name or Path(name).name != name or name in (".", "..", "main", "terminals", "win98"):
        raise ValueError("choose a personal layout, such as custom")
    path = home / "layouts" / f"{name}.json"
    layout = json.loads(path.read_text())
    update_layout(layout)
    env = dict(os.environ, HERDR_APP_HOME=str(home))
    with TemporaryDirectory(prefix="herdr-terminal-ids-") as temp:
        mod = build_mod(Path(temp), home)
        subprocess.run(["herdr-app", "check", str(mod)], env=env, check=True)
        backup = home / "backups" / datetime.now().strftime("terminal-ids-%Y%m%d-%H%M%S-%f")
        backup.mkdir(parents=True)
        shutil.copy2(path, backup / path.name)
        target = home / "mods" / mod.name
        if target.exists():
            shutil.copytree(target, backup / target.name)
        shutil.copytree(mod, target, dirs_exist_ok=True)
        write_layout(path, layout)
    print(f"Installed terminal IDs in the {name} layout. Backup: {backup}")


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
