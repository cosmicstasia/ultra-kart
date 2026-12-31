<h1><img src="assets/logo.png" width="480" alt="Ultra Kart"></h1>

Ultra Kart is a free arcade kart racer, written in Rust and built with the Steam Deck in mind. Race ten free
software mascots and six originals over 32 tracks, alone or in split screen. Every racer has their own
kart, and you can take any of them apart in the garage.

![A race along Coral Coast](docs/coast.jpg)

- **16 racers,** from Ferris, Tux and the Go gopher to a triceratops
- **18 karts,** including a teapot, a bathtub, a steam engine and a flying saucer
- **32 tracks in eight cups,** each a whole place of its own with its own song, and all of it again in a mirror
- **Four speed classes,** from 50cc to 200cc, with trophies to win in each
- **Time trials,** with medals to win on every track and ghosts to race and share
- **Battle mode,** popping balloons in a castle courtyard
- **24 parts to win,** from a lunar rover to a coat of lava
- **17 items,** most of which can be aimed, dodged or blocked
- **Split screen for up to four,** on controllers or a shared keyboard
- **One file to download,** with nothing to install and no account

[Play it](#play-it) · [Controls](#controls) · [Time trials](#time-trials) · [Battle](#battle) · [Garage](#garage) · [Items](#items) · [Work on it](#work-on-it) · [Made with AI](#made-with-ai) · [License](#license)

![All sixteen racers in the karts they start with](docs/karts.jpg)

## Play it

### Download it

Get `Ultra-Kart-x86_64.AppImage` from the newest [release](https://github.com/cosmicstasia/ultra-kart/releases).
It runs on 64-bit Linux and the Steam Deck, and needs a graphics card with Vulkan. Keep it in a folder of your own,
such as `~/Applications`, then allow it to run:

    chmod +x Ultra-Kart-x86_64.AppImage
    ./Ultra-Kart-x86_64.AppImage

**It keeps itself up to date.** While you play, it looks on GitHub for a new version and downloads it, which is
about 200 MB. The menu then offers a restart, or you get the new version next time you play. Your saves and any
shortcuts stay as they are. To stop this, set **Options > Updates** to Off.

If it says that it cannot mount, install your system's `fuse3` package. Starting it with `--appimage-extract-and-run`
works too, but leaves about 260 MB in `/tmp` until you restart.

### On a Steam Deck

1. In Desktop Mode, download the AppImage as above. Right-click it, open **Properties > Permissions** and allow it to
   run as a program.
2. In Steam, choose **Games > Add a Non-Steam Game**, browse to it and add it.
3. Launch it from Gaming Mode with the standard **Gamepad** controller layout.

Leave Proton off, because this is a native Linux game.

### From the source

You need [Rust](https://rustup.rs) and a graphics card with Vulkan.

    cargo run --release

F11 toggles full screen. `flake.nix` has a development shell for NixOS.

`scripts/build-deck.sh` builds the AppImage into `dist`, along with `ultra-kart-steamdeck.tar.gz`, which has the same
game as a plain program that never updates itself. It needs podman or docker.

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

![Gliding over the lake at Wraithmoor](docs/glide.jpg)

- **Drift boost:** hold drift while turning. Steer into the bend to tighten the slide and charge it
  faster, or out of it to widen. Sparks go teal, gold, then magenta. Release for a boost.
- **Clean exit:** let go when the kart points down the road for a bigger boost.
- **Linked drifts:** start another drift soon after a boost and it begins part charged.
- **Trick:** press drift in the air off a ramp for a boost on landing.
- **Glide:** blue ramps launch you into the air and a wing opens by itself. Climbing is slower and
  diving is faster. Steer through the gold hoops for a boost. Attacks still reach you up there, and
  a hit costs height.
- **Spin turn:** accelerate, brake and steer together to spin on the spot.
- **Coins:** each one you carry, up to ten, raises your top speed a little. Being hit knocks three out,
  and anyone can pick them up.
- **Slipstream:** tuck in close behind another kart for a moment and you are slung forward.
- **Rocket start:** press the accelerator just before GO, during the last second.
- **Guard:** hold the item button to drag a Bolt Disc, Seeker, Goo Trap or Decoy Crystal behind you.
  It blocks one attack from the rear and spins anyone who drives into it. Let go to use it.
- **Mind the tide:** on Coral Coast the sea rises as the race goes on. The sand is open for two laps
  and under water on lap three.
- **Aim:** hold the stick forward or back as you let go of an item. Bolt Discs can be fired behind
  you, and Goo Traps and Decoy Crystals can be lobbed ahead. On a keyboard, hold look back instead.
- **Orbit Blades:** press the item button with empty hands to fling them one at a time, either way.

### Magnetic hover sections

![A side-by-side Flux Link on Orbit Station, and hovering down the canal on Lantern Night](docs/hover.jpg)

Cyan gates lift your kart and fold the wheels flat. Drifts charge **18% faster**.
Brush a rival side by side at speed for **Flux Link**. Both drivers get a 0.65 second
boost, then the coils need 1.5 seconds to recharge. Amber gates put you back on tires.

Three tracks have a stretch of it: the boulevard on Neon Skyway, the solar sails on Orbit Station
and the canal on Lantern Night.

## Race together

![Picking a racer](docs/racers.jpg)

| Split screen | Prize giving |
|---|---|
| ![Four players racing](docs/split.jpg) | ![The podium](docs/podium.jpg) |

**Grand Prix** is a cup of four races for points, and ends on the podium. The eight cups run from gentle to
fierce. **Single Race** is one track of your choice. **Split screen** seats two to four people, who each pick a racer and a kart.

Pick a speed class before you race. 50cc is gentle, 150cc is the standard, and 200cc is fast enough that you
will need the brakes. Each cup has a trophy to win in every class, and best laps are kept for each one.

**Mirror**, on the cup and track pages, swaps left and right on every track. Mirrored races have trophies, medals and
best laps of their own.

**Rivals** sets how good the computer drivers are. All of them follow a racing line, drift, collect coins, use slipstreams
and choose when to use an item. Better ones make fewer mistakes.

Every racer has their own voice, celebration, sulk and way of taking a hit. **Racer voices** in **Options** turns the voices off.

In **Options**, two players can have their pictures stacked or side by side, and **Drift assist** helps newer
players hold a slide.

## Time trials

![Chasing the gold ghost along Coral Coast](docs/trial.jpg)

Three laps alone, with three boosts and no item boxes, against the ghosts of earlier runs. The number under the
clock is how far ahead or behind you are.

Every track has a bronze, silver and gold ghost in each speed class, and you win a medal by matching its time. The
track page shows what each ghost drives, which is a good hint about what suits the course. Afterwards, **Change
kart** goes straight to your parts, then back to the same track.

**Ghost** picks who to race. Unless you change it, that is your own best and the next medal you have yet to win.

### Sharing ghosts

Your best runs are in `~/.local/share/ultra-kart/ghosts`, one small file for each track and class, such as
`coral-coast-150cc.ukg`. Send one to a friend, who can drop it on the game's window or put it in the `friends`
folder beside their own. Rename the file to change the name it goes by.

## Battle

![A battle in the Castle Courtyard](docs/battle.jpg)

Everyone starts in the Castle Courtyard with three balloons. Hit somebody with an item, or ram them while boosting, to
pop one and score. Lose all three and you are soon back with fresh ones, one point down. Whoever has the most
when time runs out wins.

The Grapple Hook steals a balloon from close range, and a Crown Comet goes for the leader. Battles
last two, three or five minutes, alone against seven rivals or with friends in split screen.

## Garage

![Choosing a kart alone and on a shared screen](docs/kart-setup.jpg)

Choose a racer, then build your kart before picking the cup or track. Use up and down to
select a part and left and right to change it. **Ready** locks your setup. In split screen
everyone can edit at once. Press **Back** to unlock your kart while another driver is still
choosing. The standalone Garage is also available from the title screen.

Highlight **Tires** to see the wheels deploy and inspect their illuminated tread.
All 14 designs have their own texture and trail color. [See most of them](docs/hover-tires.jpg).

Each racer keeps their own kart. Bodies, tires and wings change how it drives. Everything else is for looks.

No racer or part is better than another. Each gives up something for what it does well, and the course decides what that is worth:

| Stat | What it does | Good on |
|---|---|---|
| Speed | Higher top speed | Long straights: Thunderhead, Coral Coast, Pharaoh's Dunes |
| Accel | Back up to pace sooner, and longer boosts from drifts | Courses that keep slowing you down: Firefly Swamp, Harvest Hollow |
| Handling | Tighter turns, and drifts that charge faster | Tight corners and ice: Penguin Floe, Harvest Hollow, Midnight Metro |
| Weight | Shoves others, shrugs off hits, wind and walls, and carries a boost for longer | Rough company: Motherboard, Neon Skyway, Sugar Rush Valley |
| Off-road | Speed on sand, snow, dirt and moss, through mud and water, and grip on ice | Firefly Swamp, Tanglewood Temple, Prospector's Gulch, Penguin Floe |

| Slot | Choices |
|---|---|
| Body | 18: Dart, Brute, Comet, Bubble, Hopper, Hauler, Teapot, Mainframe, Vintage, Wedge, Banana, Saucer, Tub, Rocket, Loco, Tractor, Rover, Swan |
| Tires | 14, from slicks and mud tires to compact discs and doughnuts |
| Wing | 13, or none. One is a rubber duck |
| Glider | 7: Delta, Parasol, Bat Wing, Paper Plane, Biplane, Butterfly, Balloons |
| Antenna | 15 things to wave about on the end of it, or none |
| Number | 1 to 99, or none |
| Underglow | 36 colors, or off |
| Paint, trim, rims | 36 colors each, and chrome for the rims |
| Finish | 18, including metallic, pearl, carbon and chameleon |
| Pattern | 24, including flames, camo, tiger stripes and circuit board |

**Random** builds a surprise, and **Reset** brings back the racer's own kart.

### Parts to win

![Lava, Galaxy and Aurora finishes, with the Rover body and the Trophy and Phoenix wings](docs/prizes.jpg)

The last few choices in most slots have a padlock until you win them. You can look at them on your kart, and the garage
says what each one takes. Any speed class counts unless it says otherwise, and so do mirrored races.

| Win | Get |
|---|---|
| Kernel, Compiler, Terminal, Daemon Cup | Disco Ball antenna, Bricks pattern, Frost finish, Lava finish |
| Patch, Socket, Cluster, Root Cup | Plaid pattern, Gem tires, Galaxy finish, Rover body |
| Every cup | Trophy wing |
| A cup at 200cc | Web pattern |
| A mirrored cup, every mirrored cup | Butterfly glider, Planet antenna |
| 1, 6, 12, 20 time trial medals | Sunburst pattern, Pineapple antenna, Pinwheel tires, Balloons glider |
| 32, 48, 72 time trial medals | Phoenix wing, Swan body, Aurora finish |
| 1, 4, 8, 16, 32 time trial golds | Medal antenna, Dazzle pattern, Hologram finish, Comets pattern, Solid Gold finish |

A gold counts as three medals, since you win the bronze and silver with it. None of these parts is faster than the
rest. Trophies and medals you already have count.

## Items

You can hold two at once. The further back you are, the stronger they get. When one of yours hits somebody, their
face pops up on your screen.

| Item | Effect |
|---|---|
| Turbo Cell, Triple Turbo | Speed burst |
| Coin Stash | Three coins at once, and a short burst of speed |
| Bolt Disc | Flies straight and bounces off barriers |
| Seeker | Chases the racer in front |
| Crown Comet | Hunts first place, circles the target and dives. The blast can catch anyone within 5.5 meters |
| Bass Blast | Knocks nearby rivals into a spin and clears traps, projectiles and incoming Comets |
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

![A Crown Comet closing in, and a Bass Blast](docs/items.jpg)

### Countering a Crown Comet

Only the back half of the field can draw a Comet. A warning at the bottom of the screen
means it has picked you. Once it circles you, giving up first place won't shake it. Get clear of the pack if you're about
to be caught in someone else's blast.

If you have Bass Blast ready, hit the item button as it dives. The wave
grows to ten meters, so you can also protect another racer in split screen or clear a row of traps.
A Bubble Shield can absorb the hit, but trailing an item behind your kart won't help.

## Tracks

Each track is modelled as one place, from the road to the horizon, and no two are alike. You drive through a birthday
cake, down the coils of a neon dragon, and round the platter of a spinning hard disk.

See the [race guide](docs/courses.md) for where all 32 go, their hazards and measured lap times.

![All 32 tracks](docs/tracks.jpg)

| Ember Canyon | Neon Skyway |
|---|---|
| ![Ember Canyon](docs/canyon.jpg) | ![Neon Skyway](docs/neon.jpg) |
| **Frostfall Peak** | **Tanglewood Temple** |
| ![Frostfall Peak](docs/frost.jpg) | ![Tanglewood Temple](docs/jungle.jpg) |
| **Coral Coast at high tide** | **Coral Coast's crystal cave** |
| ![High tide](docs/coast-tide.jpg) | ![Crystal cave](docs/coast-caves.jpg) |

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
| `art/coral.py` and the other 31 | The tracks, one file for each. [docs/tracks.md](docs/tracks.md) shows how to add one |
| `art/course.py`, `art/place.py` | Tools for making tracks |
| `src/places/` | How each kind of place looks and sounds |
| `src/tracks.rs` | The order of the tracks, and the cups |
| `src/course.rs` | Reading tracks, and driving on them |
| `src/track.rs`, `src/road.rs`, `src/land.rs` | The racing line and hazards, what is drawn on the road, and water |
| `src/ctx.rs`, `src/look.rs` | Helpers for scenery, and how a place looks |
| `src/racers.rs` | Characters, kart parts, colors and stats |
| `src/kart.rs` | Driving physics and handling constants |
| `src/items.rs` | Items and the odds of getting them |
| `src/blast.rs` | Shock waves, blasts and the target under a Comet's victim |
| `src/ai.rs` | Computer drivers |
| `src/trial.rs` | Time trials, and recording and replaying ghosts |
| `src/battle.rs`, `src/arena.rs` | Battle mode, and the places for it |
| `src/unlocks.rs` | Parts to win, and what wins them |
| `src/world.rs` | Putting a world together, and what moves in it |
| `src/rays.rs` | Ray traced reflections |
| `src/visual.rs` | Putting karts together from parts, and driver animation |
| `src/shaders/model.wesl` | Paint finishes and patterns |
| `src/pad.rs` | Controllers and button names |
| `src/view.rs` | Cameras, graphics quality and automatic resolution |
| `src/ui.rs` | Menus and HUD |
| `src/update.rs` | Updates of the AppImage |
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

Rebuild the game afterwards. The audit looks for loose points, lost color, flickering or inside-out faces and
parts that hang in the air.

`art/detail.py` has the small parts that buildings share, such as roof tiles, brickwork, planks and thatch.

Racers are sculpted: `art/sculpt.py` has the tools, `art/anatomy.py` the eyes, mouths, hands and outfits they share, and
`art/characters.py` and `art/mascots.py` the racers themselves.

To add a kart body, write a function for it in `art/garage.py`, then add a line to `BODIES` in `src/racers.rs`.
For a new tire, also define its luminous tread in `src/visual/hover.rs`. Wings, gliders and antennas work the same way as bodies. Add new ones at the end of their list, because saved karts
go by position. A part that has to be won is made in `art/prizes.py` and also needs a line in `src/unlocks.rs`.

### Releases

GitHub tests and builds every push. To publish a release, set the new `version` in `Cargo.toml`, commit it, then
push a tag with the same number, such as `v1.2.3` for version `1.2.3`. Every copy of the AppImage then updates to it,
so play it first.

## Made with AI

AI was used for everything made for this game: the code, tracks, models, music, artwork, writing and tests. It was built with [Claude](https://claude.com/claude-code), directed and play tested by a person.

The mascots are based on characters by their own artists, and the ground textures, most sound recordings and the fonts are free work by others, not generated for this game. [CREDITS.md](CREDITS.md) lists them all.

## License

Ultra Kart is free software under the [GNU General Public License](LICENSE), version 3 or later.
The mascots belong to their own projects. [CREDITS.md](CREDITS.md) lists their artists and licenses, and two
of them, Konqi and Wilber, are under version 3 only. [THIRD-PARTY.txt](THIRD-PARTY.txt) holds the licenses of
the libraries. After changing one, run `scripts/notices.py`.
