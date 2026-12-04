# Terminal IDs

Click the `hc` address before the program name in a terminal pane header to copy it. Each pane in a split tab shows its own address.

Remote terminals include their machine prefix, for example `vps/t7`. Use the copied address with `hc send`, `hc read`, or `hc get`.

## Install

Run `python3 install-terminal-ids.py` from the repository root to update the `custom` layout. Use `--layout NAME` for another personal layout that uses Herdr's Sheet pane headers.

The installer builds and checks a pane header view from the installed Herdr default and backs up the layout under `~/.config/herdr-app/backups/` before updating it. Tested with Herdr 0.1.20. Re-run the installer after rebuilding your layout or updating Herdr. To revert, restore the layout JSON from the backup path printed by the installer.

Upgrading from the first release restores Herdr's default tab tooltip and right-click menu.

The generated view derives from the [Herdr desktop app](https://github.com/herdrdev/herdr-app), licensed under Apache 2.0.
