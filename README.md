# G8 Companion App

Mit G8 Companion steuerst du deine Sound Blaster G8 unter Linux. Mein Ziel ist es, möglichst viele Funktionen der G8 auch unter Linux nutzbar zu machen. Bei der Entwicklung hat mich OpenAI Codex unterstützt.

G8 Companion is a native Linux desktop app for the Creative Sound Blaster G8. Connect the G8 to USB-1 to control playback, recording and device settings in English or German.

<img width="1132" height="781" alt="Vorschau" src="https://github.com/user-attachments/assets/f616138e-d8f4-4732-b630-e7a709b24ff8" />

## Download für Linux · Linux downloads

- **[AppImage herunterladen](https://github.com/Real-Serph/g8-companion-linux/releases/latest)** – die aktuelle Version für Linux x86_64.
- **[Flatpak-Testversion ausprobieren](https://github.com/Real-Serph/g8-companion-linux/releases/latest)** – das x86_64-Testpaket und die [Installationsanleitung](flatpak/README.md).

English: Choose the AppImage for the latest release, or try the Flatpak test build. Both support English and German.

## What you can do

- **Tune the sound.** Adjust Surround, Crystalizer, Bass, Smart Volume and Dialog+ individually. Shape the response with a 10-band equalizer, choose an EQ preset or save your own. Changes apply automatically. The EQ graph is 50% taller, with a smooth curve, a marker for each band and shading relative to 0 dB.
- **Switch modes and outputs.** Select Direct Mode or Scout Mode and switch between headphones and speakers (line-out). The app also follows Direct Mode changes made on the G8 itself.
- **Save sound profiles.** Start with presets for music, movies, gaming or footsteps. Create up to eight personal profiles, then load, rename, update or delete them.
- **Set up playback.** Make the G8 your default output, adjust volume and stereo balance, mute playback and test the left and right channels. Choose among the USB formats reported for the current mode, or use automatic selection.
- **Mix and monitor inputs.** Choose Line In, External Mic, S/PDIF In or What U Hear for recording. Adjust recording and monitoring levels separately where supported, link the left and right controls, and check the live input meters for clipping.
- **Configure headphones and Dolby Digital.** Select Normal, Full or Night dynamic range on the G8’s Dolby Digital decoder. The optional PipeWire headphone output supports stereo and 5.1/7.1-to-stereo downmix with an adjustable 40–200 Hz bass crossover.
- **Export diagnostics.** In Settings → Device details, preview the report, copy it or save it as a text file. Serial numbers and personal file paths are omitted.
- **Manage the device.** Check USB connection status, serial number and device revision. Set Volume Sync and the Sound Blaster logo LED, or restore factory settings after confirmation.
- **Personalize the interface.** Choose German or English, light or dark appearance, or follow the KDE system theme. Enable compact view and show the current audio format.

**Switch to English:** Open **Einstellungen → App-Sprache**, choose **English** and click **Restart app**.

## Funktionen

- **Klang anpassen.** Surround, Crystalizer, Bass, Smart Volume und Dialog+ einzeln regeln. Im 10-Band-Equalizer eine Vorlage wählen oder eine eigene EQ-Kurve speichern. Klangänderungen werden automatisch übertragen. Der EQ-Graph 50 % höher. Die geglättete Kurve markiert jedes Band und zeigt Anhebungen und Absenkungen relativ zu 0 dB.
- **Modus und Ausgang wechseln.** Direct Mode oder Scout Mode aktivieren und zwischen Kopfhörer und Lautsprecher (Line-Out) umschalten. Beim Wechsel des Direct Mode an der G8 folgt die Anzeige in der App.
- **Klangprofile verwalten.** Vorlagen für Musik, Filme, Spiele oder Schritte laden. Bis zu acht eigene Profile anlegen, laden, umbenennen, aktualisieren oder löschen.
- **Wiedergabe einstellen.** Die G8 als Standardausgabe wählen, Lautstärke und Balance regeln, stummschalten und beide Stereokanäle einzeln testen. Für Wiedergabe und Aufnahme stehen die USB-Formate des aktuellen Modus sowie eine automatische Auswahl bereit.
- **Aufnehmen und mithören.** Line In, externes Mikrofon, S/PDIF In oder What U Hear als Aufnahmequelle wählen. Aufnahme- und Mithörpegel je nach Eingang getrennt regeln, linke und rechte Regler koppeln und Übersteuerung am Live-Pegel erkennen.
- **Decoder und Kopfhörer konfigurieren.** Am Dolby-Digital-Decoder der G8 zwischen Normal, Full und Night wählen. Der optionale virtuelle PipeWire-Kopfhörerausgang unterstützt Stereo sowie den Downmix von 5.1 oder 7.1 auf Stereo. Die Trennfrequenz für den Bass ist von 40 bis 200 Hz einstellbar.
- **Diagnose exportieren.** Unter Einstellungen → Gerätedaten den Bericht ansehen, kopieren oder als Textdatei speichern. Seriennummer und persönliche Dateipfade werden ausgelassen.
- **Gerät verwalten.** USB-Verbindungsstatus, Seriennummer und Geräterevision ansehen. Volume Sync und Logo-LED schalten oder die G8 nach Bestätigung auf Werkseinstellungen zurücksetzen.
- **Oberfläche anpassen.** Unter **Einstellungen → App-Sprache** Deutsch oder Englisch wählen und die App neu starten. Helles, dunkles oder KDE-Systemdesign wählen, die kompakte Ansicht aktivieren und das aktuelle Audioformat einblenden.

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

## Projekt und Quellen

G8 Companion ist ein unabhängiges Linux-Projekt. Creative und Sound Blaster sind Marken ihrer jeweiligen Inhaber. Das Banner und das Symbol wurden für diese Ausgabe neu gezeichnet. Der Rust-Dienst wird lokal aus dem Quellcode gebaut. [Danksagung](DANK.md) · [Drittlizenzen](THIRD_PARTY_LICENSES.md)

## Lizenz

Der eigene Projektcode steht unter der [MIT-Lizenz](LICENSE). Für mitgelieferte Drittsoftware gelten die jeweiligen [Drittlizenzen](THIRD_PARTY_LICENSES.md).
