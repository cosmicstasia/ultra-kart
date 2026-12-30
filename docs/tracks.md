# Making a track

For the tracks themselves and how to drive them, see the [race guide](courses.md).

A track is one modelled place. A Python script in `art/` runs in Blender, lays the road, shapes the land round it, builds
what stands there, and writes one file to `assets/courses`. Karts drive on that model.

## The shortest track that works

Save this as `art/paddock.py`:

```python
"""Paddock Loop: once round a field."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from place import *

P = Place('paddock', [
    #  x     z    y  half  left  right  section
    (-80,    0,   4, 8.5,  10.,  10., 'start'),
    (80,     0,   4, 8.5,  10.,  10.),
    (190,   60,   7, 8.5,  10.,  10., 'hill'),
    (190,  180,  12, 8.5,  10.,  10.),
    (60,   240,   8, 8.5,  10.,  10.),
    (-80,  220,   5, 8.5,  10.,  10., 'home'),
    (-190, 170,   4, 8.5,  10.,  10.),
    (-200,  60,   4, 8.5,  10.,  10.),
], ['coast', 'meadow'])
S, on = P.S, P.on
height = P.settle(lambda x, z: 3 + 9 * fbm(x, 0, z, 0.011, 4, 5), 46, 6)          # low hills, eased up to the road
P.land((-280, -8, -90), (280, 40, 320), height)
P.roads(slope=0.6)                                                                  # seat the road, clear the air above
P.skin(lambda p, n, shade: P.wild(p, n, shade, (0.3, 1.2)), 0.05)                   # soil, grass, rock, paving
P.lay((2, on('hill', 10, -10), 14), soft=2)                                         # dirt up the hill
P.walls()
P.fence((0, P.len), 0, [(0.4, 0.6, 0.1, 0xFFF8EA), (0.9, 1.1, 0.1, 0xFFF8EA)], (3, 1.2, 0.12, 0xFFF8EA))
P.keep()                                                                            # nothing may stand on the road from here on
P.scatter(['appletree', 'tree'], 170, (-270, -80, 270, 310), size=(0.9, 1.6))
P.boxes(S['hill'][0] + 20, -4, 0, 4)
P.boxes(S['home'][0] + 60, -4, 0, 4)
P.pads((100, 0), (S['hill'][0] + 120, 4), (S['home'][0] + 20, -4), (S['home'][0] + 150, 0))
P.kick(S['hill'][0] + 180)
P.save()
```

Then build it, which takes a few seconds:

    art/courses.sh paddock

To put it in the game:

1. Add `"paddock"` to `FILES` in `src/course.rs`.
2. Give it a `TrackDef` in one of the files in `src/places`. That holds its name, look, song and gravity:

   ```rust
   pub const PADDOCK: TrackDef = TrackDef {
       name: "Paddock Loop",
       blurb: "One line shown under the name",
       course: "paddock",
       look: &SUMMER,
       ..BASE
   };
   ```
