# Tibia Agents for Herdr

Herdr's Agents panel, with an animated Tibia scene for each agent status.

![The four vocations attacking a monster, then the Needs you, Done, and Idle scenes](preview.gif)

*Rendered from the panel's sprites, with its Full motion timing.*

| Status | Scene |
| --- | --- |
| Needs you | The monster closes in; blood on the character and the floor. |
| Done | The monster's corpse with a piece of loot on it. |
| Working | The character attacks a monster, in the way of its vocation. |
| Idle | The character dozes. |

Click the character in the panel header to choose:

- **Outfit:** 24 outfits and 7 retro (oldschool) ones, male or female.
- **Vocation:** how the character attacks while an agent works.
- **Motion:** how much the panel moves.

| Vocation | Working scene |
| --- | --- |
| Sorcerer (default) | Casts fire, energy, energy ball, or sudden death. |
| Druid | Casts ice, small ice, earth, or poison. |
| Paladin | A random shot each time: arrows, bolts, spears, throwing stars and knives, or holy spells. Draws blood. |
| Knight | Walks up to the monster, strikes it so it bleeds, and walks back. |

| Motion | Behavior |
| --- | --- |
| Calm (default) | 2.5 s between attacks; the sleeping and narrow-sidebar sprites hold still. |
| Full | 0.6 s between attacks; the Zzz rises and the narrow-sidebar sprite bobs. |
| Still | As Calm, and working scenes are frozen with nothing flying. |

The Needs you burst plays in all three, so it stands out.

The art is CipSoft's, taken from Tibia client files (the VIP icons by way of
[OTClient](https://github.com/mehah/otclient)). Keep this repository private, or
remove `mods/agents-tibia/sprites/`, `tools/vip-icons.png`, and the preview
images, **and their Git history**, before publishing it.

## Marks

Mark agents with the icons of Tibia's VIP list, to tell them apart at a glance.

![Four demo agents, three of them marked, beside the mark picker](marks.png)

*Screenshots of demo agents: the panel's rows and the picker.*

Right-click an agent, or a sub-agent, and pick one of the ten icons. The mark
shows between its program icon and its name, in both views. **None** removes it.
The icons have no fixed meaning and don't change the order of agents.

A mark stays with its terminal: other Herdr clients show it too, and it ends when
the terminal closes. The narrow sidebar shows no marks.

## Install or update

Needs Herdr, started at least once, and `python3`. The installer supports
the 0.1.19 stock layout and the earlier standalone Agents panel. The sprites
are included. From this directory:

```sh
python3 install-tibia-agents.py
herdr-app do layout.switch '{"name":"tibia"}'
```

The installer checks the mod, copies it to
`~/.config/herdr-app/mods/agents-tibia/`, and writes `layouts/tibia.json` from
your shipped `main` layout. It saves any mod and layout it replaces under
`~/.config/herdr-app/backups/`. Run it again after pulling changes or after a
Herdr upgrade.

`layouts/tibia.json` is rebuilt each time, so reapply any changes you made to
it. If you also use Spaces Badges, run `python3 install-space-badges.py --base tibia` afterward. In the 0.1.19 layout, Settings › Look › Helpers
sets the default. Each agent's fold choice is remembered, and helpers that
need attention are always shown inside their agent's row. For another Herdr
home, pass `--home`.

To go back: `herdr-app do layout.switch '{"name":"main"}'`.

## Customize

The male mage, Sorcerer, and Calm motion are the defaults. One choice applies to
every agent, and the vocation is independent of the outfit.

To offer other outfits, monsters, attacks, or loot, edit `outfits.js`,
`fights.js`, or `loot.js` in `mods/agents-tibia/`, regenerate the sprites, and
run the installer.

See [panel internals](panel.md) for the sprite layers, previewing every
status with demo agents, platform notes, and Herdr upgrades.

## Regenerate the sprites

Needs Pillow, plus `Tibia.spr` and `Tibia.dat` of the extended 8.6 profile
(`cip860-extended`, from release `15.25.0a00a0` of
[tibia-client](https://github.com/dudantas/tibia-client/releases/latest)) in
`~/Documents/tibia-8.6/`:

```sh
python3 tools/dump-dat-860.py     # once per client version
python3 tools/tibia860.py         # writes mods/agents-tibia/sprites/
python3 install-tibia-agents.py
```

The VIP marks come from `tools/vip-icons.png` instead of the client files:
`python3 tools/vip-marks.py` rewrites them.

For client files kept elsewhere, pass `--dat <path>/Tibia.dat` to the dump and
`--source <path>` to the generator. The generator also writes a contact sheet,
`preview-860.png`, beside the client files.

When changing the animations, keep `SPELL_STEPS`, `SLEEP_FRAMES`, and the hit
steps of `STRIKE_FRAMES` in `main.js` in line with the frames the generator
writes.
