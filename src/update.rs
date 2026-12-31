//! Keeps the AppImage up to date with the releases on GitHub.
//!
//! A new version is fetched beside the running one, checked, then moved over it. The running game keeps the old file
//! open, so nothing changes until the next start. Other builds never look.
use crate::race::Settings;
use bevy::prelude::*;
use sha2::{Digest, Sha256};
use std::{
    ffi::OsString,
    fs::{File, OpenOptions},
    io::{ErrorKind, Read, Write},
    os::unix::{fs::PermissionsExt, process::CommandExt},
    path::{Path, PathBuf},
    sync::{Arc, Mutex, atomic::{AtomicBool, Ordering::Relaxed}},
    time::Duration,
};

pub const VERSION: &str = env!("CARGO_PKG_VERSION");
/// Set ULTRA_KART_FEED while building to try updates out against a server of your own.
const FEED: &str = match option_env!("ULTRA_KART_FEED") {
    Some(f) => f,
    None => "https://api.github.com/repos/cosmicstasia/ultra-kart/releases?per_page=20",
};
/// The same in every release, so shortcuts to the game stay good.
const ASSET: &str = "Ultra-Kart-x86_64.AppImage";
/// Seconds until the next look: after a good one, and after one that failed.
const AGAIN: [f32; 2] = [6. * 3600., 300.];

#[derive(Clone, PartialEq, Debug, Default)]
pub enum State {
    #[default]
    Idle,
    /// A version on its way, and how much of it is here, in percent.
    Getting(String, u8),
    /// In place, and used from the next start.
    Ready(String),
    /// Out, but the game is in a folder that it may not change.
    Stuck(String),
}

#[derive(Default)]
struct Shared {
    state: Mutex<State>,
    on: AtomicBool,
    busy: AtomicBool,
    failed: AtomicBool,
    restart: AtomicBool,
}
#[derive(Resource, Clone, Default)]
pub struct Updates {
    /// The AppImage this runs from, if it does.
    app: Option<PathBuf>,
    feed: String,
    shared: Arc<Shared>,
}
impl Updates {
    pub fn new() -> Self {
        Self { app: home(), feed: FEED.into(), ..default() }
    }
    /// Pretend, for pictures of the menus.
    pub fn posed(state: State) -> Self {
        let u = Self { app: Some(default()), ..default() };
        u.shared.busy.store(true, Relaxed);
        u.say(state);
        u
    }
    /// Whether this copy of the game can update itself at all.
    pub fn able(&self) -> bool {
        self.app.is_some()
    }
    pub fn state(&self) -> State {
        self.shared.state.lock().unwrap().clone()
    }
    fn say(&self, s: State) {
        *self.shared.state.lock().unwrap() = s;
    }
    /// Start the new version once this one has closed.
    pub fn restart(&self) {
        self.shared.restart.store(true, Relaxed);
    }
    /// Become the new version, if that was asked for. Keeps the process, so Steam still sees the same game.
    pub fn finish(&self) {
        let Some(app) = self.app.as_ref().filter(|_| self.shared.restart.load(Relaxed)) else { return };
        let mut c = std::process::Command::new(app);
        c.args(std::env::args_os().skip(1));
        // These describe the old one
        for k in ["APPIMAGE", "APPDIR", "ARGV0", "OWD"] {
            c.env_remove(k);
        }
        error!("could not start {}: {}", app.display(), c.exec());
    }
}

/// The AppImage this program was started from. Programs started by some other AppImage have its variables too, so
/// look at where this one really is.
fn home() -> Option<PathBuf> {
    let (app, dir) = (std::env::var_os("APPIMAGE")?, std::env::var_os("APPDIR")?);
    inside(app, dir, &std::env::current_exe().ok()?)
}
fn inside(app: OsString, dir: OsString, exe: &Path) -> Option<PathBuf> {
    let dir = std::fs::canonicalize(dir).ok()?;
    let app = std::fs::canonicalize(app).ok()?;
    (exe.starts_with(dir) && app.is_file()).then_some(app)
}

