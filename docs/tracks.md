# Making a track

For the individual courses and driving tips, see the [race guide](courses.md).

A track is data plus one function that decorates it. Tracks live in `src/places`, one file for each
kind of place, and the shared code turns them into road, land, scenery, a minimap and a racing line.

![Neon Skyway, Windmill Meadows, Ember Canyon and Oasis Bazaar](course-gallery.jpg)

## The shortest track that works

```rust
pub const PADDOCK: TrackDef = TrackDef {
    name: "Paddock Loop",
    blurb: "One line shown under the name",
    path: Path::Corners(1., &[
        // x, z, how wide the bend is, height
        (160., 0., 60., 6.),
        (150., 200., 50., 10.),
        (-150., 200., 50., 10.),
        (-160., 0., 60., 6.),
    ]),
    land: Land::Hills(10., 40.),
    look: &LOOK,
    place: paddock,
    pads: &[(95., 0.), (320., -0.4), (520., 0.5), (770., 0.)],
    boxes: &[(95., Lineup::Split), (320., Lineup::Right), (520., Lineup::Left), (810., Lineup::Sweep)],
    ..BASE
};

fn paddock(x: &mut Ctx) {
    x.wild(&["appletree", "tree"], 170, (7., 90.), (0.9, 1.6));
}
```

Then add it to `TRACKS` in `src/tracks.rs` and to a cup in `CUPS`. A new track also needs a picture
for the menus: `assets/tracks/N.png`, 440 by 280, where N is its place in `TRACKS`.

## Saying where

For `Path::Points`, positions are fractions of a lap. For `Path::Corners`, they count
segments from zero, alternating straights and bends. For example, `0.5` is halfway
through the first segment and `6.5` is halfway through segment 6.

Sideways positions run from -1 at the left edge to 1 at the right edge. Belts and bogs
follow the local width. On corner tracks, `widths: &[(2.1, 2.9, 8.5)]` makes a 17 m
wide stretch in segment 2. The edges ease in and out and return to the base width
at jumps and flights. Point tracks set their half-width directly at each control point.

**Pads, box formations and shortcut apexes use meters from the start** on both path types.
A pad occupies the next five meters. A box formation uses the local width at each pickup.
Pair a left or right half-row with a pad on the opposite side, or put a center pad in a
split. Leave a sweep clear for six meters either side. Each slot is shared by rendering,
pickup collisions and AI steering. Check these distances after a path edit.

## Banking a hover section

On Orbit Station, `hover: &[(136., 616., -0.96)]` starts the field 136 meters from
the grid, ends it at 616 meters and drops the right edge 0.96 meters per horizontal
meter. Use a positive slope for left bends. Keep the field clear of ramps, tidal roads,
forks and gaps. Allow 68 meters at either end for the deck to roll. The suspension
folds over the first 16 meters and retracts over the last 16.

Road geometry and collision use the same crossfall. The kart follows that surface,
with a visual suspension lift of 52 cm. Items and pickups still use the contact point.
The camera follows two thirds of the roll. A link needs two grounded racers on the
road, travelling together above 14 m/s, with charged coils and closing side contact.

## Designing a shortcut

The first value in `shortcut: Some((651., Route::Cache, Entry::Needle, "sunflower"))` is the distance
in meters from the start to the apex. Choose a continuous bend with space for the road to
widen over the preceding 55 meters and narrow again over the next 55. Keep the middle
38 meters clear of other hazards and junctions. The last value names a model from
the track's packs for the central island.

Choose `Cache` for coins, `Dash` for a boost or `Vault` for a trick ramp.
`Entry::Needle` widens the island at its midpoint. `Entry::Soft` hides the map marker
and crosses a 24 m bog. `Entry::Gust` adds wind confined to the side lane.
Omit `shortcut` entirely for a course with a different challenge. Run
`cargo test inside_routes -- --nocapture` to compare path lengths, then check the
approach with `--moments cut` in the screenshot harness.

## Pacing a lap

Build up, peak, then let the driver breathe before the next event. `cargo test laps_are_paced -- --nocapture`
prints every event on every lap in order, and fails if:

