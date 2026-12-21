"""Builds the Lowtrack demo catalog art + data.

Outputs:
  svg/*.svg        product art, 1600x1200, transparent background
  catalog.json     products, colorways, sizes, prices, metafields (read by seed.py)

Every shoe is the same original side-profile drawing with a different silhouette
tweak and colorway. The brand mark is two slanted "lane" bars.
Run:  python generate.py && sh render.sh
"""
import json
import os

W, H = 1600, 1200
os.makedirs("svg", exist_ok=True)


def doc(name, body, defs=""):
    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">
<defs>
  <filter id="soft" x="-20%" y="-200%" width="140%" height="500%"><feGaussianBlur stdDeviation="22"/></filter>
  <pattern id="mesh" width="14" height="14" patternUnits="userSpaceOnUse">
    <circle cx="7" cy="7" r="2.2" fill="#000" fill-opacity="0.10"/>
  </pattern>
  <pattern id="suede" width="6" height="6" patternUnits="userSpaceOnUse">
    <rect width="6" height="6" fill="#fff" fill-opacity="0"/>
    <circle cx="2" cy="3" r="0.9" fill="#000" fill-opacity="0.07"/>
    <circle cx="5" cy="1" r="0.7" fill="#fff" fill-opacity="0.08"/>
  </pattern>
  {defs}
