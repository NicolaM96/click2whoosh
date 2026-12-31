# Changelog

All notable changes are listed here. The format follows
[Keep a Changelog](https://keepachangelog.com/en/1.1.0/) and the project uses
[Semantic Versioning](https://semver.org).

## [1.2.0] - Unreleased

### Added
- One set of buttons for the right Click alone and one for both Clicks. The app uses the one that fits the
  Clicks connected at that moment, and Settings ("Buttons for") lets you choose and change either.
- Shift actions repeated 2 to 5 times in a row ("Shift up ×3"), to simulate a change of chainring.
- Check for Updates in the menu.

### Changed
- New look for the Settings and welcome windows: native macOS controls and transparency, line icons instead
  of emoji, and a button that stands out more on the drawing while you press it.
- Only the right Click is on by default. The left Click, which needs a restart every minute and drains its
  battery faster, is now a conscious choice (Settings → Advanced → Also use the left Click). Existing
  configurations keep their setting, and customized buttons move to the matching set.

### Fixed
- The right Click no longer switches itself off after a minute if a firmware refuses or ignores the sequence
  that keeps it awake: the app tries again, then falls back to restarting it. Not tested on a real 1.2.0 Click.
- Bursts of shifts pressed close together no longer mix and lose shifts, and a burst sent through the
  keyboard stops if MyWhoosh is no longer in front.
- Settings show the current values every time the window is opened.
- The welcome window now reopens at launch until you finish it: after allowing Screen Recording macOS asks
  to restart the app, and the explanation used to be lost.

## [1.1.0] - 2026-11-11

First public release.

### Added
- Support for both Zwift Click v2 controllers (left and right), kept awake without the Zwift app.
- Gears and steering sent to MyWhoosh over the network with OpenBikeControl, with a keyboard fallback.
- Every button configurable for click, double click and long press: gears, steering, music, volume,
  emotes, MyWhoosh's minimal UI, screenshots.
- Welcome window for permissions and pairing, and a Settings window.
- Battery level of each Click, a sound on every shift, alerts for low battery, MyWhoosh disconnected or
  unexpected firmware.
- English and Italian interface, following the language of the Mac.
- Packaging as `Click2Whoosh.app` and `.dmg` (`packaging/build.sh`).

### Changed
- Left Click: it is restarted as soon as it reports its lock, instead of on a timer.

### Known limitations
- Tested only with Click v2 firmware 1.1.0. Firmware 1.2.0 is not verified yet.
- MyWhoosh lets you choose Track A/B at forks only with the mouse.

[1.2.0]: ../../releases/tag/v1.2.0
[1.1.0]: ../../releases/tag/v1.1.0
