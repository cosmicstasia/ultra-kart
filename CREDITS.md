# Credits

The code, tracks, karts, sounds and music are part of Ultra Kart, under the GPL, version 3 or later,
except where noted below.

## Mascots

Each was modelled in 3D for this game after the original artwork. These projects do not sponsor or
endorse Ultra Kart.

| Mascot | Project | Artist | Licence of the original |
|---|---|---|---|
| Ferris | Rust | Karen Rustad Tolva | [CC0](https://rustacean.net/) |
| Tux | Linux | Larry Ewing and The GIMP, redrawn by Garrett LeSage | [CC0](https://github.com/garrett/Tux) |
| Gopher | Go | Renee French | [CC BY 4.0](https://go.dev/blog/gopher) |
| Konqi | KDE | Stefan Spatz, redesigned by Tyson Tan | [CC BY-SA 4.0](https://community.kde.org/Konqi) |
| Zero | Zig | Zig Software Foundation | [CC BY 4.0](https://github.com/ziglang/logo) |
| Godette | Godot Engine | Godot Engine contributors | [CC BY 4.0](https://github.com/godotengine/godot-design) |
| Gnu | GNU | Etienne Suvasa and Aurelio Heckert | [Free licences, listed by GNU](https://www.gnu.org/graphics/) |
| Wilber | GIMP | Tuomas Kuosmanen and the GIMP team | [CC BY-SA 4.0](https://gitlab.gnome.org/GNOME/gimp-data) |
| Duke | Java | Joe Palrang | [New BSD](https://openjdk.org/projects/duke/) |
| Suzanne | Blender | Willem-Paul van Overbruggen | [GPL, as part of Blender](https://www.blender.org/) |

Konqi and Wilber are adapted from work under CC BY-SA 4.0, which may be passed on under version 3 of the GPL
and no other. Their models, portraits and the code that shapes them are therefore under the GPL, version 3 only.

Fennick, Cog, Zib, Lottie, Finley and Trixie are original to Ultra Kart.

## Ground textures

From [Poly Haven](https://polyhaven.com/), all [CC0](https://polyhaven.com/license): Aerial Beach 01, Leafy Grass, Cliff Side,
Asphalt Track, Weathered Planks, Cobblestone Pavement, Snow 02, Dirt, Metal Plate, Mud Cracked Dry 03, Marble Tiles,
Mossy Cobblestone, Forest Leaves 02, Brick Pavement 02, Slate Floor and Concrete Floor Worn 001. `art/textures.py` fetches and packs them.

## Sounds

Recordings from [OpenGameArt](https://opengameart.org/), all CC0. `art/sounds.py` fetches and cuts them. The music, engines and
tunes are synthesised by the game.

| Used for | From |
|---|---|
| Explosions, fireworks | [25 CC0 bang / firework SFX](https://opengameart.org/content/25-cc0-bang-firework-sfx) |
| Knocks, breaking glass | [75 CC0 breaking / falling / hit SFX](https://opengameart.org/content/75-cc0-breaking-falling-hit-sfx), [100 CC0 metal and wood SFX](https://opengameart.org/content/100-cc0-metal-and-wood-sfx) |
| Splashes, goo, bubbles, streams, rain | [40 CC0 water / splash / slime SFX](https://opengameart.org/content/40-cc0-water-splash-slime-sfx) |
| Thunder | [100 CC0 SFX 2](https://opengameart.org/content/100-cc0-sfx-2) |
| Lava, factories | [30 CC0 SFX loops](https://opengameart.org/content/30-cc0-sfx-loops) |
| Electric hum | [50 CC0 sci-fi SFX](https://opengameart.org/content/50-cc0-sci-fi-sfx) |
| Steam | [Steam release sounds](https://opengameart.org/content/steam-release-sounds) |
| Applause, crowd | [Applause in a large hall](https://opengameart.org/content/applause-in-a-large-hall-or-church), [Crowd ambience](https://opengameart.org/content/crowd-shoutingspeaking-ambience) |
| Waves, birds, crickets, wind | [Beach ocean waves](https://opengameart.org/content/beach-ocean-waves), [Morning sounds](https://opengameart.org/content/amb-morning-sounds-perfect-loop), [Crickets](https://opengameart.org/content/crickets-ambient-noise-loopable), [Mild wind](https://opengameart.org/content/mild-wind-background-noise) |

## Font

Barlow Semi Condensed by The Barlow Project Authors for menus and race text, under the [SIL Open Font License](src/fonts/OFL-Barlow.txt).

Lilita One for the logo and garage art, under the [SIL Open Font License](src/fonts/OFL.txt).

## Libraries

The game is built with [Bevy](https://bevy.org/) and other free libraries. [THIRD-PARTY.txt](THIRD-PARTY.txt) holds their licences.

The AppImage starts with the [AppImage runtime](https://github.com/AppImage/type2-runtime) (MIT), which contains
[squashfuse](https://github.com/vasi/squashfuse) (BSD), [libfuse](https://github.com/libfuse/libfuse) (LGPL 2.1),
[musl](https://musl.libc.org/) (MIT), [zstd](https://github.com/facebook/zstd) (BSD), [zlib](https://zlib.net/) (zlib) and
[mimalloc](https://github.com/microsoft/mimalloc) (MIT).
Its page has the source and how to build it.