</defs>
<style>svg{{background:transparent}}</style>
{body}
</svg>"""
    with open(f"svg/{name}.svg", "w", encoding="utf-8") as f:
        f.write(svg)
    return name


def shoe(c, profile="runner"):
    """Side view, toe pointing left. c = colorway dict."""
    # Silhouette tweaks per model
    sole_h = {"runner": 0, "flat": -28, "trail": 22, "court": -10, "tempo": 34}[profile]
    collar = {"runner": 0, "flat": 22, "trail": -10, "court": -6, "tempo": 6}[profile]
    mid_top = 790 - sole_h
    s = []
    # floor shadow
    s.append('<ellipse cx="800" cy="960" rx="600" ry="26" fill="#000" fill-opacity="0.28" filter="url(#soft)"/>')
    # outsole
    s.append(f'<path d="M 232 905 C 236 935 262 948 312 950 L 1300 950 C 1352 950 1378 932 1384 900 L 1384 880 L 232 885 Z" fill="{c["outsole"]}"/>')
    # herringbone hint on outsole edge
    teeth = "".join(f'<path d="M {x} 950 l 12 -14 l 12 14" fill="none" stroke="#000" stroke-opacity="0.18" stroke-width="3"/>'
                    for x in range(300, 1300, 34))
    s.append(teeth)
    # midsole
    s.append(f'<path d="M 214 858 C 212 892 240 910 300 912 L 1300 912 C 1362 912 1392 888 1392 848 '
             f'L 1388 {mid_top} C 1100 {mid_top + 18} 640 {mid_top + 28} 300 {mid_top + 12} C 244 {mid_top + 10} 216 {mid_top + 30} 214 858 Z" '
             f'fill="{c["sole"]}"/>')
    # midsole line + texture shade
    s.append(f'<path d="M 240 {860 - sole_h // 3} C 600 {872 - sole_h // 3} 1000 {868 - sole_h // 3} 1380 {850 - sole_h // 3}" fill="none" '
             f'stroke="{c["sole_line"]}" stroke-width="7" stroke-linecap="round"/>')
    s.append(f'<path d="M 214 858 C 212 892 240 910 300 912 L 1300 912 C 1362 912 1392 888 1392 848 L 1392 880 '
             f'C 1300 900 500 905 230 890 Z" fill="#000" fill-opacity="0.08"/>')
    top = mid_top + 4
    # Everything above the midsole is drawn in a group squashed toward the sole line,
    # which gives a lower, sleeker runner profile.
    s.append(f'<g transform="translate(0 {top}) scale(1 0.74) translate(0 {-top})">')
    # upper (mesh base)
    upper = (f'M 262 {top + 8} C 214 {top - 40} 236 {top - 104} 322 {top - 124} C 452 {top - 152} 560 {top - 196} 662 {top - 272} '
             f'C 724 {top - 320} 792 {top - 362} 882 {top - 372} L 1052 {top - 384 + collar} '
             f'C 1112 {top - 390 + collar} 1150 {top - 414 + collar} 1182 {top - 436 + collar} '
             f'C 1236 {top - 468 + collar} 1306 {top - 454 + collar} 1334 {top - 400 + collar} '
             f'C 1374 {top - 330} 1388 {top - 190} 1388 {top} L 300 {top + 14} Z')
    s.append(f'<path d="{upper}" fill="{c["upper"]}"/>')
    s.append(f'<path d="{upper}" fill="url(#mesh)"/>')
    # tongue
    s.append(f'<path d="M 1000 {top - 380 + collar} C 1010 {top - 440 + collar} 1060 {top - 452 + collar} 1090 {top - 420 + collar} '
             f'L 1100 {top - 392 + collar} Z" fill="{c["upper"]}" stroke="#000" stroke-opacity="0.12" stroke-width="3"/>')
    # toe cap (suede)
    toe = (f'M 262 {top + 8} C 214 {top - 40} 236 {top - 104} 322 {top - 124} C 402 {top - 142} 470 {top - 166} 524 {top - 194} '
           f'C 548 {top - 120} 552 {top - 50} 536 {top + 12} Z')
    s.append(f'<path d="{toe}" fill="{c["overlay"]}"/><path d="{toe}" fill="url(#suede)"/>')
    # lane-bar brand mark
    for dx, col in ((0, c["mark"]), (100, c["mark2"])):
        s.append(f'<polygon points="{760 + dx},{top - 4} {836 + dx},{top - 4} {1068 + dx},{top - 262} {992 + dx},{top - 262}" fill="{col}"/>')
    # eyestay (suede) with eyelets and laces
    eye = (f'M 640 {top - 250} C 720 {top - 318} 800 {top - 358} 900 {top - 366} L 1066 {top - 378 + collar} '
           f'L 1078 {top - 318 + collar} L 906 {top - 304} C 822 {top - 294} 744 {top - 250} 692 {top - 200} Z')
    s.append(f'<path d="{eye}" fill="{c["overlay"]}"/><path d="{eye}" fill="url(#suede)"/>')
    for i in range(6):
        t = i / 5
        x = 700 + t * 350
        y = (top - 236) - t * 126 + (collar * t)
        s.append(f'<circle cx="{x:.0f}" cy="{y:.0f}" r="8" fill="#000" fill-opacity="0.35"/>')
        s.append(f'<path d="M {x - 16:.0f} {y - 20:.0f} L {x + 22:.0f} {y + 6:.0f}" stroke="{c["lace"]}" stroke-width="9" stroke-linecap="round"/>')
    # heel counter (suede) + pull tab
    heel = (f'M 1388 {top} L 1176 {top + 4} C 1196 {top - 90} 1226 {top - 230} 1276 {top - 330 + collar} '
            f'C 1296 {top - 372 + collar} 1316 {top - 392 + collar} 1334 {top - 400 + collar} C 1374 {top - 330} 1388 {top - 190} 1388 {top} Z')
    s.append(f'<path d="{heel}" fill="{c["overlay"]}"/><path d="{heel}" fill="url(#suede)"/>')
    s.append(f'<rect x="1330" y="{top - 446 + collar}" width="26" height="70" rx="8" fill="{c["mark"]}" transform="rotate(14 1343 {top - 410 + collar})"/>')
    # collar padding
    s.append(f'<path d="M 1182 {top - 436 + collar} C 1236 {top - 468 + collar} 1306 {top - 454 + collar} 1334 {top - 400 + collar}" '
             f'fill="none" stroke="{c["collar"]}" stroke-width="16" stroke-linecap="round"/>')
    # stitching
    dash = 'fill="none" stroke="#fff" stroke-opacity="0.45" stroke-width="2.5" stroke-dasharray="9 8"'
    s.append(f'<path d="M 276 {top - 6} C 236 {top - 44} 252 {top - 96} 326 {top - 112} C 404 {top - 128} 466 {top - 150} 516 {top - 176}" {dash}/>')
    s.append(f'<path d="M 1192 {top - 6} C 1210 {top - 96} 1238 {top - 224} 1284 {top - 318 + collar}" {dash}/>')
    # soft light on top
    s.append(f'<path d="{upper}" fill="url(#light)"/>')
    s.append('</g>')
    defs = ('<linearGradient id="light" x1="0" y1="0" x2="0" y2="1">'
            '<stop offset="0" stop-color="#fff" stop-opacity="0.22"/><stop offset="0.6" stop-color="#fff" stop-opacity="0"/>'
            '<stop offset="1" stop-color="#000" stop-opacity="0.10"/></linearGradient>')
    return "\n".join(s), defs


def zoom(inner, scale, cx, cy):
    tx, ty = W / 2 - cx * scale, H / 2 - cy * scale
    return f'<g transform="translate({tx:.0f} {ty:.0f}) scale({scale})">{inner}</g>'


def back_view(c):
    """Heel-on view: a simple rear 3/4 shape so each shoe has a second angle."""
    return (f'<ellipse cx="800" cy="975" rx="330" ry="22" fill="#000" fill-opacity="0.28" filter="url(#soft)"/>'
            f'<path d="M 560 940 L 1040 940 C 1070 940 1080 910 1078 880 L 1070 820 L 530 820 L 522 880 C 520 910 530 940 560 940 Z" fill="{c["sole"]}"/>'
            f'<rect x="540" y="930" width="520" height="22" rx="10" fill="{c["outsole"]}"/>'
            f'<path d="M 540 820 C 520 640 560 420 640 330 C 700 270 900 270 960 330 C 1040 420 1080 640 1060 820 Z" fill="{c["upper"]}"/>'
            f'<path d="M 540 820 C 520 640 560 420 640 330 C 700 270 900 270 960 330 C 1040 420 1080 640 1060 820 Z" fill="url(#mesh)"/>'
            f'<path d="M 600 820 C 590 680 620 520 690 430 L 910 430 C 980 520 1010 680 1000 820 Z" fill="{c["overlay"]}"/>'
            f'<path d="M 600 820 C 590 680 620 520 690 430 L 910 430 C 980 520 1010 680 1000 820 Z" fill="url(#suede)"/>'
            f'<rect x="770" y="270" width="60" height="140" rx="14" fill="{c["mark"]}"/>'
            f'<path d="M 650 340 C 720 300 880 300 950 340" fill="none" stroke="{c["collar"]}" stroke-width="22" stroke-linecap="round"/>'
            f'<polygon points="700,800 740,800 820,600 780,600" fill="{c["mark"]}"/>'
            f'<polygon points="760,800 800,800 880,600 840,600" fill="{c["mark2"]}"/>')


# ------------------------------------------------------------------ palette

def cw(name, swatch, upper, overlay, mark, mark2, sole="#F4F1EA", sole_line=None, outsole="#B5452B", lace=None, collar=None):
    return dict(name=name, swatch=swatch, upper=upper, overlay=overlay, mark=mark, mark2=mark2, sole=sole,
                sole_line=sole_line or overlay, outsole=outsole, lace=lace or "#F7F5F0", collar=collar or overlay)


SHOES = [
    dict(handle="lt-77-relay", title="LT-77 Relay", model="LT-77", year=1977, profile="runner", price=6900,
         tags=["runner", "suede", "new"], fit="Standard", drop=10, weight=285, upper="Suede and nylon mesh",
         blurb="The one that started it. A suede-and-nylon trainer from our first catalogue, now on a softer EVA midsole.",
         colors=[cw("Cinder", "#B5452B", "#E9E2D3", "#B5452B", "#1D2A3A", "#E0A82E"),
                 cw("Navy", "#1D2A3A", "#D9DDE3", "#1D2A3A", "#E0A82E", "#B5452B", outsole="#1D2A3A"),
                 cw("Grey", "#9A9A9F", "#EDEDEF", "#8E8E93", "#1D1D1F", "#C2410C", outsole="#5F5F64")]),
    dict(handle="lt-81-cinder", title="LT-81 Cinder", model="LT-81", year=1981, profile="tempo", price=7400,
         tags=["runner", "night", "new"], fit="Standard", drop=8, weight=270, upper="Reflective ripstop",
         blurb="Built for the night shift. Reflective ripstop all over and a cushioned sole for long evening miles.",
         colors=[cw("Black", "#1D1D1F", "#2A2A2E", "#121214", "#C9CDD2", "#C2410C", sole="#2A2A2E", sole_line="#C2410C", outsole="#0E0E10", lace="#C9CDD2", collar="#121214"),
                 cw("Ink", "#26324A", "#334160", "#1C2538", "#F06A2B", "#E8E3D8", sole="#E8E3D8", outsole="#1C2538")]),
    dict(handle="lt-84-anchor", title="LT-84 Anchor", model="LT-84", year=1984, profile="runner", price=7900,
         tags=["runner", "wide", "suede"], fit="Wide", drop=10, weight=310, upper="Pigskin suede and mesh",
         blurb="Our widest last, brought back by request. Roomy in the toe, locked in at the heel.",
         colors=[cw("Grey", "#8E8E93", "#D6D6DA", "#7C7C82", "#1D2A3A", "#B5452B", outsole="#3A3A3E"),
                 cw("Sand", "#C8B48C", "#EEE5D2", "#B69C6C", "#5A3B23", "#1D2A3A", outsole="#5A3B23")]),
    dict(handle="lt-79-oval", title="LT-79 Oval", model="LT-79", year=1979, profile="court", price=6500,
         tags=["runner", "suede"], fit="Standard", drop=6, weight=295, upper="Full-grain suede",
         blurb="Low, flat and easy. An all-suede lap shoe that went from the track to the street in one summer.",
         colors=[cw("Sand", "#D4C29C", "#E6D9BC", "#2F5D46", "#2F5D46", "#E8E1CF", outsole="#7A5A32"),
                 cw("Cream", "#EFE6D2", "#F2EBDD", "#A3302A", "#A3302A", "#1D2A3A", outsole="#A3302A")]),
    dict(handle="lt-83-lap", title="LT-83 Lap", model="LT-83", year=1983, profile="runner", price=5900,
         tags=["runner"], fit="Narrow", drop=10, weight=260, upper="Nylon with suede overlays",
         blurb="Light and close-fitting, cut on the slim racing last. For people who like to feel the ground.",
         colors=[cw("Royal", "#2846A8", "#E9ECF5", "#2846A8", "#F2F2F2", "#E0A82E", outsole="#2846A8"),
                 cw("Forest", "#2F5D46", "#EEE9DA", "#2F5D46", "#E0A82E", "#F2EBDD", outsole="#7A5A32")]),
    dict(handle="lt-86-infield", title="LT-86 Infield", model="LT-86", year=1986, profile="court", price=5500,
         tags=["court"], fit="Standard", drop=4, weight=330, upper="Leather",
         blurb="The warm-up shoe from the infield. Smooth leather, a flat cupsole and nothing extra.",
         colors=[cw("White Green", "#2F7A4D", "#FAFAF7", "#F1F1EC", "#2F7A4D", "#2F7A4D", sole="#F7F5EE", sole_line="#2F7A4D", outsole="#C9B48A"),
                 cw("White Navy", "#1D2A3A", "#FAFAF7", "#F1F1EC", "#1D2A3A", "#B5452B", sole="#F7F5EE", sole_line="#1D2A3A", outsole="#C9B48A")]),
    dict(handle="lt-88-pacer", title="LT-88 Pacer", model="LT-88", year=1988, profile="trail", price=8400,
         tags=["runner", "trail"], fit="Standard", drop=8, weight=340, upper="Ripstop and suede",
         blurb="For the cross-country lap. A lugged outsole and a gusseted tongue that keeps grit out.",
         colors=[cw("Olive", "#6B6B3A", "#8A8A55", "#4E4E2A", "#F06A2B", "#E8E1CF", sole="#E8E1CF", outsole="#3A3A22"),
                 cw("Slate", "#4A5560", "#6A7680", "#38414A", "#C6F04A", "#E8E8E8", sole="#D9DCDF", outsole="#24292E")]),
    dict(handle="lt-75-spike-lo", title="LT-75 Spike Lo", model="LT-75", year=1975, profile="flat", price=4900, compare=6200,
         tags=["racer", "sale"], fit="Narrow", drop=4, weight=210, upper="Nylon",
         blurb="Our oldest racing flat, without the spikes. Thin, light and quick.",
         colors=[cw("Red", "#C0392B", "#F3EFE8", "#C0392B", "#C0392B", "#1D1D1F", outsole="#1D1D1F"),
                 cw("Yellow", "#E7B416", "#FFF6D8", "#1D1D1F", "#1D1D1F", "#E7B416", outsole="#1D1D1F")]),
    dict(handle="lt-90-tempo", title="LT-90 Tempo", model="LT-90", year=1990, profile="tempo", price=8900,
         tags=["runner", "new"], fit="Standard", drop=8, weight=275, upper="Engineered mesh",
         blurb="The last shoe from the archive and our most cushioned. A thick, bouncy midsole for daily miles.",
         colors=[cw("Silver", "#B7BCC2", "#DADDE1", "#9EA4AB", "#1D1D1F", "#C2410C", outsole="#5F6368"),
                 cw("Black Cinder", "#1D1D1F", "#2A2A2E", "#18181A", "#C2410C", "#F2EBDD", sole="#F2EBDD", outsole="#C2410C")]),
    dict(handle="lt-80-steeple", title="LT-80 Steeple", model="LT-80", year=1980, profile="runner", price=6800,
         tags=["runner", "suede"], fit="Wide", drop=10, weight=300, upper="Water-resistant suede",
         blurb="Made for the steeplechase water jump. Treated suede that shrugs off puddles.",
         colors=[cw("Maroon", "#6E2433", "#E9DFD3", "#6E2433", "#E0A82E", "#E9DFD3", outsole="#6E2433")]),
]

SIZES = ["6", "7", "8", "9", "10", "11", "12", "13"]


def socks(c):
    a, b = c
    return (f'<ellipse cx="800" cy="980" rx="420" ry="20" fill="#000" fill-opacity="0.22" filter="url(#soft)"/>'
            + "".join(
                f'<g transform="translate({x} 0) rotate({r} 800 600)">'
                f'<path d="M 720 260 L 880 260 L 880 720 C 880 800 900 860 980 880 C 1060 900 1080 960 1040 1000 '
                f'C 1000 1040 880 1030 780 960 C 720 920 720 860 720 800 Z" fill="{a}"/>'
                f'<rect x="720" y="260" width="160" height="60" fill="{b}"/>'
                f'<rect x="720" y="340" width="160" height="16" fill="{b}"/><rect x="720" y="372" width="160" height="16" fill="{b}"/>'
                f'<path d="M 940 880 C 1040 900 1080 960 1040 1000 C 1010 1030 950 1030 900 1010 Z" fill="{b}"/></g>'
                for x, r in ((-260, -6), (0, 0), (260, 6))))


def laces(color):
    loops = "".join(f'<ellipse cx="800" cy="600" rx="{260 - i * 18}" ry="{150 - i * 10}" fill="none" stroke="{color}" '
                    f'stroke-width="20" transform="rotate({i * 12} 800 600)"/>' for i in range(9))
    return (f'<ellipse cx="800" cy="900" rx="320" ry="18" fill="#000" fill-opacity="0.2" filter="url(#soft)"/>' + loops +
            f'<rect x="1020" y="700" width="70" height="20" rx="8" fill="#1D1D1F"/><rect x="480" y="470" width="70" height="20" rx="8" fill="#1D1D1F"/>')


def care_kit():
    return ('<ellipse cx="800" cy="960" rx="480" ry="22" fill="#000" fill-opacity="0.22" filter="url(#soft)"/>'
            '<rect x="380" y="520" width="520" height="420" rx="28" fill="#1D2A3A"/>'
            '<rect x="380" y="520" width="520" height="90" rx="28" fill="#2A3A50"/>'
            '<polygon points="520,860 560,860 640,700 600,700" fill="#C2410C"/><polygon points="580,860 620,860 700,700 660,700" fill="#E0A82E"/>'
            '<rect x="960" y="420" width="130" height="520" rx="30" fill="#F2EBDD"/><rect x="960" y="420" width="130" height="120" rx="30" fill="#C2410C"/>'
            '<rect x="1130" y="700" width="300" height="70" rx="18" fill="#8A5A32"/>'
            + "".join(f'<rect x="{1140 + i * 22}" y="770" width="10" height="70" rx="4" fill="#3A2A1E"/>' for i in range(13)))


def cap(color, band):
    return ('<ellipse cx="800" cy="900" rx="420" ry="22" fill="#000" fill-opacity="0.22" filter="url(#soft)"/>'
            f'<path d="M 470 760 C 470 520 620 380 800 380 C 980 380 1130 520 1130 760 Z" fill="{color}"/>'
            f'<path d="M 1080 760 C 1200 760 1330 790 1360 840 C 1250 860 1120 850 1040 820 Z" fill="{color}"/>'
            f'<rect x="470" y="730" width="660" height="40" fill="{band}"/>'
            f'<polygon points="700,680 740,680 820,500 780,500" fill="{band}"/><polygon points="760,680 800,680 880,500 840,500" fill="#F2EBDD"/>'
            '<circle cx="800" cy="384" r="16" fill="#000" fill-opacity="0.3"/>')


catalog = {"shoes": [], "accessories": []}

for s in SHOES:
    entry = {k: v for k, v in s.items() if k != "colors"}
    entry["colorways"] = []
    for c in s["colors"]:
        slug = f'{s["handle"]}-{c["name"].lower().replace(" ", "-")}'
        body, defs = shoe(c, s["profile"])
        doc(f"{slug}-side", body, defs)
        doc(f"{slug}-detail", zoom(body, 2.2, 820, 700), defs)
        doc(f"{slug}-back", back_view(c))
        entry["colorways"].append({"name": c["name"], "swatch": c["swatch"],
                                   "images": [f"{slug}-side", f"{slug}-detail", f"{slug}-back"]})
    entry["sizes"] = SIZES
    catalog["shoes"].append(entry)

doc("lane-socks-bone", socks(("#F2EBDD", "#B5452B")))
doc("lane-socks-navy", socks(("#1D2A3A", "#E0A82E")))
doc("flat-laces-cinder", laces("#B5452B"))
doc("flat-laces-navy", laces("#1D2A3A"))
doc("flat-laces-bone", laces("#E8E1CF"))
doc("suede-care-kit", care_kit())
doc("track-cap-navy", cap("#1D2A3A", "#C2410C"))
doc("track-cap-cinder", cap("#B5452B", "#1D2A3A"))

catalog["accessories"] = [
    dict(handle="lane-socks-3-pack", title="Lane Socks (3-pack)", price=650, tags=["socks", "new"],
         blurb="Cushioned under the heel and toe, thin everywhere else. Three pairs in one colour.",
         options={"Color": [("Bone", "#F2EBDD", "lane-socks-bone"), ("Navy", "#1D2A3A", "lane-socks-navy")],
                  "Size": ["S", "M", "L"]}),
    dict(handle="flat-laces", title="Flat Laces", price=250, tags=["laces"],
         blurb="Waxed cotton flat laces, 120 cm. Fits every Lowtrack runner.",
         options={"Color": [("Cinder", "#B5452B", "flat-laces-cinder"), ("Navy", "#1D2A3A", "flat-laces-navy"),
                            ("Bone", "#E8E1CF", "flat-laces-bone")]}),
    dict(handle="suede-care-kit", title="Suede Care Kit", price=890, tags=["care"],
         blurb="Water-repellent spray, a suede eraser and a brass-bristle brush in one box.",
         options={"Color": [("Default", "#1D2A3A", "suede-care-kit")]}),
    dict(handle="track-cap", title="Track Cap", price=1200, tags=["cap", "new"],
         blurb="Six-panel cotton cap with the lane-bar mark. One size, adjustable.",
         options={"Color": [("Navy", "#1D2A3A", "track-cap-navy"), ("Cinder", "#B5452B", "track-cap-cinder")]}),
]

json.dump(catalog, open("catalog.json", "w", encoding="utf-8"), indent=1)
print(len(os.listdir("svg")), "svgs")
