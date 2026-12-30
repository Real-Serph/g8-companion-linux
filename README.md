# G8 Companion App

Mit G8 Companion steuerest du deine Sound Blaster G8 unter Linux. Mein Ziel ist es, möglichst viele Funktionen der G8 auch unter Linux nutzbar zu machen. Bei der Entwicklung hat mich OpenAI Codex unterstützt.

<img width="1132" height="781" alt="grafik" src="https://github.com/user-attachments/assets/5ab1e829-a463-4e77-9a53-90aa48acae57" />

## Funktionen

- Mit der Acoustic Engine und dem Equalizer kannst du den Klang anpassen und deine Einstellungen als eigene Profile speichern.
- Direct Mode und Scout Mode lassen sich in der App einschalten. Wenn du den Direct Mode an der G8 wechselst, zeigt die App den Wechsel automatisch an.
- In den Einstellungen kannst du die Beleuchtung des Sound-Blaster-Logos ein- und ausschalten und die G8 nach einer Sicherheitsabfrage auf Werkseinstellungen zurücksetzen.

## Voraussetzungen

Native GTK-3-Oberfläche für die Sound Blaster G8 an USB-1 unter Linux. Getestet auf einem KDE-Wayland-System. Die Anwendung benötigt Python 3, PyGObject, GTK 3, Pycairo, librsvg, ALSA-Utils, PipeWire mit PulseAudio-Kompatibilität sowie pactl, parec und paplay.

## Bedienung

Klangänderungen werden automatisch übertragen. Der Ausgang lässt sich unter Übersicht auswählen. Vor dem Wechsel die Lautstärke prüfen. Der Werksreset löscht Geräteeinstellungen und unterbricht die USB-Verbindung. Für ein Profil unter Profile auf „Neues Profil“ klicken. Die eigenen Karten bieten über ⋯ weitere Aktionen. Die Audioformate hängen vom USB-Modus ab.

## Für Entwickler – lokal bauen

Mit Rust und Cargo im Projektordner ausführen:

```sh
cargo test --locked
cargo build --release --locked
cp target/release/g8-companion backend
./AppRun
```

Der Rust-Prozess stellt eine lokale Schnittstelle für die GTK-App bereit. Das Programm benötigt Schreibzugriff auf die HID-Schnittstelle der G8. Die beiliegende udev-Regel ist für Systeme mit logind gedacht. Vor Installation die Gerätekennung prüfen.

## Neu in Version 1.0.0

- Bei „System“ folgt die App dem KDE-Farbschema auch während des Betriebs.
- Volume Sync und Logo-LED zeigen den letzten von der G8 bestätigten Wert für die laufende USB-Verbindung. Nach einem Neuanschluss steht dort bis zur ersten Bestätigung „Nicht ausgelesen“.

## Projekt und Quellen

G8 Companion ist ein unabhängiges Linux-Projekt. Creative und Sound Blaster sind Marken ihrer jeweiligen Inhaber. Das Banner und das Symbol wurden für diese Ausgabe neu gezeichnet. Der Rust-Dienst wird lokal aus dem Quellcode gebaut. [Danksagung](DANK.md) · [Lizenzhinweise](Notices.txt)

## Lizenz

Der eigene Projektcode steht unter der [MIT-Lizenz](LICENSE). Für mitgelieferte Drittsoftware gelten die jeweiligen [Lizenzhinweise](Notices.txt).
