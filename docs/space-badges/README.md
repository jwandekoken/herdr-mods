# Space Badges for Herdr

Herdr's Spaces sidebar, with what runs in each space at the end of its row: how
many tabs and panes it has, how many tabs and panes it has, how many agents are there, and whether Neovim is
open. Select several spaces to
[close them at once](#close-several-spaces-at-once).

```
▣ herdr-tibia-agents    spike ↑2    [tabs] 3·8   [bot] 2   [nvim]
▣ api                   main        [tabs] 1·4   [bot] 1
▣ docs                  clean
```

The tabs·panes count is dim: three tabs, eight panes. It appears once either
passes one, so a plain space (one tab, one pane) stays bare; `1·4` is one tab
split four ways. The bot and its count take the space's most urgent agent
status, the same color the narrow rail gives its dot. The Neovim glyph is dim,
and only appears while an editor is open in that space.

## What you see

- **Tabs and panes:** `3·8` means three tabs holding eight panes in total, summed
  from `SpaceInfo.tabs` — nothing extra is read. It appears when either passes
  one, and includes settled tabs (they still run; the tooltip says how many are
  settled). The tooltip adds the split when a tab has more than one pane:
  `3 tabs · 8 panes (2 · 1 · 5)`, in tab order.
- **Agents:** the reporting agents in the space, the same set the Agents panel
  lists; sub-agents count when they have a pane of their own. The count is hidden
  at zero, and the badge is tinted by the space's worst status (blocked, done,
  working, idle).
- **Neovim:** one glyph when any pane in the space runs `nvim`, or `vim`. One
  editor or five, the same glyph. An editor inside tmux isn't visible to Herdr,
  so it doesn't count.
- Hover a badge for a tooltip such as `3 tabs · 8 panes (2 · 1 · 5) · 2 agents · nvim`.
- Rows with none keep their usual width: no gap is reserved (the same rule the
  marks follow in Tibia Agents).
- **The narrow rail omits badges.** Widen the sidebar to see counts and editors.
- On a machine that is away, agent and editor badges hide until it reconnects,
  because `panes()` has nothing live for it.

## Close several spaces at once

- **Shift+click** a space to select everything from the last one you clicked to
  it, in the order shown. **Ctrl+click** (Cmd on macOS) adds or removes one.
  Neither switches spaces.
- While something is selected, the header shows `5 selected`, **Close** and
  **Cancel**. Close asks once for all of them and says how many agents are still
  working or waiting for you.
- A normal click clears the selection and switches space. Right-click still acts
  on one space.
- Folding a machine drops its spaces from the selection. The narrow rail has no
  selection.

## Install or update

Needs Herdr and `python3`. The installer supports the 0.1.19 stock layout
and the earlier standalone Spaces panel. From this directory:

```sh
python3 install-space-badges.py
herdr-app do layout.switch '{"name":"custom"}'
```

The installer copies the mod to `~/.config/herdr-app/mods/spaces-badges/`,
checks it, and writes `layouts/custom.json` from **the layout you are using**,
changing only its Spaces block. With the Tibia layout in use, `custom` ends up
as this mod's Spaces list plus the `agents-tibia` panel; the shipped `main`
layout is never written, so it keeps the stock Spaces and Agents panels. Use
`--base main` for a stock-agents `custom`, or `--base <name>` for another
layout. Whatever it replaces is saved under `~/.config/herdr-app/backups/`.

A later run starts from the `custom` layout itself. To pick up a new stock
layout with both mods, rebuild `tibia` with `python3 install-tibia-agents.py` first,
then run `python3 install-space-badges.py --base tibia` here. In the 0.1.19 layout, choose
dots or letter and emoji avatars under Settings › Look › Space marks. To go back, switch to your previous layout
(`herdr-app do layout.switch '{"name":"tibia"}'`).

## Customize

- `mods/spaces-badges/main.js`, `readPanels()`: change what counts. Agents come
  from `agents()`; editors are any pane whose `program.key` is `nvim` or `vim`.
  Tabs and panes come from `SpaceInfo.tabs`, so their badge needs no lookup; its
  threshold is the `tabs > 1 || panes > 1` checks in `badges()`, and `panes` sums
  `TabInfo.panes` for the tooltip breakdown.
- The three icons ship with the mod in `mods/spaces-badges/icons/`, so they do
  not depend on Herdr's `icons/` folder changing. They are Lucide's bot and
  app-window (ISC) and Simple Icons' Neovim (CC0); see
  [LICENSES.md](LICENSES.md). Swap the files or the paths in `badges()` for your
  own.
- The tone is `SpaceInfo.status`, which Herdr already ranks
  blocked > done > working > idle. The tooltip and the accessibility label say
  the state in words too, since color alone is not a label.

## How it works

- It is a modified copy of the shipped `spaces` mod from Herdr 0.1.18; its
  `mod.json` has `"place": "none"` and records `cloned_from`. The layout puts it
  in the block with id `spaces`.
- The badge diff is small: `readPanels()` reads `agents()` once and scans
  `panes()` once per render, building a space → count map and a set of spaces
  with an editor; tabs and panes come straight from `SpaceInfo.tabs`; `badges()`
  draws them after the space's git tail.
- The selection lives in the view and is never saved. `pick()` handles the
  modified clicks, `selectionBar()` draws the bar and its question, and
  `closeSelected()` runs `space.close` with `confirmed: true` for each space, the
  shown one last. The bar asks itself because Herdr's confirm dialog runs only
  one command.
- No network and no filesystem reads; the three SVG icons travel with the mod. It
  reads no state of its own, so there is nothing to save.
- A space on a machine whose layout is not `ready` shows no agent or editor
  badges, rather than a count from before it went away; its tabs·panes count is
  structure, not live panes, so it does not come from `panes()`.
- Herdr replaces its shipped mods at every start. This clone is yours; upstream
  changes to `spaces/main.js` have to be merged by hand, the same arrangement as
  `agents-tibia`.
