"""Validate the renderer output before it can replace the previous snapshot."""
from pathlib import Path
import base64
import sys
from xml.etree import ElementTree as ET
p = Path(sys.argv[1])
svg = p.read_text()
ET.fromstring(svg)
import re
root = ET.fromstring(svg)
w, h = (root.attrib[k] for k in ('width', 'height'))
svg = svg.replace('<svg ', f'<svg viewBox="0 0 {w} {h}" ', 1)
frames = re.findall(r'([\d.]+)%\{transform:translateX\((-?[\d.]+)px\)\}', svg)
final = frames[-2][1]  # last readable frame, before the trailing carriage return
reel = re.search(r'<g class="([^"]+)"><svg x="0" y="0" width=', svg)[1]
css = (f'.{reel}{{transform:translateX({final}px)}}.avatarPhotoReveal{{opacity:1}}'
       '@keyframes cursorBlink{50%{opacity:0}}#b rect{animation:cursorBlink 1s step-end infinite}'
       f'@media(prefers-reduced-motion:reduce){{.{reel},.avatarPhotoReveal,#b rect{{animation:none!important}}}}')
svg = svg[:svg.rindex('</svg>')] + '<style>' + css + '</style></svg>\n'
# Reuse the original pixel skyline behind the full transcript.
scene = Path(__file__).with_name("roof-scene.svg").read_bytes()
def scene_image(data):
    encoded = base64.b64encode(data).decode("ascii")
    return f'<image x="0" y="0" width="{w}" height="{h}" preserveAspectRatio="xMaxYMid slice" opacity=".48" href="data:image/svg+xml;base64,{encoded}"/>'

for old, new in {"rgb(255,121,198)": "#67ff96", "rgb(139,233,253)": "#99c7ad",
                 "rgb(80,250,123)": "#67ff96", "rgb(241,250,140)": "#abffd0",
                 "#ff5f58": "#67ff96", "#ffbd2e": "#388e65", "#18c132": "#225139"}.items():
    svg = svg.replace(old, new)
# The outer rectangle supplies the base colour; the inner canvas must be clear.
svg = re.sub(r'(<rect[^>]*class="a")', lambda m: m[0] if m.start() == svg.index('<rect') else m[0] + ' fill-opacity="0"', svg)
background_end = svg.index('</rect>') + len('</rect>')
# Animate in the outer SVG clock so motion works inside GitHub's image elements.
sky_motion = """
<svg x="0" y="0" width="100%" height="30%" viewBox="0 0 840 210" preserveAspectRatio="none" aria-hidden="true">
  <style>
    @keyframes glimmer{0%,100%{opacity:.18}50%{opacity:.86}}
    @keyframes meteor{0%,74%,100%{opacity:0}75%{opacity:.75;transform:translate(0,0)}81%{opacity:0;transform:translate(-105px,38px)}}
    @keyframes satellite{0%{transform:translate(0,0);opacity:0}15%,75%{opacity:.6}100%{transform:translate(210px,-16px);opacity:0}}
  </style>
  <g fill="#c8ffe3">
    <path d="M590 55h2v3h3v2h-3v3h-2v-3h-3v-2h3z" style="animation:glimmer 4.7s ease-in-out infinite"/>
    <path d="M728 95h2v3h3v2h-3v3h-2v-3h-3v-2h3z" style="animation:glimmer 6.1s -2s ease-in-out infinite"/>
    <circle cx="402" cy="67" r="1.5" style="animation:glimmer 5.3s -1s infinite"/>
    <circle cx="370" cy="38" r="1.5" opacity="0" style="animation:satellite 24s linear infinite"/>
  </g>
  <g stroke="#a4fbd8" stroke-linecap="round" opacity="0" style="animation:meteor 13s -4s linear infinite">
    <path d="M746 46l18 -7" opacity=".4"/><path d="M746 46l5 -2" stroke-width="2"/>
  </g>
  <g stroke="#96e7c8" opacity="0" style="animation:meteor 19s -5s linear infinite">
    <path d="M548 29l14 -5" opacity=".55"/><circle cx="548" cy="29" r="1" fill="#deffef"/>
  </g>
</svg>"""
svg = svg[:background_end] + scene_image(scene) + sky_motion + svg[background_end:]
ET.fromstring(svg)
p.write_text(svg)

# Preserve the completed transcript as a small single-frame image for reduced motion.
ET.register_namespace("", "http://www.w3.org/2000/svg")
ET.register_namespace("xlink", "http://www.w3.org/1999/xlink")
static_scene = re.sub(rb'animation:[^;"\}]+', b'animation:none', scene)
root = ET.fromstring(svg.replace(scene_image(scene), scene_image(static_scene)).replace(sky_motion, ""))
group = next(g for g in root.iter() if g.get("class") == reel)
strip = group[0]
last = next(frame for frame in strip if frame.get("x") == str(-int(final)))
group.clear()
last.set("x", "0")
group.append(last)
css_base = re.search(r'<style>([^<]*?)\.' + reel + r'\{animation-duration:', svg, re.S)[1]
for parent in root.iter():
    for child in list(parent):
        if child.tag.endswith("}style"):
            parent.remove(child)
style = ET.SubElement(root, "{http://www.w3.org/2000/svg}style")
style.text = css_base + ".avatarPhotoReveal{opacity:1}"
used = {n.get("{http://www.w3.org/1999/xlink}href") for n in last.iter()}
for defs in root.findall(".//{*}defs"):
    for child in list(defs):
        if child.tag.endswith("}symbol") and "#"+child.get("id") not in used:
            defs.remove(child)
still = p.with_name("terminal-still.svg")
tmp_still = still.with_suffix(".svg.tmp")
ET.ElementTree(root).write(tmp_still,encoding="utf-8")
tmp_still.replace(still)
