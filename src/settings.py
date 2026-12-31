"""Settings window: an HTML page (settings.html) in a native WebKit window (webwindow.py).

Python calls the page's c2wUpdate / c2wStatus / c2wPressed / c2wSaved functions. Every
change is written to config.toml right away and applied to the running program.
"""

import json
import logging
from pathlib import Path
from typing import Callable

from actions import HELD_ACTIONS, REMOVED_ACTIONS, action_choices, describe, open_in_editor, repeatable
import setups
from ble import BUTTON_LABELS, SIDE_BUTTONS, SIDE_LEFT, SIDE_RIGHT
from config_io import load_raw_toml
from i18n import _
from setups import BOTH, RIGHT, TABLES
from webwindow import WebWindow

log = logging.getLogger("click2whoosh")
PAGE = "settings.html"


# ---------------------------------------------------------------- config.toml

def toml_value(value) -> str:
    if isinstance(value, bool):
        return "true" if value else "false"
    if isinstance(value, (int, float)):
        return str(int(value)) if float(value).is_integer() else str(value)
    if isinstance(value, list):
        return "[" + ", ".join(toml_value(v) for v in value) + "]"
    return json.dumps(str(value), ensure_ascii=False)


def dump_config(raw: dict) -> str:
    lines = ["# Click2Whoosh configuration, written by the Settings window.",
             "# You can also edit it by hand: the possible actions are described in the README.", "",
             "[general]"]
    lines += [f"{key} = {toml_value(value)}" for key, value in raw.get("general", {}).items()]
    lines.append("")
    # One set of buttons for each combination of Clicks; the ones never changed are not written (defaults).
    # Sets this version does not know (written by a newer one) are kept as they are.
    for setup, stored in raw.get("setups", {}).items():
        lines += [f"[setups.{setup}]", f"repeat_buttons = {toml_value(stored['repeat_buttons'])}", ""]
        for table in TABLES:
            lines.append(f"[setups.{setup}.{table}]")
            lines += [f"{key} = {toml_value(value)}" for key, value in stored[table].items()]
            lines.append("")
    return "\n".join(lines)


def apply_button_change(raw: dict, name: str, field: str, value: str) -> None:
    """Changes one button of a setup, read with setups.view(): its tables are changed in place."""
    buttons, long_press, double_press = raw["buttons"], raw["long_press"], raw["double_press"]
    repeat = raw["general"]["repeat_buttons"]

    def set_repeat(on: bool) -> None:
        if on and name not in repeat:
            repeat.append(name)
        elif not on and name in repeat:
            repeat.remove(name)

    if field == "single":
        buttons[name] = value
        if value in HELD_ACTIONS:
            long_press.pop(name, None)
            double_press.pop(name, None)
        if not repeatable(value):
            set_repeat(False)
    elif field == "double":
        if value == "none":
            double_press.pop(name, None)
        else:
            double_press[name] = value
    elif field == "long":
        if value == "repeat":
            long_press.pop(name, None)
            set_repeat(True)
        else:
            set_repeat(False)
            if value == "none":
                long_press.pop(name, None)
            else:
                long_press[name] = value


def update_config(path: Path) -> None:
    """At startup: a configuration from before the setups is converted, and actions that no longer
    exist are replaced."""
    raw = load_raw_toml(path)
    changed = setups.migrate(raw)
    if replace_removed_actions(raw):
        changed = True
    if changed:
        log.info("configuration updated")
        path.write_text(dump_config(raw), encoding="utf-8")


def replace_removed_actions(raw: dict) -> bool:
    """Actions that no longer exist (the experimental fork ones) become the plain steering."""
    changed = False
    for stored in raw.get("setups", {}).values():
        for table in TABLES:
            for name, spec in stored.get(table, {}).items():
                if spec in REMOVED_ACTIONS:
                    stored[table][name] = REMOVED_ACTIONS[spec]
                    changed = True
    return changed


def button_state(raw: dict, name: str) -> dict:
    single = raw.get("buttons", {}).get(name, "none")
    long_spec = raw.get("long_press", {}).get(name)
    repeat = name in raw["general"]["repeat_buttons"]
    if long_spec is None:
        long_spec = "repeat" if repeat and repeatable(single) else "none"
    return {"single": single, "double": raw.get("double_press", {}).get(name, "none"), "long": long_spec,
            "repeatable": repeatable(single), "held": single in HELD_ACTIONS}


def button_side(name: str) -> str:
    """Which Click a button belongs to: "right" or "left"."""
    return "left" if name in SIDE_BUTTONS[SIDE_LEFT] else "right"


