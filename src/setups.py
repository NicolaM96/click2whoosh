"""Setups: one map of buttons for each combination of Clicks (no Cocoa here).

Which Clicks are connected decides the setup in use (setup_for), so the same button can do different
things with the right Click alone or with both. Each setup has its own buttons, long presses, double
clicks and repeating buttons: defaults here, overridden in config.toml ([setups.<name>...]) as soon
as one is changed in Settings.
"""

import copy

from ble import BUTTONS as CLICK_BUTTONS

RIGHT, BOTH = "right", "both"
SETUPS = (RIGHT, BOTH)  # the order of the choice in Settings
TABLES = ("buttons", "long_press", "double_press")


def setup_for(left: bool) -> str:
    """The setup that fits the Clicks connected: a left Click, even without the right one, counts as both."""
    return BOTH if left else RIGHT


# ---------------------------------------------------------------- defaults

SHIFT_UP, SHIFT_DOWN = "obc:shift_up", "obc:shift_down"
STEER_LEFT, STEER_RIGHT = "obc:steer_left", "obc:steer_right"

# The Click alone does everything; with both, as in Zwift: − and + shift, arrows steer and set the volume.
_RIGHT_CLICK = {"plus": SHIFT_UP, "b": SHIFT_DOWN, "z": STEER_LEFT, "a": STEER_RIGHT, "y": "media:playpause",
                "minus": SHIFT_DOWN, "nav_up": SHIFT_UP, "nav_down": SHIFT_DOWN,
                "nav_left": STEER_LEFT, "nav_right": STEER_RIGHT}
_BOTH_CLICKS = {"plus": SHIFT_UP, "minus": SHIFT_DOWN, "nav_left": STEER_LEFT, "nav_right": STEER_RIGHT,
                "nav_up": "media:volup", "nav_down": "media:voldown", "y": "media:playpause",
                "z": "key:u", "a": "key:2", "b": "screenshot"}

# "repeat_buttons": the buttons that repeat the click while held (e.g. several shifts in a row).
DEFAULTS = {
    RIGHT: {"buttons": _RIGHT_CLICK, "repeat_buttons": ["plus", "b", "minus"]},
    BOTH: {"buttons": _BOTH_CLICKS, "repeat_buttons": ["plus", "minus", "nav_up", "nav_down"]},
}
DEFAULT_REPEAT_BUTTONS = DEFAULTS[RIGHT]["repeat_buttons"]
for _defaults in DEFAULTS.values():
    _defaults["long_press"] = {"y": "media:previous"}
    _defaults["double_press"] = {"y": "media:next"}


# ---------------------------------------------------------------- reading and writing

def tables(raw: dict, setup: str) -> dict:
    """The setup's tables (buttons, long_press, double_press, repeat_buttons): what config.toml says
    if it has them, otherwise the defaults. A copy that can be changed."""
    stored = raw.get("setups", {}).get(setup, {})
    return {key: copy.deepcopy(stored[key] if key in stored else DEFAULTS[setup][key]) for key in (*TABLES, "repeat_buttons")}


def view(raw: dict, setup: str) -> dict:
    """The setup as the old flat configuration looked ("buttons", "long_press", "double_press" and
    general.repeat_buttons), for the functions that read and change one button."""
    t = tables(raw, setup)
    return {**{key: t[key] for key in TABLES}, "general": {"repeat_buttons": t["repeat_buttons"]}}


def store(raw: dict, setup: str, changed_view: dict) -> None:
    """Writes a view (as returned by view(), then changed) back as the setup's tables."""
    raw.setdefault("setups", {})[setup] = {
        **{key: changed_view[key] for key in TABLES}, "repeat_buttons": changed_view["general"]["repeat_buttons"]}


def migrate(raw: dict) -> bool:
    """A configuration from before the setups had one [buttons] table (and long_press, double_press and
    general.repeat_buttons). If those were customized they become the setup of the Clicks in use
    (both Clicks, or the right one); if they were the defaults of some mode they are just dropped."""
    if "buttons" not in raw:
        return False
    old = raw.pop("buttons")
    long_press, double_press = raw.pop("long_press", {}), raw.pop("double_press", {})
    general = raw.setdefault("general", {})
    repeat = general.pop("repeat_buttons", None)
    clicks = {name: spec for name, spec in old.items() if name in CLICK_BUTTONS}
    for setup in SETUPS:
        defaults = DEFAULTS[setup]
        if (clicks == {name: defaults["buttons"][name] for name in clicks}
                and set(repeat if repeat is not None else DEFAULT_REPEAT_BUTTONS) == set(defaults["repeat_buttons"])
                and long_press == defaults["long_press"] and double_press == defaults["double_press"]):
            return True
    target = BOTH if general.get("use_left_side") else RIGHT
    mine = tables({}, target)
    mine["buttons"].update(clicks)
    mine["long_press"], mine["double_press"] = long_press, double_press
    if repeat is not None:
        mine["repeat_buttons"] = list(repeat)
    raw.setdefault("setups", {})[target] = mine
    return True