/// Look for a new version now and then, on a thread of its own.
pub fn watch(u: Res<Updates>, set: Res<Settings>, time: Res<Time<Real>>, mut next: Local<f32>, mut looked: Local<bool>) {
    let Some(app) = &u.app else { return };
    let s = u.shared.clone();
    s.on.store(set.updates, Relaxed);
    if s.busy.load(Relaxed) {
        return;
    }
    let now = time.elapsed_secs();
    if std::mem::take(&mut *looked) {
        *next = now + AGAIN[s.failed.load(Relaxed) as usize];
    }
    if !set.updates {
        // Look straight away when switched back on
        *next = 0.;
        return;
    }
    if now < *next || matches!(u.state(), State::Ready(_)) {
        return;
    }
    // It may be over before the next frame
    *looked = true;
    s.busy.store(true, Relaxed);
    let (u, app) = (u.clone(), app.clone());
    let work = move || {
        let got = fetch(&u.feed, VERSION, &app, &u.shared.on, &|s| u.say(s));
        if let Err(e) = &got {
            warn!("could not update: {e}");
            u.say(State::Idle);
        }
        u.shared.failed.store(got.is_err(), Relaxed);
        u.shared.busy.store(false, Relaxed);
    };
    let made = std::thread::Builder::new().name("update".into()).spawn(work);
    if let Err(e) = made {
        warn!("could not look for updates: {e}");
        s.failed.store(true, Relaxed);
        s.busy.store(false, Relaxed);
    }
}

type Oops = Box<dyn std::error::Error>;

#[derive(Debug, PartialEq)]
struct Release {
    version: [u32; 3],
    url: String,
    size: u64,
    sha256: String,
}

fn number(v: &str) -> Option<[u32; 3]> {
    let n: Result<Vec<u32>, _> = v.strip_prefix('v').unwrap_or(v).split('.').map(str::parse).collect();
    n.ok()?.try_into().ok()
}
/// The newest release after `now` that has an AppImage. Everything before 1.0 is a pre-release, so those only count
/// until then.
fn newest(feed: &serde_json::Value, now: [u32; 3]) -> Option<Release> {
    let all = feed.as_array()?.iter().filter_map(|r| {
        if r["draft"].as_bool()? || (r["prerelease"].as_bool()? && now[0] > 0) {
            return None;
        }
        let a = r["assets"].as_array()?.iter().find(|a| a["name"] == ASSET)?;
        Some(Release {
            version: number(r["tag_name"].as_str()?)?,
            url: a["browser_download_url"].as_str()?.into(),
            size: a["size"].as_u64()?,
            sha256: a["digest"].as_str()?.strip_prefix("sha256:")?.to_lowercase(),
        })
    });
    all.filter(|r| r.version > now).max_by_key(|r| r.version)
}

