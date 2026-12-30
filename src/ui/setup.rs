//! One independent kart editor per joined player. The panels use the same
//! viewport boundaries as their 3D cameras, even on a shared keyboard.
use super::*;
use crate::visual::KartArt;

impl MenuSel {
    pub fn configuring(&self) -> bool {
        self.page == Page::Setup
    }

    pub fn shows(&self, player: usize, slot: usize) -> bool {
        match self.page {
            Page::Garage => self.row == slot,
            Page::Setup => self.parts[player] == slot,
            _ => false,
        }
    }

    pub(super) fn configure(&mut self, set: &mut Settings, ctl: &Controls, race: &mut Race, sfx: &mut SfxQueue) -> Option<Page> {
        for p in 0..set.humans {
            let input = ctl.each[p];
            let r = set.racers[p];
            if input.back {
                if !self.ready[p] {
                    (0..set.humans).for_each(|p| self.settle(set, p));
                    return Some(Page::Racer);
                }
                self.ready[p] = false;
                sfx.play(Sfx::Move, 0.5);
            } else if self.ready[p] {
                continue;
            } else if input.ok && set.wants(&set.builds[r]).is_some() {
                sfx.play(Sfx::Clink, 0.7);
                continue;
            } else if input.ok {
                self.ready[p] = true;
                sfx.play(Sfx::Ready, 0.65);
            } else if input.alt {
                set.builds[r] = set.random_build(&mut race.rng);
                sfx.play(Sfx::Pickup, 0.6);
            } else if input.alt2 {
                set.builds[r] = RACERS[r].build;
                sfx.play(Sfx::Shoot, 0.4);
            } else if input.menu.y != 0 {
                self.settle(set, p);
                self.parts[p] = (self.parts[p] as i32 + input.menu.y).rem_euclid(SLOTS.len() as i32) as usize;
                sfx.play(Sfx::Move, 0.55);
            } else if input.menu.x != 0 {
                self.swap(set, p, self.parts[p], input.menu.x);
                sfx.play(Sfx::Tier, 0.35);
            } else {
                continue;
            }
            self.built = None;
        }
        self.ready[..set.humans].iter().all(|v| *v).then_some(if self.battle { Page::Arena } else if self.grand_prix { Page::Cup } else { Page::Track })
    }
}

