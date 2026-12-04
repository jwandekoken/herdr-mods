# Terminal IDs

Click the `hc` address before the program name in a terminal pane header to copy it. Each pane in a split tab shows its own address.

Remote terminals include their machine prefix, for example `vps/t7`. Use the copied address with `hc send`, `hc read`, or `hc get`.

## Go to a terminal

Press `ctrl+shift+g` and type an address, such as `t7m` or `macbook/t11d`, to go to that terminal in any space, tab or machine. Exact matches come first, then addresses that start with what you typed. Space, tab, program and folder names match too. Use ↑/↓ and Enter to go, Esc to close.

The list shows every live herdr-core terminal. `●` marks one that is open in the app (it has a pane). `○ not open` marks one that runs without a pane, such as a sub-agent, a terminal sent back with `terminal.park`, or one started with `hc run`. Enter on a terminal that isn't open gives it a new tab: in the space it was last in, else in a space showing its folder, else in a new space in its folder on its machine. Finished terminals are not listed.

The popup is the `terminal-finder` mod in `mods/terminal-finder/`.

## Install

Run `python3 install-terminal-ids.py` from the repository root to update the `custom` layout and bind `ctrl+shift+g` in `keys.json`. The installer stops without changing anything if that key is already bound to something else. Use `--layout NAME` for another personal layout that uses Herdr's Sheet pane headers.

The installer builds and checks a pane header view from the installed Herdr default and backs up the layout, `keys.json` and the previous mods under `~/.config/herdr-app/backups/` before updating it. Tested with Herdr 0.1.20. Re-run the installer after rebuilding your layout or updating Herdr. To revert, restore the layout JSON and `keys.json` from the backup path printed by the installer.

Upgrading from the first release restores Herdr's default tab tooltip and right-click menu.

The generated view derives from the [Herdr desktop app](https://github.com/herdrdev/herdr-app), licensed under Apache 2.0.
