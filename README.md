<p align="center"><img src="docs/images/logo.png" width="128" alt="Click2Whoosh"></p>

# Click2Whoosh

**English** · [Italiano](README.it.md)

Use **Zwift Click v2** controllers with **MyWhoosh** on a Mac: gears, steering, music and more, without
the Zwift app. A menu bar app written in Python.

![Settings](docs/images/en/settings.png)

| Connecting | Buttons |
|---|---|
| ![Connect the Click](docs/images/en/connect.png) | ![Buttons](docs/images/en/buttons.png) |

## Features
- **Both Clicks** (left and right), kept awake without the Zwift app and switched off when not needed, to save battery. Only the right one is on by default; the left Click is up to you (Settings → Advanced), because it needs a workaround: unless Zwift has unlocked it, it stops sending buttons about a minute after it starts, so the app restarts it every minute or so. Each restart pauses it for about 4 seconds, and its battery runs down faster than the right one's.
- **Gears and steering sent to MyWhoosh over the network** with [OpenBikeControl](https://github.com/OpenBikeControl/openbikecontrol-protocol): they work even when MyWhoosh is not in front, with a keyboard fallback.
- **Every button configurable** for click, double click and long press: gears, steering, music, volume, emotes, MyWhoosh's minimal UI, screenshots.
- **Welcome window** that asks for permissions one at a time and explains buttons and menu; **Settings** with a drawing of the Clicks that lights up as you press them.
- Battery of each Click, a sound on every shift (the Click v2 does not vibrate), alerts for low battery, MyWhoosh disconnected or changed firmware.

The interface is in English and Italian, following your Mac's language. More languages are welcome: see [CONTRIBUTING.md](CONTRIBUTING.md#translations).

## Buttons with one or both Clicks
The buttons depend on which Clicks are connected, and the app picks the right set by itself while you ride. In Settings, **Buttons for** lets you choose either set and change its buttons: each one keeps its own.

| Set | When | Defaults |
|---|---|---|
| Right Click | only the right Click | **+** shift up, **B** shift down, **Z/A** steer, **Y** music |
| Both Clicks | both Clicks | as in Zwift: **+/−** shift, **←/→** steer, **↑/↓** volume, **Y** music, **Z** minimal UI, **A** "wave" emote, **B** Mac screenshot |

Only the right Click is used by default: the left one needs a workaround that costs battery, so you turn it on yourself in Settings → Advanced → Also use the left Click. Every button can do one thing with a click, another with a double click and another when held.

**Forks in the road**: MyWhoosh lets you choose Track A/B only with the mouse; neither the Click nor the keyboard can do it (tried).

## Install
1. Download `Click2Whoosh.dmg` from **Releases** and drag the app to Applications.
2. The app is not notarized by Apple: on first launch open System Settings → Privacy & Security → **Open Anyway**.
3. The welcome window guides you through permissions (Bluetooth, Local Network, Accessibility) and pairing.
4. In MyWhoosh, once: **Connections** screen → **OpenBikeControl** icon at the top right → **Click2Whoosh** → **Yes**.

Requires macOS 11 or later (tested on macOS 27, Click v2 firmware 1.1.0, MyWhoosh 5.7.0).
**Firmware 1.2.0 is not verified yet.** Its release notes mention no protocol changes, but Zwift offers no way back to 1.1.0, so I don't update my own Clicks. If you already have 1.2.0, please [tell me whether it works](../../issues/new?template=firmware.md): the app shows a notice with any firmware other than 1.1.0 and the log (menu → Open Log) says where it fails.

## From source (Python 3.11+)
```bash
python3 -m venv .venv
.venv/bin/pip install -r requirements-dev.txt
.venv/bin/pybabel compile -d src/locale -D click2whoosh   # translations (without this: English only)
.venv/bin/python src/app.py                 # the app, with its menu bar icon
.venv/bin/python -m unittest discover tests # tests, no hardware needed
packaging/build.sh                          # Click2Whoosh.app and .dmg in packaging/dist
```
From Terminal, the Bluetooth and Accessibility permissions go to the Terminal app. `build.sh` signs the app
with a keychain certificate named "Click2Whoosh" if present (Keychain Access → Certificate Assistant →
Create a Certificate… → Self-Signed Root, Code Signing), so permissions survive rebuilds; otherwise ad-hoc.

Configuration: `~/Library/Application Support/Click2Whoosh/config.toml` (template in `src/config.toml`).
Log: `~/Library/Logs/Click2Whoosh/click2whoosh.log`, also from the menu.
To try another language: `C2W_LANG=it .venv/bin/python src/app.py`.

## How it works
The Click v2 Bluetooth protocol, the sequence that keeps it awake, what MyWhoosh accepts and the macOS
details: [docs/HOW-IT-WORKS.md](docs/HOW-IT-WORKS.md).

## Credits
- [BikeControl](https://github.com/OpenBikeControl/bikecontrol): the Click v2 protocol comes from its public sources and from observing Bluetooth traffic. Click2Whoosh's code is written from scratch. If you need more (Windows, iPhone, Android, other controllers and apps), use BikeControl.
- [OpenBikeControl](https://github.com/OpenBikeControl/openbikecontrol-protocol), the open protocol MyWhoosh uses to receive commands.
- Built with the help of [Claude](https://claude.com/claude-code), Anthropic's AI assistant.

Independent project, not affiliated with Zwift or MyWhoosh. Zwift Click and MyWhoosh are trademarks of their respective owners.

## License
[PolyForm Noncommercial 1.0.0](LICENSE.md): free to use, study and modify for noncommercial purposes.