/// Bring `app` up to date with `feed`. Stops early, keeping what it has, when `on` goes off.
fn fetch(feed: &str, now: &str, app: &Path, on: &AtomicBool, say: &dyn Fn(State)) -> Result<(), Oops> {
    let web: ureq::Agent = ureq::Agent::config_builder()
        .https_only(feed.starts_with("https:"))
        .user_agent(format!("ultra-kart/{now}"))
        .timeout_connect(Some(Duration::from_secs(20)))
        .timeout_recv_response(Some(Duration::from_secs(30)))
        // A download cut short carries on from there next time
        .timeout_recv_body(Some(Duration::from_secs(1800)))
        .build()
        .into();
    let list = web.get(feed).header("Accept", "application/vnd.github+json").call()?.body_mut().read_json()?;
    let name = app.file_name().ok_or("the game has no name")?.to_string_lossy();
    let (front, back) = (format!(".{name}."), ".part");
    let new = newest(&list, number(now).ok_or("odd version")?);
    let version = new.as_ref().map(|n| n.version.map(|v| v.to_string()).join("."));
    let part = app.with_file_name(format!("{front}{}{back}", version.as_deref().unwrap_or_default()));
    // Left from versions that have been passed over
    for f in std::fs::read_dir(app.parent().ok_or("the game has no folder")?)?.flatten() {
        let n = f.file_name();
        if n.to_string_lossy().strip_prefix(&front).and_then(|n| n.strip_suffix(back)).is_some_and(|v| number(v).is_some()) && f.path() != part {
            let _ = std::fs::remove_file(f.path());
        }
    }
    let (Some(new), Some(version)) = (new, version) else {
        say(State::Idle);
        return Ok(());
    };
    let mut file = match OpenOptions::new().read(true).append(true).create(true).open(&part) {
        Ok(f) => f,
        Err(e) if matches!(e.kind(), ErrorKind::PermissionDenied | ErrorKind::ReadOnlyFilesystem) => {
            say(State::Stuck(version));
            return Ok(());
        }
        Err(e) => return Err(e.into()),
    };
    if file.try_lock().is_err() {
        // Another copy of the game is on it
        return Ok(());
    }
    match download(&web, &new, &mut file, on, &|p| say(State::Getting(version.clone(), p))) {
        Ok(true) => {}
        Ok(false) => {
            say(State::Idle);
            return Ok(());
        }
        Err(e) => {
            // Of no use, or in the way
            let full = e.downcast_ref::<std::io::Error>().is_some_and(|e| e.kind() == ErrorKind::StorageFull);
            if full || e.is::<Spoiled>() {
                let _ = std::fs::remove_file(&part);
            }
            return Err(e);
        }
    }
    let mode = std::fs::metadata(app)?.permissions().mode();
    file.set_permissions(std::fs::Permissions::from_mode(mode | 0o100))?;
    file.sync_all()?;
    std::fs::rename(&part, app)?;
    info!("version {version} is ready");
    say(State::Ready(version));
    Ok(())
}

/// What arrived is not what was published.
#[derive(Debug)]
struct Spoiled;
impl std::fmt::Display for Spoiled {
    fn fmt(&self, f: &mut std::fmt::Formatter) -> std::fmt::Result {
        f.write_str("the download was damaged")
    }
}
impl std::error::Error for Spoiled {}

/// Fill `file` up to the whole release and check it. False if it was called off.
fn download(web: &ureq::Agent, new: &Release, file: &mut File, on: &AtomicBool, say: &dyn Fn(u8)) -> Result<bool, Oops> {
    let (mut sum, mut have, mut buf) = (Sha256::new(), 0, vec![0; 1 << 16]);
    let tell = |have: u64| say((have * 100 / new.size.max(1)).min(100) as u8);
    loop {
        match file.read(&mut buf)? {
            0 => break,
            n => {
                sum.update(&buf[..n]);
                have += n as u64;
            }
        }
    }
    tell(have);
    if have < new.size {
        let ask = web.get(&new.url);
        let got = if have > 0 { ask.header("Range", format!("bytes={have}-")) } else { ask }.call()?;
        if have > 0 && got.status() != 206 {
            // The server will only send all of it
            return Err(Spoiled.into());
        }
        let mut from = got.into_body().into_reader();
        while have <= new.size {
            if !on.load(Relaxed) {
                return Ok(false);
            }
            let n = from.read(&mut buf)?;
            if n == 0 {
                break;
            }
            file.write_all(&buf[..n])?;
            sum.update(&buf[..n]);
            have += n as u64;
            tell(have);
        }
        if have < new.size {
            return Err("the download was cut short".into());
        }
    }
    let sum: String = sum.finalize().iter().map(|b| format!("{b:02x}")).collect();
    if have != new.size || sum != new.sha256 { Err(Spoiled.into()) } else { Ok(true) }
}

#[cfg(test)]
mod tests {
    use super::*;
    use std::{io::{BufRead, BufReader}, net::TcpListener};

