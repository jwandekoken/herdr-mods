# Herdr Mods

Mods for the Herdr desktop app. Each has its own installer.

| Mod | What it does | Installer |
| --- | --- | --- |
| [Space Badges](docs/space-badges/README.md) | Adds tab and pane counts, agent activity, and editor indicators to the Spaces sidebar, and closes several spaces at once. | `python3 install-space-badges.py` |
| [Tibia Agents](docs/tibia-agents/README.md) | Shows agent activity as animated Tibia scenes in the Agents sidebar. | `python3 install-tibia-agents.py` |
| [Terminal IDs](docs/terminal-ids/README.md) | Shows copyable `hc` addresses in terminal pane headers, and goes to a terminal by its address with `ctrl+shift+g`. | `python3 install-terminal-ids.py` |

## Install all three in one layout

Start Herdr once to initialize its layout files. From the repository root, run:

```sh
python3 install-tibia-agents.py
python3 install-space-badges.py --base tibia
python3 install-terminal-ids.py
herdr-app do layout.switch '{"name":"custom"}'
```

The Tibia installer builds the `tibia` layout. Space Badges builds `custom` from it, so both sidebars appear together. Terminal IDs adds the addresses to `custom`. Re-run the commands in the same order to update all three mods.

This repository includes Tibia game artwork. Keep it private while it contains those assets. See the [Tibia artwork notes](docs/tibia-agents/README.md) and [Space Badges icon credits](docs/space-badges/LICENSES.md).
