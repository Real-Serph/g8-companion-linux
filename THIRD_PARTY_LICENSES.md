# Third-party licenses · Drittlizenzen

G8 Companion’s own code is distributed under the [MIT License](LICENSE).
The following notices refer to components used to run or package the application.

| Component | Where it is used | License notices |
| --- | --- | --- |
| Rust libraries linked into the backend | AppImage and Flatpak | [Crate versions and upstream license texts](Notices.txt) |
| AppImage Type 2 runtime | AppImage launcher | [Runtime license from the packaged revision](AppImage-runtime-LICENSE.txt) · [upstream source](https://github.com/AppImage/type2-runtime/tree/fedfad5) |
| ALSA amixer (alsa-utils 1.2.14) | Included in the Flatpak test build | The bundle installs the upstream COPYING file in /app/share/licenses/amixer/. [ALSA source](https://www.alsa-project.org/files/pub/utils/alsa-utils-1.2.14.tar.bz2) |
| PipeWire 1.6.11 and filter-chain modules | Included in the Flatpak test build | The bundle installs LICENSE and COPYING in /app/share/licenses/pipewire/. [PipeWire source](https://github.com/PipeWire/pipewire/tree/1.6.11) |

Python, GTK 3, PyGObject, Cairo, librsvg and the sound server are provided by the system or the Flatpak runtime. For protocol references and acknowledgements see [Credits](CREDITS.md) or [Danksagung](DANK.md).
