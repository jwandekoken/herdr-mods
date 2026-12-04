# Terminal IDs

Shows each terminal's `hc` address in its pane header, and opens a popup that goes to a terminal by its address. Both come from one mod, `terminal-ids`.

## Copy a terminal's address

Click the `hc` address before the program name in a terminal pane header to copy it. Each pane in a split tab shows its own address.

Remote terminals include their machine prefix, for example `vps/t7`. Use the copied address with `hc send`, `hc read`, or `hc get`.

## Go to a terminal

Press `ctrl+shift+g`, or choose **Go to terminal** in the command palette, and type an address such as `t7m` or `macbook/t11d`. It goes to that terminal in any space, tab or machine. Exact matches come first, then addresses that start with what you typed. Space, tab, program and folder names match too. Use ↑/↓ and Enter to go, and Esc to close.

The list shows every live herdr-core terminal. Finished terminals are not listed.

- `●` marks a terminal that is open in the app (it has a pane).
- `○ not open` marks one that runs without a pane, such as a sub-agent, a terminal sent back with `terminal.park`, or one started with `hc run`.

Enter on a terminal that isn't open gives it a new tab. The tab goes in the space it was last in. If that space is gone, it goes in a space showing its folder. Otherwise Herdr makes a new space in its folder, on its machine.

## Install

From the repository root:

```sh
python3 install-terminal-ids.py
```

This puts the mod in the `custom` layout's pane headers and binds `ctrl+shift+g` in `keys.json`. If that key is already bound to something else, the installer stops without changing anything. Use `--layout NAME` for another personal layout that uses Herdr's Sheet pane headers.

Re-run the installer after you rebuild your layout or update Herdr. Tested with Herdr 0.1.20.

### Backup and revert

Before it changes anything, the installer backs up the layout, `keys.json` and the previous `terminal-ids` mod under `~/.config/herdr-app/backups/terminal-ids-<time>/`. It prints that path. To revert, restore the layout JSON and `keys.json` from it.

### Upgrading from earlier releases

Earlier releases installed two mods, `sheet-pane-terminal-ids` (the headers) and `terminal-finder` (the popup). The installer moves the layout and the `ctrl+shift+g` binding to `terminal-ids`. It then backs up those old mods and removes them, unless another layout still uses one. It also restores Herdr's default tab tooltip and right-click menu, which the first release replaced.

## How it's built

`mods/terminal-ids/` holds:

| File | What it is |
| --- | --- |
| `main.js` | Picks the view: the finder when the mod opens as a popup, the pane header otherwise. |
| `finder.js` | The Go to terminal popup. |
| `mod.json` | The popup's size and place, and the command palette entry. |
| `search.svg` | The popup's search icon. |
| `pane.js` | Not in the repository. The installer generates it from Herdr's shipped `sheet-pane` header and adds the address. |

Generating `pane.js` from the installed Herdr keeps the header in step with Herdr's own. If Herdr changes the header so the patch no longer applies, the installer stops and leaves the installed mod as it was. Before it installs anything, it runs `herdr-app check` on the built mod.

The generated header derives from the [Herdr desktop app](https://github.com/herdrdev/herdr-app), licensed under Apache 2.0.
