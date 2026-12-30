# omalauncher-manga

Three black and white home screen pages for [Omalauncher](https://github.com/SimonSchubert/omalauncher) on Android, drawn like a manga in the theme's own ink and paper.

[![The three pages in use](media/preview.webp)](media/showcase.mp4)

[Watch the full video](media/showcase.mp4) (41 s, 1620 x 3510). The messages and the song in it are samples.

![The three pages](media/pages.png)

## What's on them

**City** (`widgets/manga.owl`)
- The streets round you at night, from OpenStreetMap, with the clock on top. Double tap to lock it, then turn it with a finger and pinch to zoom. Tap a building to pin a note on it.
- Your newest notifications in BMO's speech bubble. BMO sleeps, wakes when you poke him and dances when music plays.
- Six inked app logos that turn white when that app has a notification, and a film quote that changes every hour.

**Boulevard** (`widgets/boulevard.owl`)
- The system, its hardware and its space, one tap apart. Hold for the full page.
- Batman, who gets one strike of lightning per tap.
- Thirty days of steps as a ridge plot: steps, distance, pace, sitting still.
- A film a day in ink, and your Duolingo streak scratched into a wall.

**Eyes** (`widgets/eyes.owl`)
- Four pairs of film eyes. Each opens something in the middle: a terminal, a calculator with money, weight and length, notes, or the music player.

An untouched page doesn't redraw, so it costs next to no battery.

## Install

Needs Omalauncher with its Linux installed (Style menu). It was made on a Samsung Galaxy A54 with the Solitude theme and Omalauncher 1.22. Other phones should work, but none have been tried.

In the launcher's terminal:

```sh
pacman -S --needed git luajit perl tmux
git clone --depth 1 https://github.com/MustansirAbdullah/omalauncher-manga
cd omalauncher-manga && bash install.sh
```

Then put the pages on your home in `~/.config/omalauncher/home/layout.toml`:

```toml
[[page]]
face = "manga.owl"

[[page]]
face = "boulevard.owl"

[[page]]
tiles = [
  { widget = "eyes.owl", x = 0, y = 0, w = 6, h = 10 },
]
```

## Make it yours

| What | How |
|---|---|
| The city | Build a map of your area once on a computer: [map/README.md](map/README.md). Without one that panel stays empty. |
| Follow where you are | Optional. Build and install the small `here` app: [apps/README.md](apps/README.md). Without it the city shows the map's middle. |
| Steps | Optional. Build and install the small `steps` app, also in [apps/README.md](apps/README.md). It reads Samsung Health through Health Connect. |
| Films | Put your titles in `films` in `widgets/boulevard.owl` and one picture for each in `~/.local/share/films` as `01.png`, `02.png` and so on. `tools/inkfilm.py` makes them from a still. |
| Duolingo | Tap the wall and type your username. The profile has to be public. |
| App logos | `dock` in `widgets/manga.owl` says which app each opens. The logos are one picture, `appLogos`, in the same order. |
| Quotes | `reel` in `widgets/manga.owl`. Each is a pointer into a Wikiquote page, and the words are fetched from there. |
| Phone name | Set `PHONE_NAME` for the terminal's opening, or change it in `bin/wake`. |

To see the bubble with sample messages, and to switch them off again:

```sh
owl-send ~/.config/omalauncher/widgets/manga.owl set demo true
owl-send ~/.config/omalauncher/widgets/manga.owl set demo false
```

## Privacy

Your location, notes on the map, steps and notifications stay on the phone. The two helper apps only talk to `127.0.0.1`. The pages go online for fonts (Google Fonts), quotes (Wikiquote), currency rates (open.er-api.com) and your Duolingo streak, if you set one.

## Credits

- The pages began as MIT licensed faces from Omalauncher's widget store.
- Map data © [OpenStreetMap](https://www.openstreetmap.org/copyright) contributors, ODbL.
- Fonts: Protest Revolution, Gochi Hand, Finger Paint and Patrick Hand, all OFL.
- Icons: [Simple Icons](https://simpleicons.org) and [Material Design Icons](https://pictogrammers.com/library/mdi/).
- BMO, Batman, the film pictures and the app logos belong to their owners. This is a fan project and not connected to any of them.

The code is under the [MIT license](LICENSE). That doesn't cover the characters, film pictures and logos.