- the last 150 meters before the line hold nothing to decide
- a hazard stands where the karts line up on the grid
- a block, mover, press or flame waits right behind a bend of more than 50 degrees

Keep the first straight calm so eight karts can spread out. Save something for the finish.

## Going inside

Twelve tracks run through somewhere: under a lake, into a castle, down a hollow log. Give a track a `Hall` only where its place calls for one, and never the same kind twice. The other twenty stay open.

![The twelve interiors](interiors.jpg)

```rust
halls: &[Hall {
    from: 578., to: 716.,          // metres from the start line
    shape: Room::Gothic,           // Vault, Gothic, Flat, Cave or Corbel
    skin: Lining::Blocks(2.4, 1.2),
    hull: Hull::Castle,            // what it looks like from outside
    high: 17., grow: [8., 8.],     // crown at the gates, then extra width and height within
    dim: 0.4,                      // daylight left inside
    cols: [0xE4D9C2, 0xF7EFDD, 0xDDD6CC], // walls, ribs, outside
    light: [1., 0.72, 0.4],
    trims: &[Trim::Windows(0x3F6FE8)],
}],
```

The walls stand back by up to `grow` metres, less where another road or a flight is in the way. The ground is levelled beneath, and flying traffic climbs over the roof.

What makes the place its own belongs in the track's file. Take `Shell::new(x.t, 0)` and hang things in it: `by` finds a spot behind the barrier, `p` a spot across the room, `stand` places a model if there is room, and `shaft` and `pool` make light. `nave` in `sky.rs` and `station` in `neon.rs` are good ones to read. The test `halls_fit` checks that walls keep off the road and that the lining leaves room for karts and the camera.

## What a track can have

| Field | What it does |
|---|---|
| `width`, `widths` | Half-width of the road, and stretches that differ |
| `ramps` | `kicker` for tricks, `jump` over a gap, `launch` into a flight |
| `gaps`, `glides`, `hoops` | Missing road, flights, and boost hoops along them |
| `pads`, `boxes` | Authored pads and staggered item formations, at least four of each |
| `blocks`, `movers` | Solid ornaments, and hazards that go back and forth |
| `machines` | Things that act on a beat: `Stomp`, `Vent`, `Flame`, `Bolt`, `Spring`, `Cross` |
| `zones` | Belts, wind and bogs |
| `ice`, `surf`, `paved` | Slippery stretches, other road surfaces, and town streets |
| `bridges`, `open`, `arches` | Raised decks, stretches with no rail, and arches |
| `tidal`, `tide` | Low roads that flood as the race goes on |
| `tune` | The song: key, tempo, chords, instruments and the melody. `Tune` in `src/audio.rs` explains each part |
| `gravity`, `steep` | Share of normal gravity, and how hard bends are banked |

## Looks

A `Look` in `src/look.rs` holds the sky, light, fog, surfaces, rails, kerbs, liquid and weather. Start
from `look::BASE`, or from another look in the same file, and change what differs.

`packs` names the Blender models to load. Every `x.place("name", ...)` needs its model in one of them.

## Decorating

`Ctx` in `src/ctx.rs` does the fitting. Its helpers keep clear of the road, of flights and of each other.

| Helper | For |
|---|---|
| `prop`, `row`, `street`, `town` | One thing, a line, lamps, and rows of houses beside the road |
| `wild`, `scatter`, `grass` | Trees, rocks and undergrowth |
| `landmarks`, `clearings` | Big pieces in the widest open ground |
| `over`, `arches`, `tunnel` | Things the road goes through |
| `skyline`, `horizon`, `hang`, `afloat` | Far away, in the sky, and on the water |
| `moving`, `turning`, `traffic`, `flock`, `leapers` | Things that move |

## Checking it

`cargo test` has every racer lap every track, flies each flight with every input, checks that bends are not
too tight and that nothing solid stands in the way, sets off each machine, and builds each world.

To look at it without opening a window:

    cargo run --release -- --shots out --track N --at 5,20,35 --clean
    cargo run --release -- --shots out --track N --tour --at 2,5,8