    fn feed(url: &str, size: usize, sum: &str) -> String {
        let r = |tag: &str, pre: bool, name: &str| serde_json::json!({
            "tag_name": tag, "draft": false, "prerelease": pre,
            "assets": [{ "name": name, "size": size, "digest": format!("sha256:{sum}"), "browser_download_url": url }],
        });
        serde_json::json!([r("v0.20.0", true, "other.tar.gz"), r("v0.9.0", true, ASSET), r("v0.13.0", true, ASSET), r("nightly", true, ASSET), r("v0.2.0", false, ASSET)]).to_string()
    }
    /// A small web server with one release on it. Its list is empty at `/none`. Hands back its address, and what it was asked for.
    fn serve(body: Vec<u8>, sum: Option<&str>) -> (String, Arc<Mutex<Vec<String>>>) {
        let l = TcpListener::bind("127.0.0.1:0").unwrap();
        let at = format!("http://{}", l.local_addr().unwrap());
        let real: String = Sha256::digest(&body).iter().map(|b| format!("{b:02x}")).collect();
        let list = feed(&format!("{at}/app"), body.len(), sum.unwrap_or(&real));
        let asked = Arc::new(Mutex::new(vec![]));
        let log = asked.clone();
        std::thread::spawn(move || {
            for s in l.incoming() {
                let mut s = s.unwrap();
                let head: Vec<String> = BufReader::new(&s).lines().map_while(|l| l.ok().filter(|l| !l.is_empty())).collect();
                let from = head.iter().find_map(|l| l.to_lowercase().strip_prefix("range: bytes=")?.strip_suffix('-')?.parse::<usize>().ok());
                let app = head[0].starts_with("GET /app");
                log.lock().unwrap().push(if app { format!("{from:?}") } else { "list".into() });
                let out = if app { &body[from.unwrap_or(0)..] } else if head[0].contains("/none") { b"[]" } else { list.as_bytes() };
                let code = if from.is_some() { "206 Partial Content" } else { "200 OK" };
                let _ = write!(s, "HTTP/1.1 {code}\r\nContent-Length: {}\r\nConnection: close\r\n\r\n", out.len());
                let _ = s.write_all(out);
            }
        });
        (at, asked)
    }
    struct Dir(PathBuf);
    impl Dir {
        fn new(name: &str) -> Self {
            let d = std::env::temp_dir().join(format!("ultra-kart-{name}-{}", std::process::id()));
            let _ = std::fs::remove_dir_all(&d);
            std::fs::create_dir_all(&d).unwrap();
            std::fs::write(d.join("My Kart.AppImage"), "old").unwrap();
            std::fs::set_permissions(d.join("My Kart.AppImage"), std::fs::Permissions::from_mode(0o750)).unwrap();
            Self(d)
        }
        fn app(&self) -> PathBuf {
            self.0.join("My Kart.AppImage")
        }
        fn files(&self) -> usize {
            std::fs::read_dir(&self.0).unwrap().count()
        }
    }
    impl Drop for Dir {
        fn drop(&mut self) {
            let _ = std::fs::set_permissions(&self.0, std::fs::Permissions::from_mode(0o755));
            let _ = std::fs::remove_dir_all(&self.0);
        }
    }
    fn run(at: &str, now: &str, d: &Dir, on: bool) -> (Result<(), String>, State) {
        let last = Mutex::new(State::Idle);
        let r = fetch(at, now, &d.app(), &AtomicBool::new(on), &|s| *last.lock().unwrap() = s);
        (r.map_err(|e| e.to_string()), last.into_inner().unwrap())
    }
    fn new_app() -> Vec<u8> {
        (0..300_000u32).map(|i| (i * 7 % 251) as u8).collect()
    }