pub(super) fn show(root: &mut ChildSpawnerCommands, art: &UiArt, sel: &MenuSel, set: &Settings, dev: &Device, karts: &KartArt, trial: &Trial) {
    let n = set.humans;
    for i in 0..n {
        let [x, y, w, h] = region(i, n, true);
        let panel = Node {
            left: percent(x * 100.), top: percent(y * 100.), width: percent(w * 100.), height: percent(h * 100.),
            overflow: Overflow::clip(), border: UiRect::all(px(if n > 1 { 2 } else { 0 })), ..abs()
        };
        let r = set.racers[i];
        let b = set.build(i);
        let part = sel.parts[i];
        let ready = sel.ready[i];
        let accent = rgb(PLAYER[i]);
        let compact = n > 1;
        let narrow = n > 2;
        let left = if narrow { 14. } else { 40. };
        let width = if narrow { 268. } else { 432. };
        let height = if compact { 34. } else { 43. };
        let count = if compact { 5 } else { SLOTS.len() };
        let start = part.saturating_sub(count / 2).min(SLOTS.len() - count);
        root.spawn((panel, BorderColor::all(if ready { accent } else { INK }))).with_children(|p| {
            wash(p, width + left + if narrow { 105. } else { 224. });
            let col = Node {
                left: px(left), top: px(if compact { 10. } else { 23. }), width: px(width),
                flex_direction: FlexDirection::Column, row_gap: px(if compact { 3. } else { 5. }), ..abs()
            };
            p.spawn(col).with_children(|p| {
                let size = if compact { 44. } else { 68. };
                p.spawn(Node { align_items: AlignItems::Center, column_gap: px(10), margin: UiRect::bottom(px(5)), ..default() }).with_children(|p| {
                    p.spawn((ImageNode::new(art.faces[r].clone()), Node { width: px(size), height: px(size), ..default() }));
                    let name = format!("P{}   {}", i + 1, RACERS[r].name);
                    p.spawn(Node { flex_direction: FlexDirection::Column, ..default() }).with_children(|p| {
                        p.spawn(text(&art.display, name, if compact { 25. } else { 38. }, accent));
                        let label = if ready { "READY".to_owned() } else { format!("KART SETUP    {:02} / {}", part + 1, SLOTS.len()) };
                        p.spawn(txt(art, label, if compact { 15. } else { 19. }, Color::WHITE));
                    });
                });
                for (j, (name, _)) in SLOTS.iter().enumerate().skip(start).take(count) {
                    let selected = j == part && !ready;
                    let line = Node {
                        height: px(height), padding: UiRect::horizontal(px(if narrow { 9. } else { 14. })),
                        border_radius: BorderRadius::all(px(9)), align_items: AlignItems::Center,
                        column_gap: px(6), ..default()
                    };
                    p.spawn((line, BackgroundColor(if selected { accent } else { PANEL }))).with_children(|p| {
                        let ink = |c| if selected { INK } else { c };
                        p.spawn((txt(art, *name, if narrow { 16. } else { 20. }, ink(SOFT)), Node { flex_grow: 1., ..default() }));
                        if let Some(c) = b.colour(j) {
                            p.spawn((Node { width: px(16), height: px(16), border_radius: BorderRadius::MAX, border: UiRect::all(px(1)), ..default() },
                                BackgroundColor(rgb(c)), BorderColor::all(Color::WHITE)));
                        }
                        let value = b.describe(j).0;
                        let shut = set.locked(j, b.0[j]).is_some();
                        let value = if selected { format!("< {value} >") } else { value };
                        p.spawn(txt(art, value, if narrow { 18. } else { 23. }, if shut { Color::srgb(0.32, 0.33, 0.4) } else { ink(Color::WHITE) }));
                    });
                }
                if compact {
                    p.spawn(Node { margin: UiRect::top(px(3)), column_gap: px(8), ..default() }).with_children(|p| {
                        let levels = bars(&stats(r, &b));
                        for (j, name) in ["SPD", "ACC", "HDL", "WGT", "DIRT"].iter().enumerate() {
                            p.spawn(Node { flex_direction: FlexDirection::Column, width: px((width - 32.) / 5.), ..default() }).with_children(|p| {
                                p.spawn(txt(art, *name, 14., SOFT));
                                p.spawn((Node { height: px(7), ..default() }, BackgroundColor(INK))).with_child((
                                    Node { width: percent(levels[j] * 100.), height: percent(100), ..default() }, BackgroundColor(accent)
                                ));
                            });
                        }
                    });
                }
                if let Some(prize) = set.locked(part, b.0[part]) {
                    let (have, need) = prize.progress(set, trial);
                    let size = if compact { 18. } else { 24. };
                    p.spawn(Node { margin: UiRect::top(px(8)), column_gap: px(10), align_items: AlignItems::Center, ..default() }).with_children(|p| {
                        padlock(p, size * 1.2, HOT);
                        p.spawn((txt(art, prize.how(), size, Color::WHITE), Node { flex_grow: 1., ..default() }));
                        if need > 1 {
                            p.spawn(txt(art, format!("{have}/{need}"), size, SOFT));
                        }
                    });
                } else if part == TIRES {
                    p.spawn((ImageNode::new(karts.tread(b)), Node { width: px(width), height: px(if compact { 28. } else { 54. }),
                        margin: UiRect::top(px(6)), border_radius: BorderRadius::all(px(7)), ..default() }));
                } else if !compact || !narrow {
                    p.spawn((txt(art, b.describe(part).1, if compact { 18. } else { 22. }, Color::WHITE),
                        Node { margin: UiRect::top(px(6)), ..default() }));
                }
            });
            if !compact {
                stat_panel(p, art);
            }
            if ready {
                p.spawn((Node { right: px(20), top: px(14), padding: UiRect::axes(px(16), px(5)), border_radius: BorderRadius::MAX, ..abs() },
                    BackgroundColor(accent))).with_child(text(&art.display, "READY", 25., INK));
            }
            let footer = Node { bottom: px(0), width: percent(100), height: px(if compact { 48. } else { 61. }),
                align_items: AlignItems::Center, justify_content: JustifyContent::Center, ..abs() };
            p.spawn((footer, BackgroundColor(PANEL))).with_children(|p| {
                let keyboard = match dev.seats.get(i) {
                    Some(Source::KeysLeft) if compact => Some(("WASD", "SPACE", "X", "F", "R")),
                    Some(Source::KeysRight) if compact => Some(("Arrows", "Enter", "Backspace", "/", ".")),
                    _ => None,
                };
                if let Some((nav, ok, back, random, reset)) = keyboard {
                    let tip = if ready { format!("{back}  Edit kart") } else {
                        format!("{nav}  Change     {random}  Random     {reset}  Reset     {ok}  Ready     {back}  Back")
                    };
                    p.spawn(txt(art, tip, if narrow { 17. } else { 20. }, Color::WHITE));
                } else {
                    let mut keys = vec![(Btn::Nav, "Change"), (Btn::Alt, "Random"), (Btn::Alt2, "Reset"), (Btn::Turn, "Turn"),
                        (Btn::Ok, "Ready"), (Btn::Back, "Back")];
                    if ready {
                        keys = vec![(Btn::Back, "Edit kart")];
                    }
                    let mut hints = p.spawn((Hints(keys, if narrow { 16. } else { 20. }), Node { column_gap: px(if narrow { 12. } else { 26. }), ..default() }));
                    if compact && matches!(dev.seats.get(i), Some(Source::Pad(_))) && set.labels == 0 { hints.insert(PadHints); }
                }
            });
        });
    }
    if n == 3 {
        root.spawn((Node { left: percent(50), top: percent(50), width: percent(50), height: percent(50), flex_direction: FlexDirection::Column,
            justify_content: JustifyContent::Center, align_items: AlignItems::Center, row_gap: px(14), ..abs() }, BackgroundColor(INK))).with_children(|p| {
            p.spawn(txt(art, "KART SETUP", 40., HOT));
            p.spawn(txt(art, "Up and down to pick a part", 23., Color::WHITE));
            p.spawn(txt(art, "Left and right to swap it", 23., Color::WHITE));
            p.spawn(txt(art, "Highlight tires to see your hover lights", 21., SOFT));
        });
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn editors_lock_independently_and_all_must_confirm() {
        for n in 1..=MAX_PLAYERS {
            let mut sel = MenuSel { page: Page::Setup, grand_prix: n % 2 == 0, ..default() };
            let mut set = Settings { humans: n, racers: [0, 1, 2, 3], ..default() };
            let old = set.builds;
            let mut race = Race::default();
            let mut sfx = SfxQueue::default();
            let mut act = |p, m| {
                let mut input = Controls::default();
                input.each[p] = m;
                sel.configure(&mut set, &input, &mut race, &mut sfx)
            };
            for p in 0..n {
                for _ in 0..p {
                    act(p, Menu { menu: IVec2::Y, ..default() });
                }
                act(p, Menu { menu: IVec2::X, ..default() });
                let next = act(p, Menu { ok: true, ..default() });
                if p + 1 < n {
                    assert_eq!(next, None);
                    act(p, Menu { alt2: true, ..default() });
                    act(p, Menu { back: true, ..default() });
                    assert_eq!(act(p, Menu { ok: true, ..default() }), None);
                } else {
                    assert_eq!(next, Some(if n % 2 == 0 { Page::Cup } else { Page::Track }));
                }
            }
            for (p, mut build) in old.into_iter().enumerate() {
                if p < n { build.cycle(p, 1); }
                assert_eq!(set.builds[p], build);
            }
        }
    }

    #[test]
    fn a_part_yet_to_be_won_can_be_seen_but_not_raced() {
        let mut sel = MenuSel { page: Page::Setup, ..default() };
        let mut set = Settings { humans: 1, ..default() };
        let mine = set.builds[0];
        let (mut race, mut sfx) = (Race::default(), SfxQueue::default());
        let mut act = |sel: &mut MenuSel, set: &mut Settings, m| {
            let mut input = Controls::default();
            input.each[0] = m;
            sel.configure(set, &input, &mut race, &mut sfx)
        };
        let left = || Menu { menu: IVec2::NEG_X, ..default() };
        // Back past the first body is the last one, which is a prize
        act(&mut sel, &mut set, left());
        act(&mut sel, &mut set, left());
        assert_eq!(set.builds[0].0[BODY] as usize, BODIES.len() - 2);
        assert_eq!(act(&mut sel, &mut set, Menu { ok: true, ..default() }), None);
        assert!(!sel.ready[0]);
        act(&mut sel, &mut set, Menu { menu: IVec2::Y, ..default() });
        assert_eq!(set.builds[0], mine);
        // Leaving puts it back too
        act(&mut sel, &mut set, Menu { menu: IVec2::NEG_Y, ..default() });
        act(&mut sel, &mut set, left());
        assert_eq!(act(&mut sel, &mut set, Menu { back: true, ..default() }), Some(Page::Racer));
        assert_eq!(set.builds[0], mine);
        // Once won, it stays
        set.won = u32::MAX;
        act(&mut sel, &mut set, left());
        assert_eq!(act(&mut sel, &mut set, Menu { ok: true, ..default() }), Some(Page::Track));
        assert_eq!(set.builds[0].0[BODY] as usize, BODIES.len() - 1);
    }
}
