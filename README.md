<h1><img src="assets/logo.png" width="480" alt="Ultra Kart"></h1>

Ultra Kart is a free arcade kart racer, written in Rust and built with the Steam Deck in mind. Race ten free
software mascots and six originals over 32 tracks, alone or in split screen. Every racer has their own
kart, and you can take any of them apart in the garage.

![A race along Coral Coast](docs/coast.jpg)

- **16 racers,** from Ferris, Tux and the Go gopher to a triceratops
- **16 karts,** including a teapot, a bathtub, a steam engine and a flying saucer
- **32 tracks in eight cups,** with jumps, gliding and rising tides, and a song for each
- **Four speed classes,** from 50cc to 200cc, with trophies to win in each
- **15 items,** most of which can be aimed, dodged or blocked
- **Split screen for up to four,** on controllers or a shared keyboard
- **One file to download,** with nothing to install and no account

[Play it](#play-it) · [Controls](#controls) · [Garage](#garage) · [Items](#items) · [Work on it](#work-on-it) · [Licence](#licence)

![All sixteen racers in the karts they start with](docs/karts.jpg)

## Play it

### On a PC

You need [Rust](https://rustup.rs) and a graphics card with Vulkan.

    cargo run --release

F11 toggles full screen. `flake.nix` has a development shell for NixOS.

### On a Steam Deck

1. On your PC, run `scripts/build-deck.sh`. It needs podman or docker.
2. Copy `dist/ultra-kart-steamdeck.tar.gz` to the Deck and extract it in Desktop Mode.
3. In Steam, choose **Games > Add a Non-Steam Game**, browse to `ultra-kart`, and add it.
   For the icon, open its **Properties** and pick `icon.png` from the same folder.
4. Launch it from Gaming Mode with the standard **Gamepad** controller layout.

Leave Proton off, because this is a native Linux game.

### With a PS5 controller

Plug it in with USB, or hold **Create** and **PS** until the light flashes and pair it over Bluetooth. On a
Deck, pair it under **Settings > Bluetooth**. It can join while the game is running, and the race pauses if it
drops out. Rumble works. Adaptive triggers, the touchpad and motion steering are not used.

If the prompts show A and B, set **Options > Button labels** to PlayStation.

## Controls

| | PS5 | Deck / Xbox | Keyboard |
|---|---|---|---|
| Accelerate | R2 or Cross | R2 / RT or A | W / Up |
| Brake, reverse | L2 or Circle | L2 / LT or B | S / Down |
| Steer | Left stick or D-pad | Left stick or D-pad | A D / Left Right |
| Drift, trick | R1 | R1 / RB | Space |
| Climb, dive in flight | Left stick or D-pad back, forward | Left stick or D-pad back, forward | Brake, drift |
| Use item | L1 or Square | L1 / LB or X | E |
| Look back | Triangle | Y | Q |
| Pause | Options | Menu | Esc |

### Driving well

![Gliding over the lagoon](docs/glide.jpg)

- **Drift boost:** hold drift while turning. Steer into the bend to tighten the slide and charge it
  faster, or out of it to widen. Sparks go teal, gold, then magenta. Release for a boost.
- **Clean exit:** let go when the kart points down the road for a bigger boost.
- **Linked drifts:** start another drift soon after a boost and it begins part charged.
- **Trick:** press drift in the air off a ramp for a boost on landing.
- **Glide:** blue ramps launch you into the air and a wing opens by itself. Climbing is slower and
  diving is faster. Steer through the gold hoops for a boost. Attacks still reach you up there, and
  a hit costs height.
- **Coins:** each one you carry, up to ten, raises your top speed a little. Being hit knocks three out,
  and anyone can pick them up.
- **Slipstream:** tuck in close behind another kart for a moment and you are slung forward.
- **Rocket start:** press the accelerator just before GO, during the last second.
- **Guard:** hold the item button to drag a Bolt Disc, Seeker, Goo Trap or Decoy Crystal behind you.
  It blocks one attack from the rear and spins anyone who drives into it. Let go to use it.
- **Mind the tide:** on Coral Coast the sea rises as the race goes on. The low roads are quick on lap
  one and under water by lap three.
- **Aim:** hold the stick forward or back as you let go of an item. Bolt Discs can be fired behind
  you, and Goo Traps and Decoy Crystals can be lobbed ahead. On a keyboard, hold look back instead.
- **Orbit Blades:** press the item button with empty hands to fling them one at a time, either way.

## Race together

![Picking a racer](docs/racers.jpg)

| Split screen | Prize giving |
|---|---|
| ![Four players racing](docs/split.jpg) | ![The podium](docs/podium.jpg) |

**Grand Prix** is a cup of four races for points, and ends on the podium. The eight cups run from gentle to
fierce. **Single Race** is one track of your choice. **Split screen** seats two to four people, who each pick a racer and a kart.

Pick a speed class before you race. 50cc is gentle, 150cc is the standard, and 200cc is fast enough that you
will need the brakes. Each cup has a trophy to win in every class, and best laps are kept for each one.

**Rivals** sets how good the computer drivers are. All of them follow a racing line, drift, collect coins, use slipstreams
and choose when to use an item. Better ones make fewer mistakes.

In **Options**, two players can have their pictures stacked or side by side, and **Drift assist** helps newer
players hold a slide.

## Garage

![The garage](docs/garage.jpg)

Each racer keeps their own kart. Bodies, tyres and wings change how it drives. Everything else is for looks.

| Slot | Choices |
|---|---|
| Body | 16: Dart, Brute, Comet, Bubble, Hopper, Hauler, Teapot, Mainframe, Vintage, Wedge, Banana, Saucer, Tub, Rocket, Loco, Tractor |
| Tyres | 12, from slicks and mud tyres to compact discs and doughnuts |
| Wing | 11, or none. One is a rubber duck |
| Glider | 5: Delta, Parasol, Bat Wing, Paper Plane, Biplane |
| Aerial | 11 things to wave about on the end of it, or none |
| Number | 1 to 99, or none |
| Underglow | 36 colours, or off |
| Paint, trim, rims | 36 colours each, and chrome for the rims |
| Finish | 12, including metallic, pearl, carbon and chameleon |
| Pattern | 18, including flames, camo, tiger stripes and circuit board |

**Random** builds a surprise, and **Reset** brings back the racer's own kart.

## Items

You can hold two at once. The further back you are, the stronger they get. When one of yours hits somebody, their
face pops up on your screen.

| Item | Effect |
|---|---|
| Turbo Cell, Triple Turbo | Speed burst |
| Coin Stash | Three coins at once |
| Bolt Disc | Flies straight and bounces off barriers |
| Seeker | Chases the racer in front |
| Orbit Blades | Circle your kart, hitting anyone close and stopping shots |
| Grapple Hook | Reels you in to the racer in front |
| Goo Trap | Dropped behind you |
| Decoy Crystal | Looks like an item box, but is not |
| Bubble Shield | Blocks one hit |
| Phantom | Turns you see-through and steals an item |
| Firefly Swarm | Hunts down the next three racers ahead |
| Pocket Twister | Roams up the road, tossing karts |
| EMP Pulse | Slows everyone ahead |
| Overdrive | Fast and untouchable for a few seconds |

## Tracks

![All 32 tracks](docs/tracks.jpg)

| Ember Canyon | Neon Skyway |
|---|---|
| ![Ember Canyon](docs/canyon.jpg) | ![Neon Skyway](docs/neon.jpg) |
| **Frostfall Peak** | **Tanglewood Temple** |
| ![Frostfall Peak](docs/frost.jpg) | ![Tanglewood Temple](docs/jungle.jpg) |
| **Coral Coast at high tide** | **Coral Coast's sea caves** |
| ![High tide](docs/coast-tide.jpg) | ![Sea caves](docs/coast-caves.jpg) |

Every track has its own song, and the menus have the main theme. The game plays them from notes written in the
code, so there are no recordings to download.

## Graphics and speed

With **Options > Resolution** on Automatic, the game draws a slightly smaller picture when frames run late,
and goes back up when it can. **Graphics** sets shadows and effects, and **Frame rate** shows a counter.

**Graphics > Ray Traced** adds true reflections to smooth roads and water. It needs a graphics card with ray
tracing, and a restart after choosing it.

## Work on it

| File | What lives there |
|---|---|
| `src/places/` | The tracks, one file for each kind of place. [docs/tracks.md](docs/tracks.md) shows how to add one |
| `src/tracks.rs` | The order of the tracks, and the cups |
| `src/track.rs`, `src/road.rs`, `src/land.rs` | Turning a track's data into road and land |
| `src/ctx.rs`, `src/look.rs` | Helpers for scenery, and how a place looks |
| `src/racers.rs` | Characters, kart parts, colours and stats |
| `src/kart.rs` | Driving physics and handling constants |
| `src/items.rs` | Items and the odds of getting them |
| `src/ai.rs` | Computer drivers |
| `src/world.rs` | Putting a world together, and what moves in it |
| `src/rays.rs` | Ray traced reflections |
| `src/visual.rs` | Putting karts together from parts, and driver animation |
| `src/shaders/model.wesl` | Paint finishes and patterns |
| `src/pad.rs` | Controllers and button names |
| `src/view.rs` | Cameras, graphics quality and automatic resolution |
| `src/ui.rs` | Menus and HUD |
| `src/audio.rs` | Sound effects, and the synthesiser that plays the music |

`cargo test` checks the track geometry, the saved files and the models, and has every racer lap every track.

To take screenshots without opening a window:

    cargo run --release -- --shots out --track 2 --at 5,20 --moments drift,air

Settings, karts and best laps are saved in `~/.local/share/ultra-kart/save.txt`.

### Models

All the models are made in Blender for this game. The files are in `art/blend`, and each is generated by the
Python scripts beside it.

| To | Run |
|---|---|
| Use a `.blend` file you edited by hand | `art/export.sh karts`, with the file's name |
| Check models for faults | `art/audit.sh`, or `art/audit.sh karts` for one file |
| Make every `.blend` file again, check it and export it | `art/rebuild.sh`, which overwrites edits made by hand |

Rebuild the game afterwards. The audit looks for loose points, lost colour, flickering or inside-out faces and
parts that hang in the air.

`art/detail.py` has the small parts that buildings share, such as roof tiles, brickwork, planks and thatch.

To add a kart body, write a function for it in `art/garage.py`, then add a line to `BODIES` in `src/racers.rs`.
Tyres, wings, gliders and aerials work the same way. Add new ones at the end of their list, because saved karts
go by position.

### Releases

GitHub tests and builds every push. To publish a release, set the new `version` in `Cargo.toml`, commit it, then
push a tag with the same number, such as `v1.2.3` for version `1.2.3`.

## Licence

Ultra Kart is free software under the [GNU General Public License](LICENSE), version 3 or later.
The mascots belong to their own projects. [CREDITS.md](CREDITS.md) lists their artists and licences, and two
of them, Konqi and Wilber, are under version 3 only. [THIRD-PARTY.txt](THIRD-PARTY.txt) holds the licences of
the libraries. After changing one, run `scripts/notices.py`.
