"""The HTML pages: no emoji (icons are inline SVG) and every icon they ask for is defined.

    .venv/bin/python -m unittest tests.test_pages
"""

import re
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

import i18n
import webwindow

webwindow.HTML_DIR = ROOT / "src"
# pictographs and dingbats (✅ ✨ ...); the plain check marks ✓ (U+2713) and ✔ (U+2714) are allowed
EMOJI = re.compile("[\U0001F300-\U0001FAFF⌀-⏿☀-⛿✀-✒✕-➿]")


class PagesTest(unittest.TestCase):
    def test_pages_have_no_emoji(self):
        for name in ("settings.html", "onboarding.html"):
            self.assertEqual(EMOJI.findall(webwindow.page_html(name)), [], name)

    def test_every_icon_used_exists(self):
        html = webwindow.page_html("onboarding.html")
        names = set(re.findall(r'data-icon="(\w+)"', html))
        self.assertTrue(names)
        for name in names:
            self.assertRegex(html, rf"\b{name}:\s*`<svg|ICONS\.{name} = ICONS\.\w+;")

    def test_onboarding_summary_icons_exist(self):
        html = webwindow.page_html("onboarding.html")
        summary = html.split("function renderSummary")[1].split("$(\"summary\")")[0]
        keys = set(re.findall(r'\["(\w+)",', summary))
        self.assertEqual(keys, {"bluetooth", "network", "keyboard", "controller", "cyclist"})
        for key in keys:
            self.assertRegex(html, rf"\b{key}:\s*`<svg|ICONS\.{key} = ICONS\.\w+;")

    def test_translucent_flag_makes_body_transparent(self):
        self.assertNotIn("background: transparent", webwindow.page_html("settings.html"))
        self.assertIn("background: transparent",
                      webwindow.page_html("settings.html", translucent=True))


if __name__ == "__main__":
    unittest.main()
