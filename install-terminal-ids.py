#!/usr/bin/env python3
"""Add copyable hc addresses to the Sheet tabs and pane headers in a personal layout."""

import argparse
from datetime import datetime
import json
import os
from pathlib import Path
import shutil
import subprocess
from tempfile import NamedTemporaryFile, TemporaryDirectory


SUFFIX = "-terminal-ids"
COPY_HELPER = '''function copyTerminalId(cx, terminal) {
  cx.write_to_clipboard(terminal);
  notify({ title: "Terminal ID copied", body: terminal, timeout: 1600 });
}

'''


def replace(source, before, after):
    if source.count(before) != 1:
        raise ValueError(f"expected one occurrence of {before.strip().splitlines()[0][:90]!r}")
    return source.replace(before, after, 1)


def patch_tabs(source):
    source = replace(source, "      const name = label(c, lead);", '''      const name = label(c, lead);
      const terminal = lead?.program?.agent ? lead.terminal : null;''')
    source = replace(source, ".tooltip(name)))", '''))
        .when(Boolean(terminal) || (c.active && Number.isFinite(tabWidth)), el =>
          el.tooltip(terminal ? `${name} · ${terminal}` : name))''')
    return replace(source,
        'openOverlay({ mod: "menu", kind: "popup", width: 200, props: { tab: "tab", target: { id: c.id, space: space.id } } });',
        '''openOverlay({
            mod: terminal ? "menu-terminal-ids" : "menu",
            kind: "popup",
            width: terminal ? 235 : 200,
            props: { tab: "tab", target: { id: c.id, space: space.id, terminal } },
          });''')


def patch_pane(source):
    source = replace(source, "theme, home }", "theme, home, notify }")
    source = replace(source, "function icon(", COPY_HELPER + "function icon(")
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
          copyTerminalId(cx, p.terminal);
        })
        .child(p.terminal)))
      .child(div().flex_none().truncate().max_w(260)''')


def patch_menu(source):
    source = replace(source, "panes, exec }", "panes, exec, notify }")
    source = replace(source, "// Where a space is now", COPY_HELPER + "// Where a space is now")
    source = replace(source,
        '        ["New tab", "tab.new", { space: tg.space }],',
        '''        ["New tab", "tab.new", { space: tg.space }],
        ...(tg.terminal ? [["Copy Herdr terminal ID", "copy-terminal-id", { terminal: tg.terminal }]] : []),''')
    return replace(source,
        '    else run(it[1], it[2]);',
        '''    else if (it[1] === "copy-terminal-id") copyTerminalId(cx, it[2].terminal);
    else run(it[1], it[2]);''')


PATCHES = {"sheet-tabs": patch_tabs, "sheet-pane": patch_pane, "menu": patch_menu}


def blocks(block):
    yield block
    for key in ("children", "floating"):
        for child in block.get(key, []):
            yield from blocks(child)


def update_layout(layout):
    tabs = []
    headers = []
    for block in blocks(layout):
        content = block.get("content", {})
        header = content.get("pane", {}).get("header", {}).get("content", {})
        if content.get("mod") in ("sheet-tabs", "sheet-tabs" + SUFFIX):
            tabs.append(content)
        if header.get("mod") in ("sheet-pane", "sheet-pane" + SUFFIX):
            headers.append(header)
    if not tabs or not headers:
        raise ValueError("the layout must use Sheet tabs and a Sheet pane header")
    for content in tabs:
        content["mod"] = "sheet-tabs" + SUFFIX
    for content in headers:
        content["mod"] = "sheet-pane" + SUFFIX


def build_mod(stage, home, name, patch):
    source = home / "mods" / name
    target = stage / (name + SUFFIX)
    shutil.copytree(source, target, ignore=shutil.ignore_patterns("*.d.ts", "jsconfig.json", "node_modules", ".DS_Store"))
    entry = target / "main.js"
    try:
        patched = patch(entry.read_text())
    except ValueError as error:
        raise ValueError(f"the shipped {name} view has changed: {error}") from error
    entry.write_text(f"// Derived from Herdr's shipped {name} view (Apache-2.0).\n{patched}")
    manifest = target / "mod.json"
    settings = json.loads(manifest.read_text())
    settings["place"] = "none"
    settings["title"] = settings.get("title", name) + " with terminal IDs"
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
        mods = [build_mod(Path(temp), home, source, patch) for source, patch in PATCHES.items()]
        for mod in mods:
            subprocess.run(["herdr-app", "check", str(mod)], env=env, check=True)
        backup = home / "backups" / datetime.now().strftime("terminal-ids-%Y%m%d-%H%M%S-%f")
        backup.mkdir(parents=True)
        shutil.copy2(path, backup / path.name)
        for mod in mods:
            target = home / "mods" / mod.name
            if target.exists():
                shutil.copytree(target, backup / target.name)
            # Write the entry point last so the live app sees its dependencies and manifest first.
            target.mkdir(exist_ok=True)
            for item in sorted(mod.iterdir(), key=lambda item: item.name == "main.js"):
                if item.is_dir():
                    shutil.copytree(item, target / item.name, dirs_exist_ok=True)
                else:
                    shutil.copy2(item, target / item.name)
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
