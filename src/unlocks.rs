//! Parts that have to be won, and what wins them.
//!
//! Nothing is counted here: cups and time trials keep their own records, and prizes follow from those.
//! What has been won stays won, even if a track changes later and its times are thrown away.
use crate::{race::*, racers::*, tracks::CUPS, trial::Trial, util::*};
use bevy::prelude::*;

/// Something to do to win a part.
#[derive(Clone, Copy, PartialEq, Debug)]
pub enum Feat {
    /// First place in this cup, in any class.
    Cup(usize),
    /// First place in this many different cups.
    Cups(usize),
    /// First place in this many cups in the fastest class.
    Fast(usize),
    /// First place in this many different cups with the tracks mirrored.
    Mirror(usize),
    /// This many time-trial medals of any colour.
    Medals(usize),
    Golds(usize),
}
pub struct Prize {
    pub slot: usize,
    pub choice: u8,
    pub feat: Feat,
}
const fn p(slot: usize, choice: u8, feat: Feat) -> Prize {
    Prize { slot, choice, feat }
}
pub const COUNT: usize = 24;
pub static PRIZES: [Prize; COUNT] = [
    p(TOPPER, 12, Feat::Cup(0)),
    p(PATTERN, 18, Feat::Cup(1)),
    p(FINISH, 12, Feat::Cup(2)),
    p(FINISH, 13, Feat::Cup(3)),
    p(PATTERN, 19, Feat::Cup(4)),
    p(TIRES, 12, Feat::Cup(5)),
    p(FINISH, 14, Feat::Cup(6)),
    p(BODY, 16, Feat::Cup(7)),
    p(WING, 13, Feat::Cups(8)),
    p(PATTERN, 23, Feat::Fast(1)),
    p(GLIDER, 5, Feat::Mirror(1)),
    p(TOPPER, 14, Feat::Mirror(8)),
    p(PATTERN, 20, Feat::Medals(1)),
    p(TOPPER, 13, Feat::Medals(6)),
    p(TIRES, 13, Feat::Medals(12)),
    p(GLIDER, 6, Feat::Medals(20)),
    p(WING, 12, Feat::Medals(32)),
    p(BODY, 17, Feat::Medals(48)),
    p(FINISH, 15, Feat::Medals(72)),
    p(TOPPER, 15, Feat::Golds(1)),
    p(PATTERN, 21, Feat::Golds(4)),
    p(FINISH, 16, Feat::Golds(8)),
    p(PATTERN, 22, Feat::Golds(16)),
    p(FINISH, 17, Feat::Golds(32)),
];

impl Prize {
    /// "Swan body", as it is called when it is won.
    pub fn name(&self) -> String {
        let mut b = RACERS[0].build;
        b.0[self.slot] = self.choice;
        let kind = match self.slot {
            BODY => "body",
            TIRES => "tires",
            WING => "wing",
            GLIDER => "glider",
            TOPPER => "antenna topper",
            FINISH => "finish",
            _ => "pattern",
        };
        format!("{} {kind}", b.describe(self.slot).0)
    }
    pub fn how(&self) -> String {
        match self.feat {
            Feat::Cup(c) => format!("Win the {}", CUPS[c].name),
            Feat::Cups(_) => "Win every cup".into(),
            Feat::Fast(_) => format!("Win a cup at {}", CLASS[CLASS.len() - 1].0),
            Feat::Mirror(1) => "Win a mirrored cup".into(),
            Feat::Mirror(_) => "Win every cup mirrored".into(),
            Feat::Medals(1) => "Win a medal in a time trial".into(),
            Feat::Medals(n) => format!("Win {n} time trial medals"),
            Feat::Golds(1) => "Win gold in a time trial".into(),
            Feat::Golds(n) => format!("Win {n} time trial golds"),
        }
    }
    /// How far along it is, and how far there is to go.
    pub fn progress(&self, set: &Settings, trial: &Trial) -> (usize, usize) {
        let first = |t: &[u8; BOOKS], books: std::ops::Range<usize>| t[books].contains(&1);
        let cups = |books: std::ops::Range<usize>| set.trophies.iter().filter(|t| first(t, books.clone())).count();
        let (have, need) = match self.feat {
            Feat::Cup(c) => (first(&set.trophies[c], 0..BOOKS) as usize, 1),
            Feat::Cups(n) => (cups(0..BOOKS), n),
            Feat::Fast(n) => ((0..CUPS.len()).filter(|c| [1, 2].iter().any(|k| set.trophies[*c][CLASS.len() * k - 1] == 1)).count(), n),
            Feat::Mirror(n) => (cups(CLASS.len()..BOOKS), n),
            Feat::Medals(n) => (trial.haul().0, n),
            Feat::Golds(n) => (trial.haul().1, n),
        };
        (have.min(need), need)
    }
}

