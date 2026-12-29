"""Generate the two original gallery components with independent themes."""
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts/vendor"))
import pixel_profile as pixel

config = json.loads((ROOT / "config/profile.json").read_text())
pixel.OUT = str(ROOT / "assets")
pixel.apply_theme("dusk")
pixel.CHARACTER = "ghost"
pixel.banner(config)
pixel.apply_theme("ocean")
pixel.CHARACTER = "cat"
pixel.status_card(config)
from xml.etree import ElementTree as ET
ET.register_namespace("", "http://www.w3.org/2000/svg")
for name in ("banner", "status"):
    tree = ET.parse(ROOT / f"assets/{name}.svg")
    for parent in tree.iter():
        for child in list(parent):
            if child.tag.split("}")[-1] in ("animate", "animateTransform"):
                parent.remove(child)
    if name == "status":
        tree.find(".//{*}clipPath[@id='bar']/{*}rect").set("width", "320")
    tree.write(ROOT / f"assets/{name}-still.svg", encoding="utf-8")
