# Herdr Mods

Two mods for the Herdr desktop app. Each has its own installer and can be used on its own.

| Mod | What it does | Installer |
| --- | --- | --- |
| [Space Badges](docs/space-badges/README.md) | Adds tab and pane counts, agent activity, and editor indicators to the Spaces sidebar. | `python3 install-space-badges.py` |
| [Tibia Agents](docs/tibia-agents/README.md) | Shows agent activity as animated Tibia scenes in the Agents sidebar. | `python3 install-tibia-agents.py` |

## Install both in one layout

Start Herdr once to initialize its layout files. From the repository root, run:

```sh
python3 install-tibia-agents.py
python3 install-space-badges.py --base tibia
herdr-app do layout.switch '{"name":"custom"}'
```

The first installer builds the `tibia` layout. The second builds `custom` from it, so both sidebars appear together. Re-run the same commands to update both mods.

This repository includes Tibia game artwork. Keep it private while it contains those assets. See the [Tibia artwork notes](docs/tibia-agents/README.md) and [Space Badges icon credits](docs/space-badges/LICENSES.md).