    #[test]
    fn an_update_takes_the_place_of_the_game() {
        let d = Dir::new("swap");
        let (at, _) = serve(new_app(), None);
        std::fs::write(d.0.join(".My Kart.AppImage.0.12.5.part"), "passed over").unwrap();
        assert_eq!(run(&at, "0.12.0", &d, true), (Ok(()), State::Ready("0.13.0".into())));
        assert_eq!(std::fs::read(d.app()).unwrap(), new_app());
        assert_eq!(std::fs::metadata(d.app()).unwrap().permissions().mode() & 0o777, 0o750);
        assert_eq!(d.files(), 1);
        // And once it runs, there is nothing left to do
        assert_eq!(run(&at, "0.13.0", &d, true), (Ok(()), State::Idle));
    }
    #[test]
    fn a_download_carries_on_where_it_stopped() {
        let d = Dir::new("resume");
        let (at, asked) = serve(new_app(), None);
        std::fs::write(d.0.join(".My Kart.AppImage.0.13.0.part"), &new_app()[..100_000]).unwrap();
        assert_eq!(run(&at, "0.12.0", &d, true).1, State::Ready("0.13.0".into()));
        assert_eq!(std::fs::read(d.app()).unwrap(), new_app());
        assert_eq!(*asked.lock().unwrap(), ["list", "Some(100000)"]);
    }
    #[test]
    fn github_is_asked_once_in_a_while() {
        let d = Dir::new("calm");
        let l = serve(new_app(), None);
        let (at, asked) = (format!("{}/none", l.0), l.1);
        let mut app = App::new();
        app.insert_resource(Updates { app: Some(d.app()), feed: at, ..default() }).init_resource::<Time<Real>>().insert_resource(Settings { unsaved: true, ..default() }).add_systems(Update, watch);
        let mut run = |on: bool| {
            app.world_mut().resource_mut::<Settings>().updates = on;
            for _ in 0..60 {
                app.update();
                std::thread::sleep(Duration::from_millis(5));
            }
            asked.lock().unwrap().len()
        };
        assert_eq!(run(false), 0);
        assert_eq!(run(true), 1);
        assert_eq!(run(true), 1);
    }
    #[test]
    fn a_damaged_download_is_thrown_away() {
        let d = Dir::new("damaged");
        let (at, _) = serve(new_app(), Some(&"0".repeat(64)));
        assert!(run(&at, "0.12.0", &d, true).0.is_err());
        assert_eq!(std::fs::read(d.app()).unwrap(), b"old");
        assert_eq!(d.files(), 1);
    }
    #[test]
    fn updates_can_be_called_off_or_impossible() {
        let d = Dir::new("off");
        let (at, _) = serve(new_app(), None);
        assert_eq!(run(&at, "0.12.0", &d, false), (Ok(()), State::Idle));
        assert_eq!(std::fs::read(d.app()).unwrap(), b"old");
        for f in std::fs::read_dir(&d.0).unwrap().flatten().filter(|f| f.path() != d.app()) {
            std::fs::remove_file(f.path()).unwrap();
        }
        std::fs::set_permissions(&d.0, std::fs::Permissions::from_mode(0o555)).unwrap();
        // The administrator may write anywhere, and tests on GitHub run as one
        if File::create(d.0.join("probe")).is_err() {
            assert_eq!(run(&at, "0.12.0", &d, true), (Ok(()), State::Stuck("0.13.0".into())));
        }
        assert_eq!(std::fs::read(d.app()).unwrap(), b"old");
    }
    #[test]
    fn finished_versions_skip_unfinished_ones() {
        let list = serde_json::from_str(&feed("x", 1, "ab")).unwrap();
        assert_eq!(newest(&list, [0, 12, 0]).unwrap().version, [0, 13, 0]);
        assert_eq!(newest(&list, [0, 13, 0]), None);
        assert_eq!(newest(&list, [1, 0, 0]), None);
        let mut later: serde_json::Value = list;
        later[1]["tag_name"] = "v1.2.0".into();
        assert_eq!(newest(&later, [1, 0, 0]), None);
        later[1]["prerelease"] = false.into();
        assert_eq!(newest(&later, [1, 0, 0]).unwrap().version, [1, 2, 0]);
        assert!(number(VERSION).is_some());
    }
    #[test]
    fn only_the_game_itself_counts_as_its_appimage() {
        let d = Dir::new("inside");
        let mount = d.0.join("mount");
        std::fs::create_dir(&mount).unwrap();
        let ask = |exe: &Path| inside(d.app().into(), mount.clone().into(), exe);
        let real = std::fs::canonicalize(&mount).unwrap();
        assert_eq!(ask(&real.join("usr/bin/ultra-kart")), Some(std::fs::canonicalize(d.app()).unwrap()));
        assert_eq!(ask(Path::new("/usr/bin/ultra-kart")), None);
    }
}
