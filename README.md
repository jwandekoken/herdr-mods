# Space Badges for Herdr

Herdr's Spaces sidebar, with what runs in each space at the end of its row: how
many agents are there, and whether Neovim is open.

```
▣ herdr-tibia-agents    spike ↑2    [bot] 2   [nvim]
▣ api                   main        [bot] 1
▣ docs                  clean
```

The bot and its count take the space's most urgent agent status, the same color
the narrow rail gives its dot. The Neovim glyph is dim, and only appears while
an editor is open in that space.

## What you see

- **Agents:** the reporting agents in the space, the same set the Agents panel
  lists; sub-agents count when they have a pane of their own. The count is hidden
  at zero, and the badge is tinted by the space's worst status (blocked, done,
  working, idle).
- **Neovim:** one glyph when any pane in the space runs `nvim`, or `vim`. One
  editor or five, the same glyph. An editor inside tmux isn't visible to Herdr,
  so it doesn't count.
- Hover a badge for a tooltip such as `2 agents · nvim`.
- Rows with neither keep their usual width: no gap is reserved (the same rule
  the marks follow in Tibia Agents).
- **The narrow rail is unchanged.** At 32 px there is no room for a second
  badge next to the index and the status dot. Widen the sidebar to see counts
  and editors.
- On a machine that is away, its spaces show no badges until it reconnects,
  because `panes()` has nothing live for it.

## Install or update

Needs Herdr (built against 0.1.18) and `python3`. From this directory:

```sh
python3 install.py
herdr-app do layout.switch '{"name":"spaces-badges"}'
```

The installer copies the mod to `~/.config/herdr-app/mods/spaces-badges/`,
checks it, and writes `layouts/spaces-badges.json` from **the layout you are
using**, so a setup with the Tibia Agents panel keeps it. Use `--base main` for
the plain layout, or `--base <name>` for another one. Whatever it replaces is
saved under `~/.config/herdr-app/backups/`.

A later run starts from the `spaces-badges` layout itself. After a Herdr upgrade
that changes a shipped layout, pass its name: `python3 install.py --base tibia`
or `--base main`. To go back, switch to your previous layout
(`herdr-app do layout.switch '{"name":"tibia"}'`).

## Customize

- `mods/spaces-badges/main.js`, `readPanels()`: change what counts. Agents come
  from `agents()`; editors are any pane whose `program.key` is `nvim` or `vim`.
- The two icons ship with the mod in `mods/spaces-badges/icons/`, so they do not
  depend on Herdr's `icons/` folder changing. They are Lucide's bot (ISC) and
  Simple Icons' Neovim (CC0); see [LICENSES.md](LICENSES.md). Swap the files or
  the paths in `badges()` for your own.
- The tone is `SpaceInfo.status`, which Herdr already ranks
  blocked > done > working > idle. The tooltip and the accessibility label say
  the state in words too, since color alone is not a label.

## How it works

- It is a modified copy of the shipped `spaces` mod from Herdr 0.1.18; its
  `mod.json` has `"place": "none"` and records `cloned_from`. The layout puts it
  in the block with id `spaces`.
- The badge diff is small: `readPanels()` reads `agents()` once and scans
  `panes()` once per render, building a space → count map and a set of spaces
  with an editor; `badges()` draws them after the space's git tail.
- No network and no filesystem reads; the two SVG icons travel with the mod. It
  reads no state of its own, so there is nothing to save.
- A space on a machine whose layout is not `ready` shows no badges, rather than
  a count from before it went away.
- Herdr replaces its shipped mods at every start. This clone is yours; upstream
  changes to `spaces/main.js` have to be merged by hand, the same arrangement as
  `agents-tibia`.