def button_summary(raw: dict, setup: str) -> list[dict]:
    """What the buttons of a setup do, in words, for the welcome window: the right Click's and, if the
    setup has it, the left one's."""
    names: list[str] = [*SIDE_BUTTONS[SIDE_RIGHT], *(SIDE_BUTTONS[SIDE_LEFT] if setup == BOTH else ())]
    flat = setups.view(raw, setup)
    extra = {"none": "", "repeat": _("repeats")}
    summary = []
    for name in names:
        state = button_state(flat, name)
        summary.append({"name": name, "label": BUTTON_LABELS[name], "single": describe(state["single"]),
                        "double": extra.get(state["double"], describe(state["double"])),
                        "long": extra.get(state["long"], describe(state["long"])),
                        "held": state["held"],
                        "side": button_side(name)})
    return summary


def setup_labels() -> dict[str, str]:
    """The name of each setup, translated, for the choice in the Settings window."""
    return {RIGHT: _("Right Click"), BOTH: _("Both Clicks")}


def mark_welcome_done(path: Path) -> None:
    """The welcome window was finished: from now on it no longer opens by itself at launch."""
    raw = load_raw_toml(path)
    raw.setdefault("general", {})["welcome_done"] = True
    path.write_text(dump_config(raw), encoding="utf-8")


def general_value(key: str, value):
    """A [general] value as it comes from a page, converted to what config.toml holds."""
    if key in ("use_left_side", "shift_sound"):
        return bool(value)  # yes/no checkboxes
    return int(value)  # milliseconds, percentage


# ---------------------------------------------------------------- window

class SettingsWindow(WebWindow):
    """Must be created and used on the main thread; pressed() and push_status() can be
    called from any thread. With the window in front (focused) the Click's buttons
    only select."""

    def __init__(self, config_path: Path, get_status: Callable[[], dict],
                 on_saved: Callable[[set], None], current_config: Callable[[], object]):
        super().__init__(_("Click2Whoosh – Settings"), PAGE, 860)
        self.config_path = config_path
        self.get_status = get_status
        self.on_saved = on_saved
        self.current_config = current_config

    def show(self) -> None:
        super().show()
        self.push_state()  # after showing it: nothing is sent to a hidden window, and the file may have changed meanwhile

    def on_ready(self) -> None:
        self.push_state()

    # ---- from Python to the page

    def push_state(self) -> None:
        """Full state (re-reads config.toml): on opening and after a save."""
        if self.visible:
            self.call("c2wUpdate", self.state())

    def push_status(self) -> None:
        """Only the Click and MyWhoosh status, every second: no disk reads. Main thread."""
        if self.visible:
            self.call("c2wStatus", self.get_status())

    def pressed(self, name: str, is_pressed: bool) -> None:
        """Called from the Bluetooth thread: self.focused is read cross-thread like self.visible is."""
        self.call("c2wPressed", name, is_pressed, self.focused)

    def state(self) -> dict:
        raw = self.read_raw()
        config = self.current_config()
        general = {
            "use_left_side": config.use_left_side,
            "long_press_ms": round(config.long_press_s * 1000),
            "double_press_ms": round(config.double_window_s * 1000),
            "battery_warning": config.battery_warning,
            "shift_sound": config.shift_sound,
        }
        actions = [{"group": group, "spec": spec, "label": label, "held": spec in HELD_ACTIONS}
                   for group, spec, label in action_choices()]
        names = setup_labels()
        return {
            "setups": {setup: {name: button_state(setups.view(raw, setup), name) for name in BUTTON_LABELS} for setup in names},
            "setup_names": names,
            "labels": BUTTON_LABELS,
            "actions": actions,
            "general": general,
            "status": self.get_status(),
        }

    # ---- from the page to Python

    def read_raw(self) -> dict:
        return load_raw_toml(self.config_path)

    def on_message(self, kind: str, message: dict) -> None:
        if kind == "open_file":
            open_in_editor(self.config_path)
        elif kind == "button":
            raw = self.read_raw()
            setup = str(message["setup"])
            flat = setups.view(raw, setup)  # the setup is written whole as soon as one button changes
            apply_button_change(flat, str(message["name"]), str(message["field"]), str(message["value"]))
            setups.store(raw, setup, flat)
            self.save(raw, set())
        elif kind == "general":
            self.set_general(str(message["key"]), message["value"])

    def set_general(self, key: str, value) -> None:
        """Changes one [general] setting, from this window's page or from another window."""
        raw = self.read_raw()
        value = general_value(key, value)
        raw.setdefault("general", {})[key] = value
        self.save(raw, {key})

    def save(self, raw: dict, changed: set) -> None:
        old_text = self.config_path.read_text(encoding="utf-8")
        self.config_path.write_text(dump_config(raw), encoding="utf-8")
        try:
            self.on_saved(changed)
        except Exception as e:  # configuration rejected: go back to the previous one
            log.error("invalid setting: %s", e)
            self.config_path.write_text(old_text, encoding="utf-8")
            self._eval(f"alert({json.dumps(_('Invalid setting: {error}').format(error=e))})")
        self.push_state()
        self.call("c2wSaved")
