# Making a track

A track is data plus one function that decorates it. Tracks live in `src/places`, one file for each
kind of place, and the shared code turns them into road, land, scenery, a minimap and a racing line.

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
    ..BASE
};

fn paddock(x: &mut Ctx) {
    x.wild(&["appletree", "tree"], 170, (7., 90.), (0.9, 1.6));
}
```

Then add it to `TRACKS` in `src/tracks.rs` and to a cup in `CUPS`. A new track also needs a picture
for the menus: `assets/tracks/N.png`, 440 by 280, where N is its place in `TRACKS`.

## Saying where

Most fields take an *at*. Below 1 it is a share of the lap, so `0.5` is halfway. From 1 up it counts
corners: `6.5` is midway between corners 6 and 7. The second form stays put when you move other corners.

Sideways positions run from -1, the left edge, to 1, the right edge.

## What a track can have

| Field | What it does |
|---|---|
| `width`, `widths` | Half-width of the road, and stretches that differ |
| `ramps` | `kicker` for tricks, `jump` over a gap, `launch` into a flight |
| `gaps`, `glides`, `hoops` | Missing road, flights, and boost hoops along them |
| `pads`, `boxes` | Boost pads and item boxes. Left out, sensible places are found |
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
