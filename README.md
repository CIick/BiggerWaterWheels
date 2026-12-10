# Bigger Water Wheels

A Vintage Story 1.22 content mod (no code), modid `biggerwaterwheels`. It adds two bigger water wheels next to the game's 3 by 3 small water wheel, which is left exactly as it is.

- **Large water wheel, 5 by 5** (`biggerwaterwheels:waterwheel-5m-*`): craft a small water wheel, two small 4-way hubs (iron, meteoric iron or steel) and a hammer. About twice the torque of a small wheel for each water block its paddles touch. Place it 2 blocks above rapidly flowing water.
- **Great water wheel, 7 by 7** (`biggerwaterwheels:waterwheel-7m-*`): craft a large water wheel, two more hubs and a hammer. About three times the torque. Place it 3 blocks above rapidly flowing water.

Both are built up like the small wheel: place the axle block, then right-click it with the materials in your hotbar.

| Stage | Large (5 by 5) | Great (7 by 7) |
|---|---|---|
| Spokes | 28 support beams | 38 support beams |
| Rims | 80 planks, 7 resin | 112 planks, 10 resin |
| Braces | 28 support beams, 7 resin | 38 support beams, 10 resin |
| Nails and strips | 14 | 20 |
| Paddles | 80 planks, 7 resin | 112 planks, 10 resin |

The wood must be oak, maple, kapok, redwood, ebony, walnut or purpleheart, as for the small wheel. The wheels are one block thick, like the small one.

Install it on the server and on every client: download `biggerwaterwheels_<version>.zip` from [Releases](https://github.com/CIick/BiggerWaterWheels/releases) and put it, still zipped, in the Mods folder.

## How it works

The wheels use the game's own water wheel code (`BlockWaterwheel`, `MPWaterWheel`, `RightClickConstructable`). Its `diameter` property makes the wheel look for rapid water on a ring 2 blocks (5 by 5) or 3 blocks (7 by 7) from the axle, and multiplies the torque from each water block by 2 or 3. Everything is in `assets/biggerwaterwheels/`: the block, the recipes and the English text.

The models are not in this repository. `build.ps1` makes them from the installed game's `waterwheel3m.json` with `tools/scale_shape.py`. The script scales the wheel in its own plane but not along the axle, so it stays one block thick and does not reach into the blocks beside it. It leaves the wood shaft alone so it still meets the axles, and keeps the build stage groups. The game also ships an unfinished `waterwheel5m.json` without build stages; it is not used.

Known limits, all from the game's code: the placement check only looks 2 blocks out, so two great wheels can be placed close enough to overlap; and the block is still one block, so nothing stops a player putting non-solid blocks inside the wheel.

## Building

Needs PowerShell 7, Python 3 and Vintage Story installed (for the source model).

    pwsh build.ps1                  # test the scaler, make the models, pack artifacts/biggerwaterwheels_<version>.zip
    pwsh build.ps1 -InstallClient   # ... and copy the zip into this PC's Mods folder
    pwsh build.ps1 -GameDir <path>  # use a game install somewhere other than %APPDATA%\Vintagestory

Tests: `python -I -m unittest discover -s tools`.

## Releases

`.github/workflows/release.yml` builds the mod on every push to `main` and publishes it as release `v<version>` when `modinfo.json` has a version that has no release yet. It fetches the official Vintage Story server to make the models from. To release, bump the version in `modinfo.json`.

## License

MIT, see `LICENSE`. The game's water wheel model that the built models are made from belongs to Anego Studios.
