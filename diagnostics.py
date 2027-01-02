"""Read-only support report. Export only known device fields and fixed error labels."""
import errno
import os
import platform
import re
import subprocess
from pathlib import Path


def read_id(path):
    try:
        return path.read_text().strip().lower()
    except OSError:
        return ''


def distro():
    for path in (Path('/run/host/etc/os-release'), Path('/etc/os-release')):
        try:
            values = dict(line.split('=', 1) for line in path.read_text().splitlines() if '=' in line)
        except OSError:
            continue
        name = values.get('ID', '').strip('"')
        version = values.get('VERSION_ID', '').strip('"')
        if re.fullmatch(r'[a-z0-9._-]+', name):
            return name + (' ' + version if re.fullmatch(r'[a-zA-Z0-9._-]+', version) else '')
    return '—'


def mixer_fields(raw, sources):
    blocks = {}
    for chunk in raw.split("Simple mixer control '")[1:]:
        name, _, body = chunk.partition("',0")
        blocks[name] = body
    match = re.search(r"Item0: '([^']+)'", blocks.get('PCM Capture Source', ''))
    if not match or match[1] not in sources:
        return None, {}
    source = match[1]
    result = {}
    for direction in ('Capture', 'Playback'):
        result[direction] = re.findall(direction + r' \d+ \[(\d+%)\] \[[^\]]+\] \[(on|off)\]', blocks.get(source, ''))
    return source, result


def make_report(tr, version, audio, node, mixer, target, sources, states, command):
    unknown = tr('Nicht auslesbar')
    def yes(value):
        return tr('Ja') if value else tr('Nein')
    def switch(value):
        return tr('Ein') if value else tr('Aus')

    usb = Path('/sys/bus/usb/devices')
    count = sum(read_id(p / 'idProduct') == '329b' and read_id(p / 'idVendor') == '041e'
                for p in usb.iterdir()) if usb.is_dir() else None
    try:
        fd = os.open(node(), os.O_RDWR | os.O_NONBLOCK)
        os.close(fd)
        hid = tr('Lesen und Schreiben möglich')
    except OSError as exc:
        hid = tr('Zugriff verweigert') if exc.errno in (errno.EACCES, errno.EPERM) else tr('Öffnen fehlgeschlagen')
        hid += ' (' + errno.errorcode.get(exc.errno, 'OS') + ')'
    except RuntimeError:
        hid = tr('Keine eindeutige HID-Schnittstelle')
    default = unknown
    try:
        sink = target()
        current = subprocess.check_output(['pactl', 'get-default-sink'], text=True, timeout=3).strip()
        if current:
            default = yes(current == sink)
    except (ValueError, OSError, subprocess.SubprocessError):
        pass
    try:
        source, levels = mixer_fields(mixer(), sources)
    except (RuntimeError, OSError, subprocess.SubprocessError):
        source, levels = None, {}
    package = 'Flatpak' if os.getenv('FLATPAK_ID') else 'AppImage' if os.getenv('APPIMAGE') else tr('Lokaler Start')
    lines = ['G8 Companion ' + version, f'{package} · {distro()} · Linux {platform.release()}', '']
    def field(name, value):
        lines.append(f'{tr(name)}: {value}')
    field('G8 an USB-1', str(count) if count is not None else unknown)
    field('HID-Zugriff', hid)
    field('G8 als Standardausgabe', default)
    fmt = (audio or {}).get('format')
    field('Audioformat', fmt if isinstance(fmt, str) and re.fullmatch(r'[a-z0-9]+ \d+ch \d+Hz', fmt) else unknown)
    volume = (audio or {}).get('volume')
    field('Lautstärke', f'{volume:g} %' if type(volume) in (float, int) else unknown)
    muted = (audio or {}).get('mute')
    field('Stumm', yes(muted) if type(muted) is bool else unknown)
    field('Aufnahmequelle der G8', source or unknown)
    for direction, title in [('Capture', 'Aufnahme'), ('Playback', 'Mithören')]:
        channels = levels.get(direction, [])
        value = ' · '.join(f'{side} {gain} ({switch(state == "on")})'
                           for side, (gain, state) in zip('LR', channels)) if len(channels) == 2 else unknown
        field(title, value)
    lines.append('')
    for name, state in states.items():
        field(name, state)
    field('Letzter Gerätebefehl', ' · '.join(map(tr, command)) if command else tr('Keiner in dieser Sitzung'))
    return '\n'.join(lines) + '\n'