`--moments m0,m1` takes a picture on the way up to the first and second machine.

### Driving and replay checks

Run `cargo test --offline ai_laps_every_track -- --nocapture` to see the median times.
A cup fails the check if the slowest course median is 13% or more above the fastest.
The other driving tests exercise 50cc, 100cc, 200cc, high water and extreme glide inputs.

On x86-64 Linux, `scripts/course-vms.sh` runs four isolated QEMU microVMs under KVM.
It packs the test executable and its runtime libraries into a temporary initramfs.
Set `KERNEL` to a readable Linux kernel with serial console support if the running
kernel image is elsewhere. Each guest uses four vCPUs, 768 MiB, no disk and no network.
Logs go to `target/course-vms/`.

`scripts/tune-vms.sh NAME` plays 2,304 full races between the computer drivers in sixteen more
guests, in a little over a minute. It covers every track, difficulty and speed class, and reports how close the
finishes are, what each item is worth, how the racers and parts compare, and where karts crash.
The races are the same every time, so `scripts/tune.py BEFORE AFTER` shows what a change did.
Logs go to `target/tune/NAME`. The sixth driver stands in for the player, so treat win
rates as a guide to the trend and not as a prediction for a person.

### Balancing racers and parts

Parts in `src/racers.rs` list what they do to acceleration, handling, weight and off-road. Top speed
is worked out from those, so that every part costs what it gives. The exchange rate is `RATE`, and
these measure whether it is right:

    KARTS=loose scripts/tune-vms.sh a      # stats at random: what each one is worth, course by course
    KARTS=mixed scripts/tune-vms.sh b      # parts at random: whether any is better than the rest
    KARTS=stacked scripts/tune-vms.sh c    # parts that all pull one way: where each kind of kart wins

After changing what a stat does in `src/kart.rs`, run `loose` and set `RATE` again.

Run `scripts/film-courses.sh` on a Vulkan host with FFmpeg. Each 150cc race has eight
drivers and one lap. The script saves silent 10 fps review footage, race logs and
event stills in `target/course-films/`. Allow several GiB. The renderer advances in
20 Hz steps, so this is a visual check and cannot measure device frame rates.
The first frame corresponds to four seconds on the screenshot clock.

Pass a directory and selected track indices to film only those courses, for example
`scripts/film-courses.sh target/course-films 2 23`. Use `--moments hover,surge` with
the screenshot harness to capture full wheel deployment and the first Flux Link.


### Medal ghosts

The ghosts that medals are won against are recordings of the computer driving. After changing a track, or how
karts drive, record them again:

    CARGO_PROFILE_DEV_OPT_LEVEL=3 cargo test record_medals -- --ignored --nocapture

It takes about a minute. Gold is the best of 96 strong runs in random karts, and silver and bronze are runs about
3% and 7% slower. A test fails if the ghosts no longer fit their tracks. Players' own ghosts are set aside if a
track's length has changed.

To see one, `--shots out --trial 2 --track 19 --at 20` races gold on Harvest Hollow (0 is bronze, 1 is silver).

### Course review

All four driving suites passed. The 4,096 solo laps across four classes and 64 extra
tidal laps recorded no falls. The 150cc medians ranged from 43.10 to 50.47 seconds.
The widest gap within a cup was 4.70 seconds in Root Cup.

The separate GPU capture reached the results screen on all 32 courses. One racer
fell in the eight-kart Moonlit Marina race. Four follow-up races, one per class,
finished without a fall. These runs sampled the chase camera on a desktop GPU.
They do not measure Steam Deck performance.

### Kart setup checks

The headless menu can send simultaneous button presses to individual players.
Use `--keys` for shared menu navigation and `--inputs` for time, player number
and button name. Give the capture its own save directory when testing menus.

    XDG_DATA_HOME="$PWD/target/setup-saves" cargo run --offline -- --menu --players 4 --shots target/setup \
      --keys 0.5:Enter,1:Enter --inputs 1:2:Ready,1:3:Ready,1:4:Ready,2:2:Down,2:3:Right,3:4:Ready --at 1.9,2.9,4
