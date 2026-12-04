# Terminal IDs

- Hover over an agent tab to see its `hc` address after the tab title.
- Click the address beside the program name in the pane header to copy it.
- Right-click an agent tab and choose **Copy Herdr terminal ID**. In a split tab, this copies the address of the agent that supplies the tab title. Each pane header has its own address.

Remote terminals include their machine prefix, for example `vps/t7`. Use the copied address with `hc send`, `hc read`, or `hc get`.

## Install

Run `python3 install-terminal-ids.py` from the repository root to update the `custom` layout. Use `--layout NAME` for another personal layout that uses Herdr's Sheet tab bar and pane headers.

The installer builds three views from the installed Herdr defaults, checks them, and backs up the layout under `~/.config/herdr-app/backups/` before updating it. Tested with Herdr 0.1.20. Re-run the installer after rebuilding your layout or updating Herdr. To revert, restore the layout JSON from the backup path printed by the installer.

The generated views derive from the [Herdr desktop app](https://github.com/herdrdev/herdr-app), licensed under Apache 2.0.