impl Settings {
    /// The prize this choice is, if it has yet to be won.
    pub fn locked(&self, slot: usize, choice: u8) -> Option<&'static Prize> {
        PRIZES.iter().enumerate().find(|(i, p)| p.slot == slot && p.choice == choice && self.won & 1 << i == 0).map(|p| p.1)
    }
    /// The first part of a kart that has yet to be won.
    pub fn wants(&self, b: &Build) -> Option<&'static Prize> {
        (0..SLOTS.len()).find_map(|s| self.locked(s, b.0[s]))
    }
    /// A kart made of parts there are to use.
    pub fn random_build(&self, r: &mut Rng) -> Build {
        let mut b = Build::random(r);
        for s in 0..SLOTS.len() {
            while self.locked(s, b.0[s]).is_some() {
                b.0[s] = r.index(SLOTS[s].1 as usize) as u8;
            }
        }
        b
    }
    /// Swap parts that have yet to be won for the ones each racer came with.
    pub fn tidy(&mut self) {
        for r in 0..CAST {
            for s in 0..SLOTS.len() {
                if self.locked(s, self.builds[r].0[s]).is_some() {
                    self.builds[r].0[s] = RACERS[r].build.0[s];
                }
            }
        }
    }
    /// As saved: by slot and choice, which never change their places.
    pub fn won_text(&self) -> String {
        let v: Vec<_> = PRIZES.iter().enumerate().filter(|(i, _)| self.won & 1 << i != 0).map(|(_, p)| format!("{}.{}", p.slot, p.choice)).collect();
        v.join(",")
    }
    pub fn read_won(&mut self, v: &str) {
        for w in v.split(',') {
            if let Some(i) = PRIZES.iter().position(|p| w.trim() == format!("{}.{}", p.slot, p.choice)) {
                self.won |= 1 << i;
            }
        }
    }
}

/// Prizes just won that the player has not been shown.
#[derive(Resource, Default)]
pub struct Fresh(pub Vec<&'static Prize>);

/// Hand over whatever has been won since the last look.
pub fn award(mut set: ResMut<Settings>, trial: Res<Trial>, mut fresh: ResMut<Fresh>) {
    let old = set.won;
    for (i, p) in PRIZES.iter().enumerate() {
        let (have, need) = p.progress(&set, &trial);
        if old & 1 << i == 0 && have >= need {
            set.won |= 1 << i;
            fresh.0.push(p);
        }
    }
    if set.won != old {
        set.save();
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn every_prize_is_real_and_can_be_won() {
        let mut seen = std::collections::HashSet::new();
        for p in &PRIZES {
            assert!(p.choice < SLOTS[p.slot].1 && seen.insert((p.slot, p.choice)), "{}", p.name());
            assert!(RACERS.iter().all(|r| r.build.0[p.slot] != p.choice), "{} comes with a kart", p.name());
        }
        // Prizes sit together at the end of each list
        for s in 0..SLOTS.len() {
            let n = PRIZES.iter().filter(|p| p.slot == s).count() as u8;
            assert!((0..n).all(|k| seen.contains(&(s, SLOTS[s].1 - 1 - k))));
        }
        let (mut set, trial) = (Settings::default(), Trial::default());
        assert!(PRIZES.iter().all(|p| p.progress(&set, &trial).0 == 0));
        let has = |set: &Settings, f: Feat| PRIZES.iter().filter(|p| p.feat == f).all(|p| p.progress(set, &trial) == (p.progress(set, &trial).1, p.progress(set, &trial).1));
        set.trophies[2][0] = 1;
        assert!(has(&set, Feat::Cup(2)) && !has(&set, Feat::Fast(1)) && !has(&set, Feat::Mirror(1)));
        // Second place wins nothing
        set.trophies[3][7] = 2;
        assert!(!has(&set, Feat::Cup(3)));
        set.trophies[3][7] = 1;
        assert!(has(&set, Feat::Cup(3)) && has(&set, Feat::Fast(1)) && has(&set, Feat::Mirror(1)) && !has(&set, Feat::Cups(8)));
        set.trophies.iter_mut().for_each(|t| t[1] = 1);
        assert!(has(&set, Feat::Cups(8)) && !has(&set, Feat::Mirror(8)));
    }

    #[test]
    fn locked_parts_stay_out_of_karts_until_won() {
        let (mut set, mut r) = (Settings::default(), Rng::new(8));
        for _ in 0..500 {
            let b = set.random_build(&mut r);
            assert!(set.wants(&b).is_none());
        }
        let swan = PRIZES.iter().position(|p| p.slot == BODY && p.choice == 17).unwrap();
        set.builds[3].0[BODY] = 17;
        assert_eq!(set.wants(&set.builds[3]).unwrap().name(), "Swan body");
        set.tidy();
        assert_eq!(set.builds[3], RACERS[3].build);
        set.won = 1 << swan;
        set.builds[3].0[BODY] = 17;
        set.tidy();
        assert_eq!(set.builds[3].0[BODY], 17);
        let text = set.won_text();
        let mut back = Settings::default();
        back.read_won(&text);
        back.read_won("9.99,nonsense,");
        assert_eq!((text.as_str(), back.won), ("0.17", set.won));
        assert!((0..500).any(|_| set.random_build(&mut r).0[BODY] == 17));
    }

    #[test]
    fn prizes_are_handed_over_once() {
        let mut app = App::new();
        app.insert_resource(Settings { won: 0, unsaved: true, ..default() }).init_resource::<Trial>().init_resource::<Fresh>().add_systems(Update, award);
        app.update();
        assert!(app.world().resource::<Fresh>().0.is_empty());
        app.world_mut().resource_mut::<Settings>().trophies[0][0] = 1;
        app.update();
        app.update();
        assert_eq!(app.world().resource::<Fresh>().0.iter().map(|p| p.name()).collect::<Vec<_>>(), ["Disco Ball antenna topper"]);
    }
}