3. Add it to `TRACKS` in `src/tracks.rs`, and to a cup in `CUPS`.
4. Add a picture for the menus: `assets/tracks/N.png`, 440 by 280, where N is its place in `TRACKS`.
5. [Record its medal ghosts](#medal-ghosts).

While a development build is running, building the track again swaps the new one in under the karts.

`art/courses.sh` on its own builds every track, in about two minutes.

## Start with the place

What makes a track worth driving is that it could not be anywhere else. Before drawing a road, decide what the place is, and
what you would tell someone about it afterwards: the one where you drive through a cake. If a track could be swapped for
another without anybody noticing, start again.

- **Go through things,** not past them. A tower with a road through the middle beats ten beside it.
- **Show the next thing early.** From the start of Tanglewood Temple you can see the stone face you are about to enter.
- **Vary the height.** A climb, a drop and a road that crosses over itself do more than another bend.
- **Give every stretch its own floor, light and sound of space.** Out of a dark tunnel into the open is worth building twice.
- **Only add what fits.** Not every track needs a tunnel, a flight or a hazard.

## Laying the road

Each control point is `(x, z, height, half-width, left wall, right wall)`, in meters, and the ones with a name after them start a
section. Where the walls stand well back, the ground between is verge, which slows karts. Half-widths of 8 to 10 leave room for
eight karts.

`S['hill']` is where a section starts and ends, in meters along the lap, and `on('hill', 10, -10)` is the same with the ends moved.
Sideways, minus is left. The build prints every section, and says `TIGHT` where a bend is too sharp to drive.

| Call | What it does |
|---|---|
| `flat`, `hump`, `waves`, `camber` | Shape the road itself |
| `deck` | A bridge, with nothing holding it up unless you build it |
| `tunnel`, `indoor` | A bore through the land, or a stretch under a roof you build |
| `jump`, `flight` | A gap, and a glider flight with hoops |
| `settle`, `land`, `add`, `crag` | Heights that ease up to the road, the block of ground, and shapes joined to it or cut out |
| `roads`, `skin`, `hills` | Seat the road, turn the block into ground, and carry on to the horizon |
| `lay` | Which of the look's four road surfaces goes where |
| `walls` | What karts bump into |

Road surfaces come from `way` in the look. Sand, snow, dirt and grass kick up dust, and suit karts with a good off-road stat.

## Building on it

| Call | For |
|---|---|
| `fence`, `curb`, `line`, `sides` | The edges of the road and its paint |
| `shell`, `hollow`, `portal`, `arcs` | Rooms, pipes and arches that follow the road |
| `arches`, `trestle`, `truss` | What holds bridges up |
| `beam`, `tube`, `lathe`, `block`, `sculpt` | Building by hand |
| `put`, `row`, `scatter`, `verge` | Models from the packs in `art/blend`, one at a time or many |
| `part` | Anything that spins, swings or bobs |
| `keep` | Reserve the road, so that nothing placed later stands on it |

`L.frame(s)` and `P.edge(s, side)` say where things are. The other tracks are the best reference: `clockwork.py` for machines,
`cinder.py` for rock, `lantern.py` for a town.

## What there is to do

| Call | What it does |
|---|---|
| `boxes(s, *across)` | A row of item boxes |
| `pads((s, across), ...)` | Boost pads |
| `kick(s, across)` | A small ramp for tricks |
| `machine(kind, s, across, every, phase, half)` | `stomp`, `vent`, `flame`, `bolt`, `spring` or `cross`, on a beat |
| `zone(kind, span, (left, right), strength)` | `belt`, `wind` or `bog`, over part of the width |
| `island`, `split` | Something to steer round |
| `c.mark('mover', s, reach, rate)` | Something that goes back and forth across the road |
| `c.mark('ice', start, 0, end)`, `c.mark('hover', start, 0, end)` | A slippery stretch, and a magnetic one |

Keep the first straight calm so that eight karts can spread out. After something hard, let the driver breathe before the next one, and
save something for the finish. Put a pad on the opposite side from a half row of boxes and there is a choice to make.

## Looks

A `Look` in `src/look.rs` holds the sky, light, fog, surfaces, liquid and weather. Start from `look::BASE`, or from another look in
the same file, and change what differs. `packs` names the Blender models to load. The function given as `place` can add grass,
balloons, birds and other things that the game makes itself, with the helpers in `src/ctx.rs`.

## Checking it

`cargo test` has every racer lap every track, flies each flight with every input, and sets off each machine. It also drives a slow kart
at every gap, and fails if any ground or scenery pokes up through a road.

To look at it without opening a window:

    cargo run --release -- --shots out --track N --at 5,20,35 --clean
    cargo run --release -- --shots out --track N --tour --at 2,5,8
    cargo run --release -- --shots out --track N --clean --at 6,7 --eyes "0,20,0,30,5,0;0,20,0,-30,5,0"

`--eyes` stands the camera somewhere and points it: from x, y, z, to x, y, z, one after another. `--moments m0,m1` takes a picture
on the way up to the first and second machine.

### Driving and replay checks

Run `cargo test --offline ai_laps_every_track -- --nocapture` to see the median times.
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

### Kart setup checks

The headless menu can send simultaneous button presses to individual players.
Use `--keys` for shared menu navigation and `--inputs` for time, player number
and button name. Give the capture its own save directory when testing menus.

    XDG_DATA_HOME="$PWD/target/setup-saves" cargo run --offline -- --menu --players 4 --shots target/setup \
      --keys 0.5:Enter,1:Enter --inputs 1:2:Ready,1:3:Ready,1:4:Ready,2:2:Down,2:3:Right,3:4:Ready --at 1.9,2.9,4
