# G8 Companion als Flatpak testen

Dieser Testbuild verwendet den Quellstand von G8 Companion 1.0.5, die App-ID `io.github.Real_Serph.g8-companion-linux` und den Branch `test`. Das AppImage und das Flatpak speichern die Einstellungen getrennt. Das Flatpak ist als lokales Bundle verfügbar.

## Bundle installieren

Auf einem System mit eingerichtetem Flathub das Terminal im Downloadordner öffnen:

```sh
flatpak install --user ./G8-Companion-1.0.5-Shoptest-x86_64.flatpak
flatpak run --branch=test io.github.Real_Serph.g8-companion-linux
```

Zum Entfernen der Testanwendung:

```sh
flatpak uninstall --user io.github.Real_Serph.g8-companion-linux//test
```

## Aus dem Repository bauen

Den Quellcode für Version 1.0.5 entpacken und im Projektstamm arbeiten. Im Projektstamm müssen `Cargo.toml`, `Cargo.lock`, `src/main.rs`, `start.py` und `flatpak/` liegen.

Für einen Build auf einem System mit systemweit eingerichtetem Flathub:

```sh
flatpak install flathub org.flatpak.Builder org.gnome.Sdk//51 org.gnome.Platform//51 org.freedesktop.Sdk.Extension.rust-stable//26.08
flatpak run --filesystem="$PWD" --command=flatpak-builder org.flatpak.Builder --force-clean --compose-url-policy=full --mirror-screenshots-url=https://dl.flathub.org/media --repo=repo build-dir flatpak/io.github.Real_Serph.g8-companion-linux.json
flatpak build-bundle --runtime-repo=https://flathub.org/repo/flathub.flatpakrepo repo G8-Companion-1.0.5-Shoptest-x86_64.flatpak io.github.Real_Serph.g8-companion-linux test
```

Der Builder prüft die heruntergeladenen Quellen gegen SHA256-Prüfsummen und baut und testet das Rust-Backend mit Cargo im Offline-Modus. Bei Änderungen an `Cargo.lock` müssen auch die Quellen unter `flatpak/cargo-sources.json` aktualisiert werden.

## Gerätezugriff

Die G8 an USB-1 anschließen. Für die Steuerschnittstelle braucht der angemeldete Benutzer auf dem Host Schreibzugriff auf das passende hidraw-Gerät. Die mitgelieferte `70-g8-companion.rules` ist für den Host vorgesehen.

Der Testbuild nutzt `--device=all` für direkte hidraw- und ALSA-Zugriffe. Diese Berechtigung gibt in der Sandbox auch andere Gerätedateien frei, soweit der Benutzer darauf zugreifen darf. Der G8-Code prüft die Kennungen 041e:329b und die USB-Schnittstelle 04. PulseAudio-Kompatibilität und der PipeWire-Socket dienen der Lautstärke-, Quellen- und Filtersteuerung. Die Verbindung zwischen GTK-Oberfläche und Rust-Backend läuft innerhalb der Sandbox über Loopback. Die App fordert keine Netzwerk- oder Home-Verzeichnis-Freigabe an.

## Hardwaretests mit Version 1.0.4 auf Bazzite

- Start des exportierten x86_64-Bundles und Erkennung der G8 als verbunden.
- Abfrage von Direct Mode und Ausgang über HID.
- Auslesen der ALSA-Mixersteuerung und Erkennung der Wiedergabe- und Aufnahme-Endpunkte.
- Anlegen und Beenden des virtuellen PipeWire-Kopfhörerausgangs für Stereo, 5.1 und 7.1.

Für die Freigabe stehen Hörtest, Mikrofonaufnahme und ein Test auf einem zweiten System aus. Für eine Flathub-Einreichung sind insbesondere die breite Geräteberechtigung und die endgültigen Veröffentlichungsmetadaten zu prüfen.
