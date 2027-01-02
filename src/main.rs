use serde_json::{json, Value};
use std::{
    env, fs,
    hash::{BuildHasher, RandomState},
    io::{Read, Write},
    path::PathBuf,
    process::Command,
    time::{Duration, Instant},
};
use tiny_http::{Header, Method, Response, Server};
type R<T> = Result<T, String>;
type Frame = [u8; 65];
fn frame(bytes: &[u8]) -> Frame {
    let mut f = [0; 65];
    f[1..=bytes.len()].copy_from_slice(bytes);
    f
}
fn param(id: u8, v: f32) -> Frame {
    let mut f = frame(&[90, 18, 7, 1, 150, id]);
    f[7..11].copy_from_slice(&v.to_le_bytes());
    f
}
fn flag(v: &Value) -> R<bool> {
    v.as_bool().ok_or("Schalter ungültig".into())
}
fn level(v: &Value, min: f64, max: f64) -> R<f32> {
    v.as_f64()
        .filter(|x| (min..=max).contains(x))
        .map(|x| x as f32)
        .ok_or("Wert außerhalb des Bereichs".into())
}
fn reports(s: &Value) -> R<Vec<Frame>> {
    let scout = match s["mode"].as_str() {
        Some("direct") => return Ok(vec![frame(&[90, 57, 3, 0, 5, 1])]),
        Some("scout") => true,
        Some("normal") => false,
        _ => return Err("Modus ungültig".into()),
    };
    let mut v = vec![frame(&[90, 38, 5, 7, 2, 0, scout as u8, 0])];
    if scout {
        return Ok(v);
    }
    for (i, id) in [0, 7, 24, 4, 2].into_iter().enumerate() {
        let on = flag(&s["enabled"][i])?;
        let value = level(&s["amount"][i], 0., 100.)? / 100.;
        if on {
            v.push(param(id + 1, value));
            if id == 4 {
                v.push(param(6, 0.))
            }
        }
        v.push(param(id, on as u8 as f32));
    }
    let eq = flag(&s["eq"])?;
    if eq {
        v.push(param(10, 0.));
        for i in 0..10 {
            v.push(param(11 + i, level(&s["bands"][i as usize], -12., 12.)?))
        }
    }
    v.push(param(9, eq as u8 as f32));
    Ok(v)
}
fn device() -> R<fs::File> {
    let mut nodes = Vec::new();
    if let Ok(dir) = fs::read_dir("/sys/class/hidraw") {
        for entry in dir.flatten() {
            let Ok(hid) = entry.path().join("device").canonicalize() else {
                continue;
            };
            let Some(iface) = hid.parent() else { continue };
            let Some(usb) = iface.parent() else { continue };
            let val = |p: PathBuf| {
                fs::read_to_string(p)
                    .unwrap_or_default()
                    .trim()
                    .to_ascii_lowercase()
            };
            if val(iface.join("bInterfaceNumber")) == "04"
                && val(usb.join("idVendor")) == "041e"
                && val(usb.join("idProduct")) == "329b"
            {
                nodes.push(PathBuf::from("/dev").join(entry.file_name()));
            }
        }
    }
    if nodes.len() != 1 {
        return Err(if nodes.is_empty() {
            "G8 nicht gefunden"
        } else {
            "Mehrere G8 angeschlossen"
        }
        .into());
    }
    let mut opts = fs::OpenOptions::new();
    opts.read(true).write(true);
    #[cfg(target_os = "linux")]
    {
        use std::os::unix::fs::OpenOptionsExt;
        opts.custom_flags(0x800);
    }
    opts.open(&nodes[0]).map_err(|_| "Kein HID-Zugriff".into())
}
fn exchange(dev: &mut fs::File, f: &Frame) -> R<[u8; 64]> {
    if dev.write(f).ok() != Some(65) {
        return Err("USB-Schreibfehler".into());
    }
    let start = Instant::now();
    while start.elapsed() < Duration::from_millis(650) {
        let mut a = [0; 64];
        match dev.read(&mut a) {
            Ok(n) if n >= 5 && a[0] == 90 => {
                if a[1] == (f[2] | 128) {
                    return Err("G8 lehnt Befehl ab".into());
                }
                if f[2] == 57 && f[4] == 1 && a[1] == 57 && a[3] == 1 {
                    return Ok(a);
                }
                if a[1] == 2 && a[3] == f[2] {
                    return if a[4] == 0 {
                        Ok(a)
                    } else {
                        Err("USB-Befehl abgelehnt".into())
                    };
                }
            }
            Err(e) if e.kind() != std::io::ErrorKind::WouldBlock => {
                return Err("USB getrennt".into())
            }
            _ => std::thread::sleep(Duration::from_millis(4)),
        }
    }
    Err("Keine Bestätigung der G8".into())
}
fn apply(s: &Value) -> R<Value> {
    let frames = reports(s)?;
    let mut dev = device()?;
    let direct = exchange(&mut dev, &frame(&[90, 57, 5, 1, 32, 0, 0, 0]))?[4] & 32 != 0;
    if direct && s["mode"] == "direct" {
        return Ok(json!(true));
    }
    if direct {
        exchange(&mut dev, &frame(&[90, 57, 3, 0, 5, 0]))?;
        drop(dev);
        std::thread::sleep(Duration::from_millis(1400));
        let mut retries = 0;
        dev = loop {
            if let Ok(mut d) = device() {
                if let Ok(reply) = exchange(&mut d, &frame(&[90, 57, 5, 1, 32, 0, 0, 0])) {
                    if reply[4] & 32 == 0 {
                        break d;
                    }
                }
            }
            retries += 1;
            if retries >= 16 {
                return Err("G8 verbindet sich neu. Erneut anwenden.".into());
            }
            std::thread::sleep(Duration::from_millis(250))
        };
    }
    for f in frames {
        exchange(&mut dev, &f)?;
    }
    Ok(json!(true))
}
fn pactl(args: &[&str]) -> R<Vec<u8>> {
    let out = Command::new("pactl")
        .env("LC_ALL", "C")
        .args(args)
        .output()
        .map_err(|_| "pactl fehlt")?;
    if !out.status.success() {
        return Err("Audioausgabe nicht verfügbar".into());
    }
    Ok(out.stdout)
}
fn target(v: &Value) -> R<&Value> {
    let mut sinks = v
        .as_array()
        .ok_or("Keine Audioausgabe")?
        .iter()
        .filter(|s| {
            let p = &s["properties"];
            let id = |k: &str| {
                p[k].as_str()
                    .unwrap_or("")
                    .trim_start_matches("0x")
                    .to_lowercase()
            };
            let alsa = ["alsa.card", "api.alsa.card"].iter().any(|k| {
                let Some(card) = p[*k]
                    .as_str()
                    .and_then(|v| v.parse::<u32>().ok())
                    .or_else(|| p[*k].as_u64().and_then(|v| v.try_into().ok()))
                else {
                    return false;
                };
                fs::read_to_string(format!("/proc/asound/card{card}/usbid"))
                    .is_ok_and(|usb| usb.trim().eq_ignore_ascii_case("041e:329b"))
            });
            (alsa || (id("device.vendor.id") == "041e" && id("device.product.id") == "329b"))
                && s["name"]
                    .as_str()
                    .is_some_and(|x| x.starts_with("alsa_output."))
        });
    let s = sinks.next().ok_or("Keine G8-Ausgabe")?;
    if sinks.next().is_some() {
        return Err("Mehrere G8-Ausgänge".into());
    }
    Ok(s)
}
fn audio(change: Option<&Value>) -> R<Value> {
    let list: Value = serde_json::from_slice(&pactl(&["-f", "json", "list", "sinks"])?)
        .map_err(|_| "pactl-Format")?;
    let s = target(&list)?;
    let name = s["name"].as_str().ok_or("Ausgang fehlt")?;
    if let Some(c) = change {
        if let Some(m) = c["mute"].as_bool() {
            pactl(&["set-sink-mute", name, if m { "1" } else { "0" }])?;
        } else {
            let v = level(&c["volume"], 0., 100.)?;
            pactl(&["set-sink-volume", name, &format!("{v:.0}%")])?;
        }
        return Ok(json!(true));
    }
    let raw = s["volume"]
        .as_object()
        .and_then(|v| {
            v.values()
                .filter_map(|x| x["value"].as_f64())
                .reduce(f64::max)
        })
        .ok_or("Pegel fehlt")?;
    Ok(
        json!({"volume":(raw*100./65536.).round().min(100.),"mute":s["mute"],"format":s["sample_specification"]}),
    )
}
fn config() -> R<PathBuf> {
    let d = env::var_os("XDG_CONFIG_HOME")
        .filter(|s| !s.is_empty())
        .map(PathBuf::from)
        .or_else(|| env::var_os("HOME").map(|x| PathBuf::from(x).join(".config")))
        .ok_or("Kein Konfigurationspfad")?;
    Ok(d.join("g8-companion").join("state.json"))
}
fn api(path: &str, v: Value) -> R<Value> {
    match path {
        "/status" => {
            let err = device().err();
            Ok(json!({"error":err,"audio":if err.is_none(){audio(None).ok()}else{None}}))
        }
        "/diagnostics" => {
            Ok(json!({"version": env!("CARGO_PKG_VERSION"), "audio": audio(None).ok()}))
        }
        "/apply" => apply(&v),
        "/volume" => audio(Some(&v)),
        "/load" => Ok(config()
            .ok()
            .and_then(|p| fs::read(p).ok())
            .and_then(|data| serde_json::from_slice(&data).ok())
            .unwrap_or(Value::Null)),
        "/save" => {
            let p = config()?;
            let tmp = p.with_extension(format!("{}.tmp", std::process::id()));
            let save = || -> std::io::Result<()> {
                fs::create_dir_all(p.parent().unwrap())?;
                fs::write(&tmp, v.to_string())?;
                fs::rename(tmp, p)
            };
            save().map_err(|_| "Profil konnte nicht gespeichert werden")?;
            Ok(json!(true))
        }
        _ => Err("Ungültige Anfrage".into()),
    }
}
fn main() {
    let server = Server::http("127.0.0.1:0").expect("Lokaler Start fehlgeschlagen");
    let host = server.server_addr().to_string();
    let origin = format!("http://{host}");
    let key = format!(
        "{:016x}{:016x}",
        RandomState::new().hash_one(1),
        RandomState::new().hash_one(2)
    );
    let url = format!("{origin}/#{key}");
    println!("G8 Companion  {url}");
    let mut last = Instant::now();
    while last.elapsed() < Duration::from_secs(180) {
        let Ok(Some(mut req)) = server.recv_timeout(Duration::from_secs(5)) else {
            continue;
        };
        let header = |k: &str| {
            req.headers()
                .iter()
                .find(|h| h.field.as_str().as_str().eq_ignore_ascii_case(k))
                .map(|h| h.value.as_str())
                .unwrap_or("")
        };
        let allowed = header("Host") == host
            && req.method() == &Method::Post
            && header("Origin") == origin
            && header("X-G8-Key") == key;
        let (code, mime, data) = if !allowed {
            (403, "text/plain", "G8 Companion".to_string())
        } else {
            last = Instant::now();
            let mut b = Vec::new();
            let _ = req.as_reader().take(32769).read_to_end(&mut b);
            let result = serde_json::from_slice(&b)
                .map_err(|_| "JSON ungültig".to_string())
                .and_then(|v| api(req.url(), v));
            (
                200,
                "application/json",
                match result {
                    Ok(data) => json!({"data":data}),
                    Err(e) => json!({"failure":e}),
                }
                .to_string(),
            )
        };
        let mut response = Response::from_string(data).with_status_code(code);
        for (k,v) in [("Content-Type",format!("{mime}; charset=utf-8")),("Cache-Control","no-store".into()),("Content-Security-Policy","default-src 'none'; script-src 'unsafe-inline'; style-src 'unsafe-inline'; connect-src 'self'; frame-ancestors 'none'; base-uri 'none'".into())]{response.add_header(Header::from_bytes(k,v).unwrap())}
        let _ = req.respond(response);
    }
}
#[cfg(test)]
mod tests {
    use super::*;
    fn sound() -> Value {
        json!({"mode":"normal","enabled":[false,true,false,false,false],"amount":[12,50,50,0,0],"eq":false,"bands":[0,0,0,0,0,0,0,0,0,0]})
    }
    #[test]
    fn onboard() {
        let v = reports(&sound()).unwrap();
        assert!(v.contains(&frame(&[90, 18, 7, 1, 150, 8, 0, 0, 0, 63])));
        assert!(v.contains(&param(7, 1.)));
        assert_eq!(v.last(), Some(&param(9, 0.)));
        assert!(v.iter().all(|f| f[5] != 149))
    }
    #[test]
    fn invalid() {
        let mut s = sound();
        s["amount"][1] = json!(101);
        assert!(reports(&s).is_err());
        assert!(reports(&Value::Null).is_err())
    }
    #[test]
    fn eq() {
        let mut s = sound();
        s["eq"] = json!(true);
        s["bands"][9] = json!(-4);
        assert!(reports(&s).unwrap().contains(&param(20, -4.)))
    }
    #[test]
    fn special() {
        assert_eq!(
            reports(&json!({"mode":"direct"})).unwrap()[0][..7],
            [0, 90, 57, 3, 0, 5, 1]
        );
        assert_eq!(
            reports(&json!({"mode":"scout"})).unwrap()[0][..9],
            [0, 90, 38, 5, 7, 2, 0, 1, 0]
        )
    }
    #[test]
    fn outputs() {
        let s = json!({"name":"alsa_output.usb","properties":{"device.vendor.id":"041e","device.product.id":"329b"}});
        assert!(target(&json!([s])).is_ok());
        assert!(target(&json!([s, s])).is_err());
        assert!(target(&json!([{"name":"alsa_input.test"}])).is_err())
    }
}
