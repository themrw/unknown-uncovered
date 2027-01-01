#!/usr/bin/env python3
"""Vertical STORY Shorts (1080x1920): one big fact told as a documentary, NOT a ranking.

Use this for "how / why / what happened" topics. Use uu_render.py's rank/roll scenes only for real comparisons.
usage: uu_story.py spec.json still t1,t2 | full        (spec "format": "story"; header = the one big fact, shown all along)

Scene types:
  photo   {img*, kicker, big, lines[]}                 full-bleed Ken Burns photo, caption block low-centre, auto credit
  counter {from*, to*, y0, y1, label, chip}           big number ticking down/up with the years, shrinking bar
  bulb    {kicker, big, lines[]}                      a bomb outline morphing into a glowing light bulb
  iceberg {kicker, top_label, top_value, bottom_label, bottom_sub, reveal_at}   announced tip vs hidden mass
  satellite {status: detected|blind, reveal_at, label, night, hud, kicker, big, lines}   spy-satellite sweep over a target
  map     {pin:[lat,lon], pin_label, pin_sub, zoom, zoom_at, labels:[[text,lat,lon]], kicker, big, lines}   India map zoom to a pin
  dossier {file, ref, rows:[[key,val]], stamp, stamp_at, img}   classified file, typed rows, stamp slam
  blast   {date, time, blast_at, hud, kicker, big, lines}       seismograph + night desert shock + dust plume
  booklet {cover, cover_sub, scale, y, stamp, stamp_at, open_at, pages, pages_at, dims_at}   animated passport/booklet
  timeline {kicker, events:[[year, label, note, at?]]}   vertical milestones, last one in red
  borders {lock_at, follow_at, lines}   Europe 1913 free travel -> 1914 routes lock (no internal borders drawn)
  fingerprint {seed, scan_at, match_at, left_label, right_label, stamp}   evidence print scanned, record search flickers, MATCH
  drawers {kicker, whorls:[finger numbers], finger_at, formula_at, drawer_at, lines}   Henry/Haque-Bose primary classification -> 1 of 1,024 drawers
  spread  {origin:[name,lat,lon], year0, routes:[[name,lat,lon,at,from?,year?]]}   arcs across a world map (land only, no borders)
  scanpay {kicker, number, label, lines, pay_at, count_at}   phone scans a QR, ₹10 PAID ripple, big monthly count
  keys    {keys:[[label,sub]...3], key_at[3], kicker, lines}   padlock with 3 keyholes; 3rd key a red "?"
  pricefall {p0, p1, plabel, u0, u1, ulabel, drop_at, use_at, kicker, lines}   price bar collapses, usage bar shoots up
  qrshops {qr_at, count_at, kicker, big, lines}   grid of stalls, QR stickers pop outward, merchant count chip
  network {banks[5], apps[5], hub, link_at, kicker, lines}   banks <-> UPI switch <-> apps with flowing dots
  share   {bars:[[label, pct]], hl, chip, bars_at, hl_at, chip_at, kicker, lines}   market share bars, highlighted row
  outro   (uu_render's vertical outro: lines + subscribe card; "card": "youtube" for short edits)
Images are repo-relative ($UU_REPO); spec["credits_from"] may be one path or a list of credits.json files.
"""
import json, math, os
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageChops
import uu_render as R
from uu_render import (W, H, T, F, WHITE, MUTED, clamp, ease, ease_io, back, prog, text_a, rect_a, paste_a, typed,
                       fit_font, chrome, big_number, GLOBE)

REPO = os.environ.get("UU_REPO", "/home/claude/unknown-uncovered")
CREDITS = {}
cf = R.SPEC.get("credits_from") or []
for p in ([cf] if isinstance(cf, str) else cf):
    if os.path.exists(os.path.join(REPO, p)):
        d = json.load(open(os.path.join(REPO, p)))
        CREDITS.update({os.path.join(os.path.dirname(p), k): v for k, v in d.items()})

_img = {}
def load(path):
    if path in _img: return _img[path]
    full = os.path.join(REPO, path)
    im = Image.open(full).convert("RGB") if os.path.exists(full) else Image.new("RGB", (W, H), (20, 24, 20))
    s = max(W * 1.2 / im.width, H * 1.2 / im.height)
    im = im.resize((int(im.width * s), int(im.height * s)), Image.LANCZOS)
    _img[path] = im; return im

def kenburns(img, path, t, D, k):
    src = load(path); p = ease_io(t / max(D, 0.1))
    z = 1.0 + 0.14 * (p if k % 2 == 0 else 1 - p)
    cw, ch = W * 1.16 / z, H * 1.16 / z
    dx = (src.width - cw) * (0.5 + 0.3 * math.sin(k * 1.9) * (p - 0.5))
    dy = (src.height - ch) * (0.5 + 0.2 * math.cos(k * 1.1) * (p - 0.5))
    fr = src.crop((int(dx), int(dy), int(dx + cw), int(dy + ch))).resize((W, H), Image.BILINEAR).convert("RGBA")
    img.paste(fr, (0, 0))

_shade = None
def shade(img):
    global _shade
    if _shade is None:
        y = np.linspace(0, 1, H)
        a = np.clip((y - 0.42) / 0.5, 0, 1) ** 1.1 * 0.92 + np.clip((0.16 - y) / 0.16, 0, 1) * 0.55
        lay = np.zeros((H, W, 4), np.uint8); lay[..., 3] = (np.tile(a[:, None], (1, W)) * 255).astype(np.uint8)
        _shade = Image.fromarray(lay, "RGBA")
    img.alpha_composite(_shade)

def credit(img, path, a=1.0):
    c = CREDITS.get(path)
    if not c: return
    who = (c.get("artist") or c.get("credit") or "Wikimedia Commons")[:48]
    text_a(img, (W / 2, 1640), f"Image: {who} · {c.get('license', '')} · Wikimedia Commons", F("inter", 19, "Medium"),
           (210, 210, 205), 0.8 * a, "mm", shadow=3)

def rise_line(img, ln, cx, cy, f, t, col=(238, 236, 228)):
    """Words rise 26 px and fade in one after another, centred on (cx, cy)."""
    if t <= 0: return
    words = ln.split(" "); d = ImageDraw.Draw(img); sp = d.textlength(" ", font=f)
    ws = [d.textlength(w, font=f) for w in words]; x = cx - (sum(ws) + sp * (len(words) - 1)) / 2
    for j, w in enumerate(words):
        a = ease(clamp((t - j * 0.07) / 0.35))
        if a > 0: text_a(img, (x, cy + 26 * (1 - a)), w, f, col, a, "lm", shadow=8)
        x += ws[j] + sp

def caption(img, sc, t, D, y0=1110):
    text_a(img, (W / 2, y0), typed(sc.get("kicker", ""), prog(t, 0.2, 0.6)), F("mono", 32), T["accent"], 1, "mm", shadow=4)
    if sc.get("big"):
        g = back(clamp((t - 0.5) / 0.5)); s = sc["big"]
        f = fit_font("anton", int(230 * (0.85 + 0.15 * clamp(g, 0, 1.2))), s, W - 120)
        text_a(img, (W / 2, y0 + 170), s, f, (250, 250, 246) if (R.LIGHT and sc.get("type") == "photo") else WHITE, clamp((t - 0.5) / 0.25), "mm", shadow=12)
    ly = y0 + (330 if sc.get("big") else 110)
    for i, ln in enumerate(sc.get("lines", [])):
        st = 1.0 + i * 0.7
        if R.LOOK == "cinematic":
            rise_line(img, ln, W / 2, ly + i * 70, fit_font("disp", 54, ln, W - 120, "Bold"), t - st)
        else:
            text_a(img, (W / 2, ly + i * 70), typed(ln, prog(t, st, 0.7)), fit_font("disp", 54, ln, W - 120, "Bold"),
                   R.MUTED if (R.LIGHT and sc.get("type") != "photo") else (238, 236, 228), 1, "mm", shadow=8)

def sc_photo(img, sc, t, D, tg, k):
    kenburns(img, sc["img"], t, D, k)
    img.alpha_composite(Image.new("RGBA", (W, H), (0, 0, 0, int(255 * sc.get("dark", 0.22)))))
    shade(img)
    caption(img, sc, t + sc.get("cap_lead", 0.0), D, sc.get("cap_y", 1110))
    credit(img, sc["img"], clamp(t / 0.6))
    chrome(img, tg)

def sc_counter(img, sc, t, D, tg, k):
    g = GLOBE.render(30, 40 + tg * 4, dim_others=0.3)
    paste_a(img, g, (W / 2 - g.width / 2, 520 - g.height / 2), 0.4)
    p = prog(t, 0.8, max(2.0, D * 0.6))
    y0s, y1s = str(sc.get("y0", "")), str(sc.get("y1", ""))   # no fake in-between years: only the real data points
    y = y0s if p <= 0.0 else (y1s if p > 0.98 else f"{y0s} → {y1s}")
    v = sc["to"] if p > 0.98 else int(round(sc["from"] + (sc["to"] - sc["from"]) * p))
    a = clamp(t / 0.4)
    text_a(img, (W / 2, 820), y, F("anton", 120) if "→" not in y else F("disp", 90, "Black"), T["accent"], a, "mm", shadow=8)
    text_a(img, (W / 2, 1010), f"{v:,}", F("anton", 250), WHITE, a, "mm", shadow=14)
    text_a(img, (W / 2, 1180), sc.get("label", ""), fit_font("disp", 50, sc.get("label", ""), W - 140, "Black"), MUTED, a, "mm")
    bw = (W - 200) * (v / max(sc["from"], sc["to"]))
    rect_a(img, (100, 1260, W - 100, 1300), (40, 40, 40), 0.9 * a, 20)
    rect_a(img, (100, 1260, 100 + bw, 1300), T["alert"] if p > 0.5 else T["accent"], a, 20)
    if sc.get("chip") and p > 0.98:
        ca = clamp((t - 0.8 - max(2.0, D * 0.6)) / 0.3)
        f = F("anton", 90); s = sc["chip"]; w = ImageDraw.Draw(img).textlength(s, font=f)
        rect_a(img, (W / 2 - w / 2 - 36, 1350, W / 2 + w / 2 + 36, 1480), T["alert"], ca, 24)
        text_a(img, (W / 2, 1415), s, f, WHITE, ca, "mm")
    chrome(img, tg, a)

def _bomb(d, cx, cy, s, col):
    d.rounded_rectangle([cx - 90 * s, cy - 220 * s, cx + 90 * s, cy + 160 * s], radius=int(90 * s), outline=col, width=int(12 * s))
    for sx in (-1, 1):
        d.polygon([(cx + sx * 60 * s, cy + 140 * s), (cx + sx * 150 * s, cy + 280 * s), (cx + sx * 40 * s, cy + 250 * s)], outline=col, width=int(10 * s))
    d.line([cx, cy + 160 * s, cx, cy + 270 * s], fill=col, width=int(10 * s))

def _bulb(d, cx, cy, s, col):
    d.ellipse([cx - 150 * s, cy - 260 * s, cx + 150 * s, cy + 40 * s], outline=col, width=int(12 * s))
    d.line([cx - 70 * s, cy + 30 * s, cx - 70 * s, cy + 130 * s], fill=col, width=int(12 * s))
    d.line([cx + 70 * s, cy + 30 * s, cx + 70 * s, cy + 130 * s], fill=col, width=int(12 * s))
    for i in range(3):
        yy = cy + (140 + i * 34) * s
        d.line([cx - 75 * s, yy, cx + 75 * s, yy], fill=col, width=int(12 * s))
    d.line([cx - 40 * s, cy - 40 * s, cx - 15 * s, cy - 120 * s, cx + 15 * s, cy - 40 * s, cx + 40 * s, cy - 120 * s], fill=col, width=int(8 * s))

def sc_bulb(img, sc, t, D, tg, k):
    cx, cy = W / 2, 640
    m = ease_io(clamp((t - 1.0) / 1.6))
    if m > 0.3:
        glow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        ImageDraw.Draw(glow).ellipse([cx - 330, cy - 470, cx + 330, cy + 190], fill=(255, 214, 90, int(170 * (m - 0.3) / 0.7)))
        img.alpha_composite(glow.filter(ImageFilter.GaussianBlur(70)))
    lay_a = Image.new("RGBA", (W, H), (0, 0, 0, 0)); _bomb(ImageDraw.Draw(lay_a), cx, cy - 40, 1.25, T["alert"] + (255,))
    lay_b = Image.new("RGBA", (W, H), (0, 0, 0, 0)); _bulb(ImageDraw.Draw(lay_b), cx, cy + 40, 1.25, (255, 222, 120, 255))
    paste_a(img, lay_a, (0, 0), (1 - m) * clamp(t / 0.4)); paste_a(img, lay_b, (0, 0), m)
    if 0.05 < m < 0.95:
        r = np.random.default_rng(int(tg * 100))
        dd = ImageDraw.Draw(img)
        for _ in range(40):
            a = r.uniform(0, 6.28); rr = r.uniform(100, 380) * m
            dd.ellipse([cx + rr * math.cos(a) - 4, cy + rr * math.sin(a) - 4, cx + rr * math.cos(a) + 4, cy + rr * math.sin(a) + 4], fill=(255, 230, 150, 220))
    caption(img, sc, t, D, 1130)
    chrome(img, tg)

def sc_iceberg(img, sc, t, D, tg, k):
    """Iceberg: the announced number is the tip above water; the silent part below is big and uncounted."""
    wl = 880                                                         # water line
    a = clamp(t / 0.4); d = ImageDraw.Draw(img)
    text_a(img, (W / 2, 330), typed(sc.get("kicker", ""), prog(t, 0.1, 0.6)), F("mono", 34), T["accent"], 1, "mm", shadow=4)
    # water
    sea = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ImageDraw.Draw(sea).rectangle([0, wl, W, 1760], fill=(14, 40, 78, int(150 * a)))
    img.alpha_composite(sea)
    for x in range(0, W, 6):
        y = wl + 6 * math.sin(x / 60 + tg * 2.4)
        d.ellipse([x - 2, y - 2, x + 2, y + 2], fill=T["accent"] + (int(200 * a),))
    # tip
    pt = prog(t, 0.3, 0.8); dy = (1 - pt) * 160
    tip = [(W / 2 - 170, wl), (W / 2 - 60, wl - 230 + dy), (W / 2 + 10, wl - 180 + dy), (W / 2 + 90, wl - 300 + dy), (W / 2 + 190, wl)]
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ImageDraw.Draw(lay).polygon(tip, fill=(232, 240, 250, 255))
    paste_a(img, lay, (0, 0), pt)
    text_a(img, (W / 2, wl - 420), sc.get("top_label", "ANNOUNCED"), F("disp", 46, "Black"), WHITE, pt, "mm", shadow=8)
    text_a(img, (W / 2, wl - 350), sc.get("top_value", ""), F("anton", 64), T["accent"], pt, "mm", shadow=8)
    # the hidden mass
    pb = prog(t, sc.get("reveal_at", 2.2), 1.2)
    if pb > 0:
        body = [(W / 2 - 170, wl), (W / 2 - 420, wl + 300), (W / 2 - 380, wl + 640), (W / 2 - 80, wl + 820), (W / 2 + 300, wl + 700),
                (W / 2 + 440, wl + 360), (W / 2 + 190, wl)]
        lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ImageDraw.Draw(lay).polygon(body, fill=(120, 170, 220, 120), outline=(190, 220, 255, 220))
        paste_a(img, lay, (0, (1 - pb) * -120), pb)
        text_a(img, (W / 2, wl + 330), "?", F("anton", 300), T["alert"], pb, "mm", shadow=12)
        text_a(img, (W / 2, wl + 560), sc.get("bottom_label", "SILENT LAYOFFS"), F("disp", 58, "Black"), WHITE, pb, "mm", shadow=8)
        text_a(img, (W / 2, wl + 630), sc.get("bottom_sub", "never announced · never counted"), F("inter", 36, "SemiBold"), T["accent2"], pb, "mm", shadow=6)
    for i in range(14):                                              # rising bubbles
        bx = (i * 173 + 90) % W; by = 1740 - ((tg * 90 + i * 113) % 840)
        d.ellipse([bx - 5, by - 5, bx + 5, by + 5], outline=T["accent"] + (120,), width=2)
    chrome(img, tg, a)

# ------------------------------------------------------------------ premium scenes (reel 010)
def hud_text(img, xy, s, size=26, col=None, a=1.0, anchor="la"):
    text_a(img, xy, s, F("mono", size), col or T["accent"], a, anchor, shadow=3)

def brackets(d, box, col, L=34, w=4):
    x0, y0, x1, y1 = box
    for (x, y, dx, dy) in ((x0, y0, 1, 1), (x1, y0, -1, 1), (x0, y1, 1, -1), (x1, y1, -1, -1)):
        d.line([x, y, x + dx * L, y], fill=col, width=w); d.line([x, y, x, y + dy * L], fill=col, width=w)

def draw_sat(d, cx, cy, s, body=(214, 170, 90), panel=(70, 96, 140)):
    d.rectangle([cx - 34 * s, cy - 46 * s, cx + 34 * s, cy + 46 * s], fill=body + (255,), outline=(255, 230, 170, 255), width=max(2, int(3 * s)))
    for sx in (-1, 1):
        x0, x1 = cx + sx * 50 * s, cx + sx * 190 * s
        d.rectangle([min(x0, x1), cy - 30 * s, max(x0, x1), cy + 30 * s], fill=panel + (255,), outline=(170, 200, 240, 255), width=max(2, int(2 * s)))
        for j in range(1, 6):
            xx = x0 + (x1 - x0) * j / 6; d.line([xx, cy - 30 * s, xx, cy + 30 * s], fill=(130, 160, 210, 255), width=1)
        d.line([cx + sx * 34 * s, cy, x0, cy], fill=(200, 200, 200, 255), width=max(2, int(3 * s)))
    d.ellipse([cx - 22 * s, cy + 40 * s, cx + 22 * s, cy + 66 * s], outline=(240, 240, 240, 255), width=max(2, int(3 * s)))

def desert_ground(img, y_top, tg, a=1.0, night=0.0):
    """Layered dune silhouettes from y_top down, with a faint grid (satellite view)."""
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    base = T["land"]
    for j in range(4):
        yb = y_top + j * 70; amp = 26 - j * 4
        pts = [(x, yb + amp * math.sin(x / (170 + j * 40) + j * 1.7 + tg * 0.05)) for x in range(0, W + 20, 20)]
        c = tuple(int(v * (0.75 + 0.18 * j) * (1 - 0.55 * night)) for v in base)
        d.polygon(pts + [(W, H), (0, H)], fill=c + (int(255 * a),))
    for x in range(0, W, 90): d.line([x, y_top + 40, x, H], fill=T["land_edge"] + (int(28 * a),), width=1)
    for y in range(int(y_top) + 40, H, 90): d.line([0, y, W, y], fill=T["land_edge"] + (int(28 * a),), width=1)
    img.alpha_composite(lay)

def sc_satellite(img, sc, t, D, tg, k):
    """A spy satellite crosses the sky and sweeps its scan beam over the target. status: detected | blind."""
    a = clamp(t / 0.4); night = sc.get("night", 0.0)
    if night:
        img.alpha_composite(Image.new("RGBA", (W, H), (4, 6, 20, int(150 * night))))
        dd = ImageDraw.Draw(img); r = np.random.default_rng(7)
        for _ in range(140):
            x, y = r.uniform(0, W), r.uniform(150, 900); tw = 0.5 + 0.5 * math.sin(tg * 3 + x)
            dd.ellipse([x - 1.5, y - 1.5, x + 1.5, y + 1.5], fill=(255, 255, 240, int(200 * tw)))
        dd.ellipse([840, 230, 940, 330], fill=(250, 244, 220, 255)); dd.ellipse([870, 220, 960, 320], fill=(9, 10, 26, 255))
    desert_ground(img, 900, tg, a, night)
    tx, ty = W / 2, 980                                              # target on the ground
    sx = -260 + (W + 520) * clamp(t / max(D, 0.1))                   # satellite crosses the frame
    sy = 420 + 40 * math.sin(t * 0.8)
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    sweep = 0.5 + 0.5 * math.sin(tg * 2.2)
    beam_a = int(90 * a * (0.6 + 0.4 * sweep))
    bw = 150 + 60 * sweep
    d.polygon([(sx, sy + 40), (tx - bw, ty + 30), (tx + bw, ty + 30)], fill=T["accent"] + (beam_a // 2,))
    d.line([sx, sy + 40, tx - bw, ty + 30], fill=T["accent"] + (beam_a,), width=2); d.line([sx, sy + 40, tx + bw, ty + 30], fill=T["accent"] + (beam_a,), width=2)
    sl = ty - 90 + (tg * 160) % 180                                  # scan line over the target box
    d.line([tx - 190, sl, tx + 190, sl], fill=T["accent"] + (160,), width=3)
    lay = lay.filter(ImageFilter.GaussianBlur(1.2)); img.alpha_composite(lay)
    d = ImageDraw.Draw(img)
    draw_sat(d, sx, sy, 1.15)
    rev = prog(t, sc.get("reveal_at", 2.0), 0.4)
    det = sc.get("status") == "detected"
    col = (T["alert"] if det else (90, 230, 140)) if rev > 0 else T["accent"]
    brackets(d, (tx - 200, ty - 100, tx + 200, ty + 100), col + (255,), 40, 5)
    if det and rev > 0:
        for i in range(5):
            bx = tx - 120 + (i * 61) % 240; by = ty - 50 + (i * 37) % 100
            d.rectangle([bx - 14, by - 10, bx + 14, by + 10], outline=T["alert"] + (int(255 * rev),), width=3)
    hud_text(img, (60, 340), sc.get("hud", "SAT-PASS  //  TARGET: POKHRAN  27.09°N 71.75°E"), 24, a=a)
    hud_text(img, (60, 376), f"T+{tg:06.2f}s   ORBIT 400 KM   RES 0.3 M", 22, MUTED, a)
    if rev > 0:
        lab = sc.get("label", "ACTIVITY DETECTED" if det else "NO ACTIVITY FOUND")
        f = F("anton", 64); w = ImageDraw.Draw(img).textlength(lab, font=f)
        blink = 1.0 if (not det or int(tg * 3) % 2 == 0) else 0.65
        rect_a(img, (tx - w / 2 - 30, ty - 190, tx + w / 2 + 30, ty - 110), col, 0.92 * rev * blink, 10)
        text_a(img, (tx, ty - 150), lab, f, (12, 12, 12), rev, "mm")
    caption(img, sc, t, D)
    chrome(img, tg, a)

def _proj(lat, lon, c_lat, c_lon, s, cx, cy):
    return cx + (lon - c_lon) * s * math.cos(math.radians(c_lat)), cy - (lat - c_lat) * s

def sc_map(img, sc, t, D, tg, k):
    """India outline draws itself, then the camera zooms into the pin (Pokhran)."""
    a = clamp(t / 0.4)
    lat1, lon1 = sc.get("pin", [27.09, 71.75])
    z = ease_io(prog(t, sc.get("zoom_at", 1.6), 1.8))
    c_lat = 22.5 + (lat1 - 22.5) * z; c_lon = 80.0 + (lon1 - 80.0) * z
    sc0, sc1 = 30.0, 30.0 * sc.get("zoom", 3.2); s_ = sc0 * (sc1 / sc0) ** z
    cx, cy = W / 2, 640
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    draw_p = clamp(t / 1.4)
    for iso, rings in R.COUNTRIES:
        for ring in rings:
            lons, lats = np.degrees(ring[:, 0]), np.degrees(ring[:, 1])
            if lons.max() < 55 or lons.min() > 100 or lats.max() < 0 or lats.min() > 40: continue
            pts = [_proj(la, lo, c_lat, c_lon, s_, cx, cy) for lo, la in zip(lons, lats)]
            if iso == "IN":
                d.polygon(pts, fill=(96, 68, 38, int(230 * a)))
                n = max(2, int(len(pts) * draw_p)); d.line(pts[:n], fill=T["accent"] + (255,), width=4)
            else:
                d.polygon(pts, fill=(48, 44, 60, int(210 * a)), outline=T["land_edge"] + (int(120 * a),))
    img.alpha_composite(lay)
    px, py = _proj(lat1, lon1, c_lat, c_lon, s_, cx, cy)
    pa = prog(t, sc.get("zoom_at", 1.6) + 1.2, 0.4)
    if pa > 0:
        d = ImageDraw.Draw(img)
        for j in range(3):
            rr = 20 + ((tg * 70 + j * 40) % 120)
            d.ellipse([px - rr, py - rr, px + rr, py + rr], outline=T["alert"] + (int(220 * pa * (1 - rr / 140)),), width=4)
        d.ellipse([px - 14, py - 14, px + 14, py + 14], fill=T["alert"] + (255,), outline=(255, 255, 255, 255), width=3)
        text_a(img, (px + 40, py - 30), sc.get("pin_label", "POKHRAN"), F("anton", 76), WHITE, pa, "lm", shadow=10)
        text_a(img, (px + 42, py + 30), sc.get("pin_sub", "Jaisalmer · Rajasthan"), F("inter", 32, "SemiBold"), T["accent2"], pa, "lm", shadow=6)
    for lab, la, lo in sc.get("labels", []):
        lx, ly = _proj(la, lo, c_lat, c_lon, s_, cx, cy)
        if 60 < lx < W - 60 and 300 < ly < 1000: text_a(img, (lx, ly), lab, F("mono", 24), MUTED, a * (1 - z * 0.5) * (1 - pa), "mm")
    caption(img, sc, t, D)
    chrome(img, tg, a)

_paper = None
def paper(w, h):
    global _paper
    if _paper is None or _paper.size != (w, h):
        r = np.random.default_rng(3); n = r.normal(0, 9, (h, w))
        base = np.array([232, 220, 194], np.float32)[None, None, :] + n[..., None]
        yy, xx = np.mgrid[0:h, 0:w]; edge = np.clip(np.minimum.reduce([xx, yy, w - xx, h - yy]) / 60, 0, 1)
        base *= (0.82 + 0.18 * edge)[..., None]
        _paper = Image.fromarray(np.clip(base, 0, 255).astype(np.uint8), "RGB").convert("RGBA")
    return _paper.copy()

def draw_dossier(img, sc, t, x0=None, y0=300):
    """The file card (880x700) with typed rows and a stamp; x0=None centres it. Returns the fade-in alpha."""
    a = ease(clamp(t / 0.5)); pw, ph = 880, 700
    card = paper(pw, ph); d = ImageDraw.Draw(card)
    d.rectangle([0, 0, pw, 70], fill=(196, 170, 120, 255)); d.text((30, 18), sc.get("file", "FILE"), font=F("mono", 30), fill=(40, 30, 20))
    d.text((pw - 30, 18), sc.get("ref", "REF/PKN"), font=F("mono", 24), fill=(60, 45, 30), anchor="ra")
    y = 110
    for i, (key, val) in enumerate(sc.get("rows", [])):
        p = prog(t, 0.5 + i * 0.55, 0.5)
        d.text((40, y), key, font=F("mono", 26), fill=(110, 90, 70))
        d.text((300, y), typed(val, p), font=fit_font("mono", 34, val, pw - 340), fill=(25, 22, 18)); y += 72
        d.line([40, y - 14, pw - 40, y - 14], fill=(190, 175, 150), width=1)
    if sc.get("img"):
        ph_im = load(sc["img"]).copy(); ph_im.thumbnail((260, 200)); fr = Image.new("RGBA", (ph_im.width + 20, ph_im.height + 20), (250, 248, 240, 255))
        fr.paste(ph_im.convert("RGBA"), (10, 10)); fr = fr.rotate(4, expand=True, resample=Image.BICUBIC)
        card.alpha_composite(fr, (pw - fr.width - 30, ph - fr.height - 30))
    st_at = sc.get("stamp_at", 0.5 + len(sc.get("rows", [])) * 0.55 + 0.4)
    sp = clamp((t - st_at) / 0.18)
    if sp > 0:
        lab = sc.get("stamp", "TOP SECRET"); f = F("anton", 92); tw = d.textlength(lab, font=f)
        st = Image.new("RGBA", (int(tw) + 70, 150), (0, 0, 0, 0)); sd = ImageDraw.Draw(st)
        sd.rounded_rectangle([6, 6, st.width - 6, 144], 12, outline=(200, 30, 30, 235), width=8)
        sd.text((st.width / 2, 76), lab, font=f, fill=(200, 30, 30, 235), anchor="mm")
        sc_ = 2.2 - 1.2 * ease(sp); st = st.resize((int(st.width * sc_), int(st.height * sc_)), Image.LANCZOS).rotate(-12, expand=True, resample=Image.BICUBIC)
        card.alpha_composite(st, (int(pw / 2 - st.width / 2 - 40), int(ph * 0.62 - st.height / 2)))
    shake = 10 * max(0, 1 - (t - st_at) / 0.25) if t > st_at else 0
    card = card.rotate(-2.5 + 2.5 * (1 - a), expand=True, resample=Image.BICUBIC)
    sh = Image.new("RGBA", card.size, (0, 0, 0, 0)); sh.putalpha(card.getchannel("A").point(lambda v: v // 2))
    xc = (W / 2 - card.width / 2) if x0 is None else x0
    x = xc + (1 - a) * 300 + shake * math.sin(t * 90); y = y0 + shake * math.cos(t * 80)
    img.alpha_composite(sh.filter(ImageFilter.GaussianBlur(18)), (int(x + 16), int(y + 24)))
    paste_a(img, card, (x, y), a)
    return a

def sc_dossier(img, sc, t, D, tg, k):
    """A classified file slides in, lines are typed, then a red stamp slams down."""
    a = draw_dossier(img, sc, t)
    caption(img, sc, t, D, 1180)
    if sc.get("img"): credit(img, sc["img"], a)
    chrome(img, tg, a)

def sc_blast(img, sc, t, D, tg, k):
    """Night desert, a seismograph trace; at blast_at the ground jumps: flash, shock ring, dust plume."""
    a = clamp(t / 0.4); bt = sc.get("blast_at", 1.6); after = t - bt
    shake = 14 * max(0, 1 - after / 0.6) if after > 0 else 0
    img.alpha_composite(Image.new("RGBA", (W, H), (4, 6, 20, 140)))
    dd = ImageDraw.Draw(img); r = np.random.default_rng(11)
    for _ in range(120):
        x, y = r.uniform(0, W), r.uniform(560, 860); dd.ellipse([x - 1.4, y - 1.4, x + 1.4, y + 1.4], fill=(255, 250, 230, 170))
    hy = 980 + shake * math.sin(t * 70)
    if after > 0:   # glow, rising dust column with a spreading cap, ground shock ring
        lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
        pr = ease(clamp(after / 2.2)); fade = 1 - 0.5 * clamp((after - 2.2) / 3)
        gl = 1 - clamp(after / 1.5)
        d.ellipse([W / 2 - 420, hy - 160, W / 2 + 420, hy + 120], fill=(255, 150, 60, int(170 * gl)))
        top = hy - 40 - 360 * pr
        for j in range(14):
            yy = hy - 20 - (hy - 20 - top) * j / 13; rr = 46 + 18 * math.sin(j * 1.3 + tg * 2) + 10 * j * pr
            d.ellipse([W / 2 - rr, yy - rr * 0.8, W / 2 + rr, yy + rr * 0.8], fill=(214, 160, 104, int(150 * fade)))
        cw = 90 + 230 * pr
        for j in range(5):
            ox = (j - 2) * cw * 0.42; d.ellipse([W / 2 + ox - cw * 0.55, top - cw * 0.35, W / 2 + ox + cw * 0.55, top + cw * 0.3], fill=(226, 176, 120, int(140 * fade)))
        rw = 80 + 900 * clamp(after / 1.2)
        d.ellipse([W / 2 - rw, hy - rw * 0.08, W / 2 + rw, hy + rw * 0.08], outline=T["accent"] + (int(230 * (1 - clamp(after / 1.2))),), width=8)
        img.alpha_composite(lay.filter(ImageFilter.GaussianBlur(10)))
    desert_ground(img, hy, tg, a, 0.7)
    # seismograph panel
    px0, py0, px1, py1 = 70, 300, W - 70, 520
    rect_a(img, (px0, py0, px1, py1), (8, 10, 14), 0.85 * a, 16, T["land_edge"], 2)
    hud_text(img, (px0 + 20, py0 + 14), sc.get("hud", "SEISMIC STATION // RAJASTHAN"), 22, a=a)
    d = ImageDraw.Draw(img); pts = []
    for i in range(160):
        x = px0 + 20 + i * (px1 - px0 - 40) / 159; tt = t - (159 - i) * 0.02
        amp = 6 + (180 * math.exp(-max(0, tt - bt) * 2.2) if tt > bt else 0)
        pts.append((x, (py0 + py1) / 2 + 20 + amp * math.sin(i * 1.7 + tg * 9) * (0.5 + 0.5 * math.sin(i * 0.37))))
    d.line(pts, fill=(T["alert"] if after > 0 else T["accent"]) + (255,), width=3)
    if 0 < after < 0.25:
        img.alpha_composite(Image.new("RGBA", (W, H), (255, 236, 200, int(230 * (1 - after / 0.25)))))
    text_a(img, (W / 2, 640), sc.get("date", ""), F("anton", 120), WHITE, prog(t, 0.2, 0.4), "mm", shadow=12)
    text_a(img, (W / 2, 750), sc.get("time", ""), F("mono", 44), T["accent"], prog(t, 0.5, 0.4), "mm", shadow=6)
    caption(img, sc, max(0, t - bt + 0.3), D, 1110)
    chrome(img, tg, a)

# ------------------------------------------------------------------ passport scenes (reel 011)
def stamp_img(lab, col=(200, 30, 30), size=92):
    f = F("anton", size); tw = ImageDraw.Draw(Image.new("RGBA", (1, 1))).textlength(lab, font=f)
    st = Image.new("RGBA", (int(tw) + 70, int(size * 1.6)), (0, 0, 0, 0)); sd = ImageDraw.Draw(st)
    sd.rounded_rectangle([6, 6, st.width - 6, st.height - 6], 12, outline=col + (235,), width=8)
    sd.text((st.width / 2, st.height / 2 + 4), lab, font=f, fill=col + (235,), anchor="mm")
    a = np.array(st); m = np.random.default_rng(5).random(a.shape[:2]) < 0.14; a[m, 3] = a[m, 3] // 3
    return Image.fromarray(a)

BW, BH = 380, 560                                                   # booklet page size (15.5 x 10.5 ratio)
GOLD = (214, 180, 100)
_bk = {}
def _cover(title, sub):
    k = ("cover", title, sub)
    if k in _bk: return _bk[k]
    r = np.random.default_rng(9); n = r.normal(0, 5, (BH, BW))
    xx = np.linspace(0, 1, BW)[None, :]
    base = np.array([26, 40, 78], np.float32)[None, None, :] * (0.8 + 0.3 * np.sin(xx * math.pi))[..., None] + n[..., None]
    im = Image.fromarray(np.clip(base, 0, 255).astype(np.uint8), "RGB").convert("RGBA")
    m = Image.new("L", (BW, BH), 0); ImageDraw.Draw(m).rounded_rectangle([0, 0, BW - 1, BH - 1], 14, fill=255); im.putalpha(m)
    d = ImageDraw.Draw(im); g = GOLD + (255,)
    d.rounded_rectangle([16, 16, BW - 16, BH - 16], 10, outline=g, width=3)
    d.text((BW / 2, 104), title, font=fit_font("disp", 54, title, BW - 70, "Black"), fill=g, anchor="mm")
    cx, cy = BW / 2, 290
    d.ellipse([cx - 80, cy - 80, cx + 80, cy + 80], outline=g, width=5)
    pts = [(cx + (58 if i % 2 == 0 else 24) * math.sin(i * math.pi / 5), cy - (58 if i % 2 == 0 else 24) * math.cos(i * math.pi / 5)) for i in range(10)]
    d.polygon(pts, fill=g)
    for side in (-1, 1):
        for j in range(8):
            an = math.radians(200 + j * 17); rx, ry = cx + side * 108 * math.cos(an) * -1, cy + 108 * math.sin(an) * -1
            d.ellipse([rx - 11, ry - 6, rx + 11, ry + 6], fill=g)
    d.text((BW / 2, 450), sub, font=fit_font("inter", 26, sub, BW - 70, "SemiBold"), fill=g, anchor="mm")
    _bk[k] = im; return im

def _page(kind):
    if kind in _bk: return _bk[kind]
    r = np.random.default_rng(4 if kind == "right" else 6); n = r.normal(0, 7, (BH, BW))
    base = np.array([236, 226, 200] if kind == "right" else [214, 200, 168], np.float32)[None, None, :] + n[..., None]
    im = Image.fromarray(np.clip(base, 0, 255).astype(np.uint8), "RGB").convert("RGBA"); d = ImageDraw.Draw(im)
    if kind == "right":
        d.text((24, 26), "DESCRIPTION · SIGNALEMENT", font=F("mono", 20), fill=(90, 70, 50))
        d.rectangle([BW - 140, 70, BW - 24, 220], outline=(120, 100, 80), width=2)
        d.ellipse([BW - 108, 96, BW - 56, 152], fill=(170, 155, 130)); d.chord([BW - 126, 150, BW - 38, 240], 180, 360, fill=(170, 155, 130))
        d.rectangle([BW - 141, 221, BW - 23, 240], fill=(236, 226, 200))
        for i, lab in enumerate(["Profession", "Place of birth", "Residence", "Height", "Forehead", "Eyes", "Nose", "Mouth", "Face", "Complexion"]):
            y = 82 + i * 46 if i < 3 else 270 + (i - 3) * 40
            d.text((24, y), lab, font=F("mono", 19), fill=(110, 90, 70))
            d.line([24, y + 30, (BW - 160) if i < 3 else BW - 24, y + 30], fill=(180, 165, 140), width=1)
    else:
        d.rectangle([20, 20, BW - 20, BH - 20], outline=(150, 130, 100), width=2)
    _bk[kind] = im; return im

def _squash(im, w):
    w = max(1, int(w)); return im.resize((w, im.height), Image.BILINEAR)

def draw_booklet(img, sc, t, cx, ytop):
    """Draw the booklet centred on x=cx (closed) with its top at ytop. Shared by the vertical and 16:9 renderers."""
    a = ease(clamp(t / 0.5)); y0 = ytop + (1 - a) * 120
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ImageDraw.Draw(lay).ellipse([cx - 520, y0 - 120, cx + 520, y0 + BH + 140], fill=T["glow"] + (150,))
    img.alpha_composite(lay.filter(ImageFilter.GaussianBlur(90)))
    op = ease_io(clamp((t - sc["open_at"]) / 1.1)) if sc.get("open_at") is not None else 0.0
    sx = cx - BW / 2 * (1 - op)                                      # spine x
    book = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    th = math.pi * op
    if op > 0:
        rp = _page("right").copy()
        book.alpha_composite(rp, (int(sx), int(y0)))
        for j in range(5): ImageDraw.Draw(book).line([sx + BW + j, y0 + 4 + j, sx + BW + j, y0 + BH - 4 + j], fill=(200, 190, 165, 255))
    if th < math.pi / 2:
        cv = _cover(sc.get("cover", "PASSPORT"), sc.get("cover_sub", ""))
        w = BW * math.cos(th); c2 = _squash(cv, w)
        if op > 0: c2 = Image.alpha_composite(c2, Image.new("RGBA", c2.size, (0, 0, 0, int(140 * op))))
        book.alpha_composite(c2, (int(sx), int(y0)))
    else:
        lp = _page("left").copy(); d = ImageDraw.Draw(lp)
        if sc.get("pages"):
            pp = clamp((t - sc.get("pages_at", 3)) / 2.2); n = int(round(sc["pages"] * pp))
            d.text((BW / 2, BH / 2 - 40), f"{n}", font=F("anton", 210), fill=(60, 40, 25), anchor="mm")
            d.text((BW / 2, BH / 2 + 90), "PAGES", font=F("disp", 48, "Black"), fill=(110, 80, 50), anchor="mm")
        w = BW * -math.cos(th); book.alpha_composite(_squash(lp, w), (int(sx - w), int(y0)))
        ImageDraw.Draw(book).line([sx, y0, sx, y0 + BH], fill=(120, 100, 70, 255), width=3)
    if sc.get("pages") and op >= 1:                                  # flipping sheets
        ft = t - sc.get("pages_at", 3)
        if 0 < ft < 2.2:
            ph = (ft % 0.28) / 0.28; w = BW * math.cos(math.pi * ph)
            sh = _page("right").copy(); sh = Image.alpha_composite(sh, Image.new("RGBA", sh.size, (0, 0, 0, int(60 * abs(math.sin(math.pi * ph))))))
            if w > 0: book.alpha_composite(_squash(sh, w), (int(sx), int(y0)))
            else: book.alpha_composite(_squash(_page("left"), -w), (int(sx + w), int(y0)))
    z = sc.get("scale", 1.0)
    if z != 1.0:                                                     # scale the whole booklet about its centre
        cxb, cyb = cx, y0 + BH / 2; big = book.resize((int(W * z), int(H * z)), Image.BICUBIC)
        book = Image.new("RGBA", (W, H), (0, 0, 0, 0)); book.alpha_composite(big, (int(cxb - cxb * z), int(cyb - cyb * z)))
    shadow = Image.new("RGBA", (W, H), (0, 0, 0, 0)); shadow.putalpha(book.getchannel("A").point(lambda v: int(v * 0.6)))
    img.alpha_composite(shadow.filter(ImageFilter.GaussianBlur(22)), (14, 26))
    if sc.get("stamp"):
        sp = clamp((t - sc.get("stamp_at", 2.0)) / 0.18)
        if sp > 0:
            st = stamp_img(sc["stamp"], size=78); z = 2.4 - 1.4 * ease(sp)
            st = st.resize((int(st.width * z), int(st.height * z)), Image.LANCZOS).rotate(14, expand=True, resample=Image.BICUBIC)
            cx = sx + (BW / 2 if op < 0.5 else BW / 2); book.alpha_composite(st, (int(cx - st.width / 2), int(y0 + BH * 0.62 - st.height / 2)))
    shake = 0
    if sc.get("stamp") and t > sc.get("stamp_at", 2.0): shake = 9 * max(0, 1 - (t - sc.get("stamp_at", 2.0)) / 0.25)
    paste_a(img, book, (shake * math.sin(t * 90), shake * math.cos(t * 70)), a)
    if sc.get("dims_at") is not None:
        da = ease(clamp((t - sc["dims_at"]) / 0.6)); rx0, rx1 = sx, sx + BW
        if da > 0:
            d = ImageDraw.Draw(img); c = T["accent"] + (int(255 * da),)
            vx = rx1 + 34; d.line([vx, y0, vx, y0 + BH * da], fill=c, width=4)
            for yy, dr in ((y0, 1), (y0 + BH * da, -1)): d.polygon([(vx, yy), (vx - 12, yy + dr * 20), (vx + 12, yy + dr * 20)], fill=c)
            hy = y0 + BH + 34; d.line([rx0, hy, rx0 + BW * da, hy], fill=c, width=4)
            for xx, dr in ((rx0, 1), (rx0 + BW * da, -1)): d.polygon([(xx, hy), (xx + dr * 20, hy - 12), (xx + dr * 20, hy + 12)], fill=c)
            lab = Image.new("RGBA", (260, 64), (0, 0, 0, 0)); ImageDraw.Draw(lab).text((130, 32), "15.5 cm", font=F("anton", 52), fill=WHITE + (255,), anchor="mm")
            paste_a(img, lab.rotate(90, expand=True), (vx + 6, y0 + BH / 2 - 130), da)
            text_a(img, (rx0 + BW / 2, hy + 44), "10.5 cm", F("anton", 52), WHITE, da, "mm", shadow=6)
    return a

def sc_booklet(img, sc, t, D, tg, k):
    """A 1920s-style passport booklet: slides in, can take a stamp, open, flip its pages and show its size."""
    a = draw_booklet(img, sc, t, W / 2, sc.get("y", 330))
    caption(img, sc, t, D, 1110 if sc.get("dims_at") is None else 1130)
    chrome(img, tg, a)

def sc_timeline(img, sc, t, D, tg, k):
    """Vertical timeline: a gold line grows and each milestone slides in (the last one in alert red)."""
    ev = sc["events"]; n = len(ev); a = clamp(t / 0.4)
    text_a(img, (W / 2, 330), typed(sc.get("kicker", ""), prog(t, 0.1, 0.6)), F("mono", 34), T["accent"], 1, "mm", shadow=4)
    x0 = 160; ys = [470 + i * 300 for i in range(n)]
    ats = [e[3] if len(e) > 3 else 0.6 + i * (D - 1.4) / n for i, e in enumerate(ev)]
    rect_a(img, (x0 - 3, ys[0], x0 + 3, ys[-1]), MUTED, 0.25 * a)
    cur = ys[0]
    for i in range(n):
        p = prog(t, ats[i], 0.6)
        if p > 0: cur = ys[i - 1] + (ys[i] - ys[i - 1]) * p if i > 0 else ys[0]
    rect_a(img, (x0 - 4, ys[0], x0 + 4, cur), T["accent"], a)
    d = ImageDraw.Draw(img)
    for i, e in enumerate(ev):
        p = prog(t, ats[i], 0.6)
        if p <= 0: continue
        last = i == n - 1; col = T["alert"] if (last or "not" in e[2].lower()) else T["accent"]
        y = ys[i]; dx = (1 - p) * 80
        if i == max(j for j in range(n) if t >= ats[j]):
            for j in range(2):
                rr = 18 + ((tg * 50 + j * 30) % 60)
                d.ellipse([x0 - rr, y - rr, x0 + rr, y + rr], outline=col + (int(200 * (1 - rr / 80)),), width=3)
        d.ellipse([x0 - 18, y - 18, x0 + 18, y + 18], fill=col + (255,), outline=(255, 255, 255, 255), width=3)
        text_a(img, (x0 + 60 + dx, y - 24), e[0], F("anton", 112), col, p, "lm", shadow=8)
        text_a(img, (x0 + 330 + dx, y - 44), e[1], fit_font("disp", 52, e[1], W - x0 - 400, "Black"), WHITE, p, "lm", shadow=6)
        text_a(img, (x0 + 330 + dx, y + 14), typed(e[2], prog(t, ats[i] + 0.3, 0.6)), fit_font("inter", 38, e[2], W - x0 - 400, "SemiBold"),
               T["accent2"] if not last else WHITE, p, "lm", shadow=6)
    chrome(img, tg, a)

CITIES = {"LONDON": (51.5, -0.13, 0), "PARIS": (48.86, 2.35, 0), "BERLIN": (52.52, 13.4, 0), "ROME": (41.9, 12.5, 0),
          "MADRID": (40.42, -3.7, 1), "COPENHAGEN": (55.68, 12.57, 1), "BERN": (46.95, 7.45, 1)}
ROUTES = [("LONDON", "PARIS"), ("PARIS", "BERLIN"), ("PARIS", "MADRID"), ("PARIS", "BERN"), ("BERN", "ROME"), ("BERLIN", "COPENHAGEN"),
          ("BERLIN", "ROME"), ("LONDON", "COPENHAGEN"), ("MADRID", "ROME"), ("BERLIN", "BERN")]
EU = dict(c_lat=47.5, c_lon=6.0, s=36.0, cx=W / 2, cy=660)
_eu = {}
def _europe(eu=None):
    eu = eu or EU; key = tuple(sorted(eu.items()))
    if key not in _eu:
        EU_ = eu
        lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
        for iso, rings in R.COUNTRIES:
            for ring in rings:
                lons, lats = np.degrees(ring[:, 0]), np.degrees(ring[:, 1])
                if lons.max() < -25 or lons.min() > 45 or lats.max() < 30 or lats.min() > 72: continue
                pts = [_proj(la, lo, EU_["c_lat"], EU_["c_lon"], EU_["s"], EU_["cx"], EU_["cy"]) for lo, la in zip(lons, lats)]
                d.polygon(pts, fill=(78, 62, 42, 255), outline=(78, 62, 42, 255))
        glow = Image.new("RGBA", (W, H), T["accent"] + (0,)); glow.putalpha(lay.getchannel("A").filter(ImageFilter.GaussianBlur(6)).point(lambda v: int(v * 0.5)))
        out = Image.new("RGBA", (W, H), (0, 0, 0, 0)); out.alpha_composite(glow); out.alpha_composite(lay)
        _eu[key] = out
    return _eu[key]

def _cpos(name, eu=None):
    eu = eu or EU; la, lo, _ = CITIES[name]; return _proj(la, lo, eu["c_lat"], eu["c_lon"], eu["s"], eu["cx"], eu["cy"])

def _padlock(d, x, y, col, s=1.0):
    d.arc([x - 13 * s, y - 30 * s, x + 13 * s, y - 2 * s], 180, 360, fill=col, width=int(5 * s))
    d.rounded_rectangle([x - 18 * s, y - 14 * s, x + 18 * s, y + 16 * s], int(5 * s), fill=col)

def draw_borders(img, sc, t, tg, a, eu=None):
    """Map, routes, travellers and capitals. Returns True while still 1913 (before lock_at)."""
    eu = eu or EU; la_, fo_ = sc.get("lock_at", 1.6), sc.get("follow_at", 4.5)
    paste_a(img, _europe(eu), (0, 0), a)
    locked = {c for c, v in CITIES.items() if (t >= la_ and v[2] == 0) or (t >= fo_ and v[2] == 1)}
    d = ImageDraw.Draw(img)
    for r_i, (c1, c2) in enumerate(ROUTES):
        (x1, y1), (x2, y2) = _cpos(c1, eu), _cpos(c2, eu)
        mx, my = (x1 + x2) / 2 - (y2 - y1) * 0.18, (y1 + y2) / 2 + (x2 - x1) * 0.18
        pts = [((1 - u) ** 2 * x1 + 2 * (1 - u) * u * mx + u * u * x2, (1 - u) ** 2 * y1 + 2 * (1 - u) * u * my + u * u * y2) for u in np.linspace(0, 1, 40)]
        closed = c1 in locked or c2 in locked
        col = (T["alert"] if closed else T["accent2"]) + (int((200 if closed else 150) * a),)
        for j in range(0, 39, 2): d.line([pts[j], pts[j + 1]], fill=col, width=4)
        if not closed:
            for q in range(3):
                u = ((tg * 0.35 + q / 3 + r_i * 0.13) % 1.0); x, y = pts[int(u * 39)]
                d.ellipse([x - 7, y - 7, x + 7, y + 7], fill=(255, 240, 200, int(255 * a)))
        else:
            x, y = pts[20]; d.ellipse([x - 17, y - 17, x + 17, y + 17], fill=T["alert"] + (255,)); d.rectangle([x - 10, y - 3, x + 10, y + 3], fill=(255, 255, 255, 255))
    for c, (la, lo, neu) in CITIES.items():
        x, y = _cpos(c, eu); lk = c in locked
        t0 = la_ if neu == 0 else fo_
        if lk and t - t0 < 1.0:
            rr = 20 + 120 * (t - t0); d.ellipse([x - rr, y - rr, x + rr, y + rr], outline=T["alert"] + (int(230 * (1 - (t - t0))),), width=5)
        d.ellipse([x - 11, y - 11, x + 11, y + 11], fill=(T["alert"] if lk else WHITE) + (255,), outline=(20, 14, 8, 255), width=3)
        lx = x + (16 if c not in ("MADRID", "LONDON") else -16); anc = "lm" if c not in ("MADRID", "LONDON") else "rm"
        text_a(img, (lx, y - 26), c, F("mono", 24), T["alert"] if lk else WHITE, a, anc, shadow=6)
        if lk: _padlock(ImageDraw.Draw(img), x + (30 if anc == "lm" else -30), y + 20, T["alert"] + (255,), 0.8)
    return t < la_

def sc_borders(img, sc, t, D, tg, k):
    """Europe 1913: travellers flow freely between capitals. At lock_at the warring states lock; neutrals follow at follow_at."""
    a = clamp(t / 0.5); la_, fo_ = sc.get("lock_at", 1.6), sc.get("follow_at", 4.5)
    before = draw_borders(img, sc, t, tg, a)
    yr = "1913" if before else "1914"
    text_a(img, (W / 2, 330), yr, F("anton", 96), T["accent"] if before else T["alert"], a, "mm", shadow=8)
    lab = "FREE TO TRAVEL" if before else "PASSPORT REQUIRED"
    f = F("anton", 84); w = ImageDraw.Draw(img).textlength(lab, font=f); pa = 1.0 if before else ease(clamp((t - la_) / 0.3))
    rect_a(img, (W / 2 - w / 2 - 34, 1110, W / 2 + w / 2 + 34, 1230), (T["accent2"] if before else T["alert"]), 0.92 * a * pa, 18)
    text_a(img, (W / 2, 1170), lab, f, (14, 10, 6), a * pa, "mm")
    for i, ln in enumerate(sc.get("lines", [])):
        st = la_ + 0.6 + i * (max(0.8, fo_ - la_ - 0.6) if i else 0)
        rise_line(img, ln, W / 2, 1320 + i * 72, fit_font("disp", 50, ln, W - 120, "Bold"), t - st)
    chrome(img, tg, a)

R.SCENE_FN.update({"booklet": sc_booklet, "timeline": sc_timeline, "borders": sc_borders})

# ------------------------------------------------------------------ fingerprint scenes (reel 013)
_fp = {}
def fp_field(w, h, seed=1, kind="whorl"):
    """Synthetic fingerprint ridge intensity in 0..1 (whorl or arch), inside a soft oval."""
    key = (w, h, seed, kind)
    if key in _fp: return _fp[key]
    r = np.random.default_rng(seed)
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    x = (xx - w * 0.5) / (w * 0.5); y = (yy - h * 0.55) / (h * 0.5)
    wx = sum(r.uniform(.02, .05) * np.sin(r.uniform(2, 5) * y + r.uniform(0, 6)) for _ in range(3))
    wy = sum(r.uniform(.02, .05) * np.sin(r.uniform(2, 5) * x + r.uniform(0, 6)) for _ in range(3))
    X, Y = x + wx + r.uniform(-.06, .06), y + wy + r.uniform(-.06, .06)
    if kind == "whorl":
        f = np.sqrt((X * 1.08) ** 2 + (Y * 0.92) ** 2) + 0.03 * np.arctan2(Y, X)
    elif kind == "loop":                                                  # U-shaped ridges around a core, exiting to one side
        x0, y0 = 0.05, -0.05; r_ = np.sqrt((X - x0) ** 2 + (Y - y0) ** 2)
        f = np.where(Y < y0, r_, np.abs(X - x0 + 0.9 * (Y - y0)))
        arch = Y * 0.9 + 0.35 * np.exp(-(X ** 2) * 3.0) * (1.0 - np.clip(Y + 0.4, 0, 2) * 0.5)
        w_ = np.clip((r_ - 0.55) / 0.15, 0, 1); f = f * (1 - w_) + (arch + 0.6) * w_
    else:
        f = Y * 0.9 + 0.35 * np.exp(-(X ** 2) * 3.0) * (1.0 - np.clip(Y + 0.4, 0, 2) * 0.5)
    rid = 0.5 + 0.5 * np.cos(2 * math.pi * f * r.uniform(10.5, 12.5))
    rid = np.clip((rid - 0.38) * 2.6, 0, 1)
    br = r.random((h // 6 + 1, w // 6 + 1)) > 0.06                       # small breaks = minutiae
    rid *= np.kron(br, np.ones((6, 6)))[:h, :w]
    m = np.clip((1 - ((x / 0.88) ** 2 + (y / 1.0) ** 2)) * 7, 0, 1)
    out = (rid * m).astype(np.float32); _fp[key] = out; return out

def fp_img(w, h, seed, col, alpha=1.0, kind="whorl"):
    f = fp_field(w, h, seed, kind); a = (f * 255 * alpha).astype(np.uint8)
    im = Image.new("RGBA", (w, h), col + (0,)); im.putalpha(Image.fromarray(a)); return im

MINU = [(0.38, 0.30), (0.62, 0.36), (0.30, 0.55), (0.55, 0.52), (0.70, 0.66), (0.44, 0.74)]

def draw_fingerprint(img, sc, t, xl, xr, y0):
    """Evidence card at x=xl, record search card at x=xr (each 460x650), top at y0. Returns fade alpha."""
    a = ease(clamp(t / 0.5)); seed = sc.get("seed", 7)
    cw, chh = 460, 650
    pw, ph = 340, 440
    sa = sc.get("scan_at", 0.6); ma = sc.get("match_at")
    # evidence card (paper + blood print)
    card = paper(cw, chh).copy(); d = ImageDraw.Draw(card)
    d.text((24, 22), sc.get("left_label", "EVIDENCE"), font=F("mono", 22), fill=(110, 40, 30))
    card.alpha_composite(fp_img(pw, ph, seed, (150, 24, 20), 0.92), ((cw - pw) // 2, 90))
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    sh = Image.new("RGBA", (cw, chh), (0, 0, 0, 170)); lay.alpha_composite(sh, (xl + 14, int(y0 + 20)))
    lay = lay.filter(ImageFilter.GaussianBlur(14)); lay.alpha_composite(card.rotate(-3, expand=False, resample=Image.BICUBIC), (xl, int(y0)))
    paste_a(img, lay, ((1 - a) * -200, 0), a)
    px, py = xl + (cw - pw) // 2, y0 + 90
    sp = clamp((t - sa) / 1.4)
    if 0 < sp < 1:                                                       # scan beam
        by = py + ph * sp
        rect_a(img, (xl + 10, by - 3, xl + cw - 10, by + 3), T["accent"], 0.9)
        g = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ImageDraw.Draw(g).rectangle([xl, by - 40, xl + cw, by + 40], fill=T["accent"] + (70,))
        img.alpha_composite(g.filter(ImageFilter.GaussianBlur(20)))
    if sp > 0:                                                           # scanned part glows cyan
        cy_ = fp_img(pw, ph, seed, T["accent"], 0.55)
        crop = cy_.crop((0, 0, pw, max(1, int(ph * sp)))); img.alpha_composite(crop, (int(px), int(py)))
    d = ImageDraw.Draw(img)
    if sp >= 1:
        for j, (mx, my) in enumerate(MINU):
            q = clamp((t - sa - 1.4 - j * 0.12) / 0.3)
            if q > 0:
                cx_, cy2 = px + mx * pw, py + my * ph; rr = 16
                d.ellipse([cx_ - rr, cy2 - rr, cx_ + rr, cy2 + rr], outline=T["accent2"] + (int(255 * q),), width=3)
    # record search (right)
    if ma is not None:
        st = sc.get("search_at", max(sa + 1.6, ma - 2.2)); rp = clamp((t - st) / 0.4)
        if rp > 0:
            rc = Image.new("RGBA", (cw, chh), (18, 26, 30, 240)); rd = ImageDraw.Draw(rc)
            rd.rectangle([2, 2, cw - 3, chh - 3], outline=T["accent"] + (160,), width=2)
            rd.text((24, 22), "RECORD SEARCH", font=F("mono", 22), fill=T["accent"] + (255,))
            matched = t >= ma
            s2 = seed if matched else 100 + int((t - st) / 0.11) % 40
            rc.alpha_composite(fp_img(pw, ph, s2, (230, 236, 236), 0.9, "whorl" if (s2 % 3 or matched) else "arch"), ((cw - pw) // 2, 90))
            lab = sc.get("right_label", "MATCH") if matched else f"CARD #{(int((t - st) * 97) % 7000) + 1:04d}"
            rd.text((cw / 2, chh - 40), lab, font=fit_font("mono", 26, lab, cw - 40), fill=(T["accent2"] if matched else MUTED) + (255,), anchor="mm")
            paste_a(img, rc, (xr + (1 - rp) * 200, y0), rp)
            if matched:
                q = ease(clamp((t - ma) / 0.5)); d = ImageDraw.Draw(img); rx = xr + (cw - pw) // 2
                for (mx, my) in MINU:
                    x1, y1 = px + mx * pw, py + my * ph; x2, y2 = rx + mx * pw, py + my * ph
                    d.line([x1, y1, x1 + (x2 - x1) * q, y1 + (y2 - y1) * q], fill=T["accent2"] + (200,), width=3)
                    if q >= 1: d.ellipse([x2 - 16, y2 - 16, x2 + 16, y2 + 16], outline=T["accent2"] + (255,), width=3)
                zp = clamp((t - ma - 0.4) / 0.18)
                if zp > 0:
                    stp = stamp_img(sc.get("stamp", "MATCH"), col=(60, 220, 140), size=88); z = 2.2 - 1.2 * ease(zp)
                    stp = stp.resize((int(stp.width * z), int(stp.height * z)), Image.LANCZOS).rotate(-10, expand=True, resample=Image.BICUBIC)
                    img.alpha_composite(stp, (int((xl + cw + xr) / 2 - stp.width / 2), int(y0 + chh - 40 - stp.height / 2)))
    return a

def sc_fingerprint(img, sc, t, D, tg, k):
    """Evidence print on an old almanac page is scanned; a record card search flickers until it MATCHES."""
    a = draw_fingerprint(img, sc, t, 56, W - 56 - 460, sc.get("y", 370))
    caption(img, sc, t + sc.get("cap_lead", 0.0), D, sc.get("cap_y", 1110))
    chrome(img, tg, a)

FVAL = [16, 16, 8, 8, 4, 4, 2, 2, 1, 1]
FNAME = ["R THUMB", "R INDEX", "R MIDDLE", "R RING", "R LITTLE", "L THUMB", "L INDEX", "L MIDDLE", "L RING", "L LITTLE"]
def sc_drawers(img, sc, t, D, tg, k):
    """The Haque-Bose primary classification: whorl fingers light up with 16/8/4/2/1, a fraction forms, one drawer of 1,024 opens."""
    a = clamp(t / 0.4)
    text_a(img, (W / 2, 300), typed(sc.get("kicker", ""), prog(t, 0.1, 0.6)), F("mono", 32), T["accent"], 1, "mm", shadow=4)
    wh = sc.get("whorls", [1, 4, 7]); fat = sc.get("finger_at", [1.0 + i * 0.6 for i in range(len(wh))])
    tw_, gap = 172, 16; x0 = (W - (5 * tw_ + 4 * gap)) / 2
    d = ImageDraw.Draw(img)
    for i in range(10):
        r_, c_ = divmod(i, 5); x = x0 + c_ * (tw_ + gap); y = 350 + r_ * 215; ap = clamp((t - 0.2 - i * 0.05) / 0.3) * a
        n = i + 1; on = n in wh and t >= fat[wh.index(n)]
        col = T["accent"] if on else (60, 80, 86)
        rect_a(img, (x, y, x + tw_, y + 200), (14, 24, 28), 0.9 * ap, 12)
        d.rounded_rectangle([x, y, x + tw_, y + 200], 12, outline=col + (int(255 * ap),), width=3 if on else 2)
        fi = fp_img(96, 122, 30 + i, (WHITE if on else (110, 120, 120)), (1.0 if on else 0.5) * ap, "whorl" if n in wh else "arch")
        img.alpha_composite(fi, (int(x + (tw_ - 96) / 2), int(y + 30)))
        text_a(img, (x + tw_ / 2, y + 16), FNAME[i], F("mono", 17), MUTED, ap, "mm")
        v = f"{FVAL[i]}" if on else "0"
        text_a(img, (x + tw_ / 2, y + 176), v, F("anton", 40), T["accent2"] if on else (90, 100, 100), ap, "mm")
        if on and t - fat[wh.index(n)] < 0.6:
            rr = 30 + 160 * (t - fat[wh.index(n)]); d.ellipse([x + tw_ / 2 - rr, y + 92 - rr, x + tw_ / 2 + rr, y + 92 + rr], outline=T["accent"] + (int(200 * (1 - (t - fat[wh.index(n)]) / 0.6)),), width=3)
    fa = sc.get("formula_at", fat[-1] + 0.8); fp = ease(clamp((t - fa) / 0.6))
    num = [FVAL[n - 1] for n in wh if n % 2 == 0]; den = [FVAL[n - 1] for n in wh if n % 2 == 1]
    N, Dn = 1 + sum(num), 1 + sum(den)
    if fp > 0:
        ns = " + ".join(["1"] + [str(v) for v in num]); ds = " + ".join(["1"] + [str(v) for v in den])
        text_a(img, (330, 845), ns, F("anton", 58), WHITE, fp, "mm", shadow=6)
        rect_a(img, (150, 884, 510, 890), T["accent"], fp)
        text_a(img, (330, 930), ds, F("anton", 58), WHITE, fp, "mm", shadow=6)
        text_a(img, (580, 888), "=", F("anton", 90), MUTED, fp, "mm")
        text_a(img, (800, 888), f"{N}/{Dn}", F("anton", 150), T["accent2"], fp, "mm", shadow=10)
    ga = ease(clamp((t - fa - 0.6) / 0.8)); da = sc.get("drawer_at", fa + 2.2)
    if ga > 0:
        text_a(img, (W / 2, 1030), "32 × 32 = 1,024 DRAWERS", F("mono", 30), T["accent"], ga, "mm")
        cs, cg = 13, 2; gx = (W - 32 * (cs + cg)) / 2; gy = 1060
        hr, hc = Dn - 1, N - 1; op = ease(clamp((t - da) / 0.5))
        for rr_ in range(32):
            for cc in range(32):
                if (rr_ + cc) / 62 > ga: continue
                xx, yy = gx + cc * (cs + cg), gy + rr_ * (cs + cg)
                hit = (rr_ == hr and cc == hc)
                fill = (T["accent2"] + (255,)) if (hit and op > 0) else (70, 130, 138, 255) if (rr_ == hr or cc == hc) and op > 0 else (40, 72, 80, 255)
                d.rectangle([xx, yy, xx + cs, yy + cs], fill=fill)
        if op > 0:
            xx, yy = gx + hc * (cs + cg) + cs / 2, gy + hr * (cs + cg) + cs / 2
            rr = 14 + 10 * math.sin(tg * 6); d.ellipse([xx - rr, yy - rr, xx + rr, yy + rr], outline=T["accent2"] + (255,), width=3)
            text_a(img, (min(W - 140, xx + 40), yy - 4), f"DRAWER {N}/{Dn}", F("mono", 26), T["accent2"], op, "lm", shadow=6)
    for i, ln in enumerate(sc.get("lines", [])):
        rise_line(img, ln, W / 2, 1560 + i * 66, fit_font("disp", 46 if i == 0 else 40, ln, W - 120, "Black" if i == 0 else "Bold"), t - (da + 0.4 + i * 0.6))
    chrome(img, tg, a)

_world = {}
WD = dict(c_lat=12.0, c_lon=30.0, s=4.0, cx=W / 2, cy=660)
def _wp(lat, lon): return WD["cx"] + (lon - WD["c_lon"]) * WD["s"], WD["cy"] - (lat - WD["c_lat"]) * WD["s"]
def _world_img():
    if "img" not in _world:
        lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
        for iso, rings in R.COUNTRIES:
            for ring in rings:
                pts = [_wp(la, lo) for lo, la in zip(np.degrees(ring[:, 0]), np.degrees(ring[:, 1]))]
                if max(abs(p[0] - pts[0][0]) for p in pts) > W * 0.8: continue   # skip dateline-wrapping rings
                d.polygon(pts, fill=T["land"] + (255,), outline=T["land"] + (255,))
        glow = Image.new("RGBA", (W, H), T["accent"] + (0,)); glow.putalpha(lay.getchannel("A").filter(ImageFilter.GaussianBlur(5)).point(lambda v: int(v * 0.45)))
        out = Image.new("RGBA", (W, H), (0, 0, 0, 0)); out.alpha_composite(glow); out.alpha_composite(lay); _world["img"] = out
    return _world["img"]

def draw_spread(img, sc, t, tg, a):
    """World map + arcs; returns the year label for the latest route that has started."""
    paste_a(img, _world_img(), (0, 0), a); d = ImageDraw.Draw(img)
    on, ola, olo = sc["origin"]; ox, oy = _wp(ola, olo); pos = {on: (ox, oy)}
    year = sc.get("year0", "")
    for nm, la, lo, at, *rest in sc["routes"]:
        fr = rest[0] if rest and rest[0] else on; x1, y1 = pos.get(fr, (ox, oy)); x2, y2 = _wp(la, lo); pos[nm] = (x2, y2)
        p = ease(clamp((t - at) / 0.9))
        if p <= 0: continue
        if len(rest) > 1 and rest[1]: year = rest[1]
        mx, my = (x1 + x2) / 2, min(y1, y2) - abs(x2 - x1) * 0.28 - 30
        pts = [((1 - u) ** 2 * x1 + 2 * (1 - u) * u * mx + u * u * x2, (1 - u) ** 2 * y1 + 2 * (1 - u) * u * my + u * u * y2) for u in np.linspace(0, p, 40)]
        d.line(pts, fill=T["accent2"] + (230,), width=4)
        hx, hy = pts[-1]; d.ellipse([hx - 7, hy - 7, hx + 7, hy + 7], fill=(255, 255, 255, 255))
        if p >= 1:
            q = t - at - 0.9; rr = 10 + (q * 30 % 30)
            d.ellipse([x2 - rr, y2 - rr, x2 + rr, y2 + rr], outline=T["accent2"] + (int(220 * (1 - (rr - 10) / 30)),), width=3)
            d.ellipse([x2 - 9, y2 - 9, x2 + 9, y2 + 9], fill=T["accent2"] + (255,))
            anc = "rm" if x2 > W - 220 else "lm"; text_a(img, (x2 + (-16 if anc == "rm" else 16), y2 - 24), nm, F("mono", 24), WHITE, clamp(q / 0.3), anc, shadow=6)
    rr = 12 + 8 * math.sin(tg * 5); d.ellipse([ox - rr, oy - rr, ox + rr, oy + rr], outline=T["accent"] + (255,), width=4)
    d.ellipse([ox - 9, oy - 9, ox + 9, oy + 9], fill=T["accent"] + (255,))
    text_a(img, (ox + 16, oy + 26), on, F("mono", 26), T["accent"], a, "lm", shadow=6)
    return year

def sc_spread(img, sc, t, D, tg, k):
    """Arcs fly from an origin city to destinations one by one (origin [name, lat, lon]; routes [[name, lat, lon, at, from?, year]])."""
    a = clamp(t / 0.5); year = draw_spread(img, sc, t, tg, a)
    text_a(img, (W / 2, 330), year, F("anton", 110), T["accent2"], a, "mm", shadow=8)
    caption(img, sc, t, D, sc.get("cap_y", 1000))
    chrome(img, tg, a)

R.SCENE_FN.update({"fingerprint": sc_fingerprint, "drawers": sc_drawers, "spread": sc_spread})

R.SCENE_FN.update({"satellite": sc_satellite, "map": sc_map, "dossier": sc_dossier, "blast": sc_blast})
R.SCENE_FN.update({"iceberg": sc_iceberg})
R.SCENE_FN.update({"photo": sc_photo, "counter": sc_counter, "bulb": sc_bulb})

# ---------------------------------------------------------------- payments scenes (reel 015: UPI)
def qr_img(n, s, seed=3, fg=(16, 18, 20), bg=(250, 250, 246)):
    """Illustrative QR-style code (random modules + finder squares; not a real, scannable code)."""
    r = np.random.default_rng(seed); m = r.random((n, n)) > 0.52
    for (cy, cx) in [(0, 0), (0, n - 7), (n - 7, 0)]:
        m[cy:cy + 7, cx:cx + 7] = False
        m[cy, cx:cx + 7] = m[cy + 6, cx:cx + 7] = m[cy:cy + 7, cx] = m[cy:cy + 7, cx + 6] = True
        m[cy + 2:cy + 5, cx + 2:cx + 5] = True
        m[cy + 1:cy + 6, cx + 1] = m[cy + 1:cy + 6, cx + 5] = m[cy + 1, cx + 1:cx + 6] = m[cy + 5, cx + 1:cx + 6] = False
    q = Image.new("RGBA", (n + 4, n + 4), bg + (255,)); px = q.load()
    for y in range(n):
        for x in range(n):
            if m[y, x]: px[x + 2, y + 2] = fg + (255,)
    return q.resize((s, s), Image.NEAREST)

def tick_mark(d, cx, cy, s, col, w):
    d.line([cx - 0.45 * s, cy, cx - 0.12 * s, cy + 0.32 * s, cx + 0.5 * s, cy - 0.36 * s], fill=col, width=w, joint="curve")

def sc_scanpay(img, sc, t, D, tg, k):
    """Hook: a phone scans a shop QR, payment succeeds with a ripple, then the monthly UPI count ticks up."""
    a = ease(clamp(t / 0.5)); pw, ph = 360, 640; px0 = W / 2 - pw / 2; py0 = 330 + 120 * (1 - a)
    pay = sc.get("pay_at", 1.9); cnt = sc.get("count_at", pay + 0.6)
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    d.rounded_rectangle([px0 + 16, py0 + 26, px0 + pw + 16, py0 + ph + 26], 54, fill=(0, 0, 0, 150))
    lay = lay.filter(ImageFilter.GaussianBlur(18)); d = ImageDraw.Draw(lay)
    d.rounded_rectangle([px0, py0, px0 + pw, py0 + ph], 54, fill=(18, 18, 22, 255), outline=T["accent"] + (200,), width=4)
    d.rounded_rectangle([px0 + 18, py0 + 60, px0 + pw - 18, py0 + ph - 40], 26, fill=(250, 250, 246, 255))
    d.rounded_rectangle([px0 + pw / 2 - 50, py0 + 22, px0 + pw / 2 + 50, py0 + 36], 7, fill=(40, 40, 46, 255))
    paid = t >= pay
    if not paid:
        q = qr_img(25, 250); lay.alpha_composite(q, (int(px0 + pw / 2 - 125), int(py0 + 150)))
        d.text((px0 + pw / 2, py0 + 110), "SCAN & PAY", font=F("disp", 34, "Black"), fill=(20, 20, 24, 255), anchor="mm")
        d.text((px0 + pw / 2, py0 + 450), "CHAI STALL · ₹10", font=F("inter", 28, "Bold"), fill=(90, 90, 96, 255), anchor="mm")
        sp = clamp((t - 0.55) / 1.1)
        if 0 < sp < 1:
            by = py0 + 150 + 250 * (0.5 - 0.5 * math.cos(sp * math.pi * 2))
            d.rectangle([px0 + 40, by - 3, px0 + pw - 40, by + 3], fill=T["accent2"] + (255,))
    else:
        q = ease(clamp((t - pay) / 0.35)); cx, cy = px0 + pw / 2, py0 + 270
        d.ellipse([cx - 110 * q, cy - 110 * q, cx + 110 * q, cy + 110 * q], fill=(40, 186, 110, 255))
        if q > 0.6: tick_mark(d, cx, cy, 140, (255, 255, 255, 255), 16)
        al = int(255 * clamp((t - pay - 0.2) / 0.3))
        d.text((cx, py0 + 450), "₹10 PAID", font=F("anton", 64), fill=(20, 20, 24, al), anchor="mm")
        d.text((cx, py0 + 515), "in 2 seconds", font=F("inter", 28, "Bold"), fill=(90, 90, 96, al), anchor="mm")
    img.alpha_composite(lay)
    if paid:                                                             # sound-box ripple
        dd = ImageDraw.Draw(img); cx, cy = W / 2, py0 + 270
        for j in range(3):
            rp = (t - pay - j * 0.25)
            if 0 < rp < 1.4:
                rr = 140 + rp * 380; al = int(200 * (1 - rp / 1.4))
                dd.ellipse([cx - rr, cy - rr, cx + rr, cy + rr], outline=T["accent2"] + (al,), width=5)
    ca = clamp((t - cnt) / 0.3); p = ease(clamp((t - cnt) / 1.6))
    if ca > 0:
        text_a(img, (W / 2, 1040), typed(sc.get("kicker", ""), prog(t, cnt, 0.5)), F("mono", 32), T["accent"], 1, "mm", shadow=4)
        num = sc.get("number", "25.47 BILLION"); val = float(num.split()[0]); unit = " ".join(num.split()[1:])
        s = f"{val * p:.2f} {unit}" if p < 1 else num
        text_a(img, (W / 2, 1160), s, F("anton", 150), WHITE, ca, "mm", shadow=12)
        text_a(img, (W / 2, 1265), sc.get("label", ""), fit_font("disp", 46, sc.get("label", ""), W - 140, "Black"), T["accent2"], ca, "mm")
    for i, ln in enumerate(sc.get("lines", [])):
        rise_line(img, ln, W / 2, 1370 + i * 70, fit_font("disp", 54, ln, W - 120, "Bold"), t - sc.get("lines_at", cnt + 1.2) - i * 0.5)
    chrome(img, tg, a)

def key_icon(w, col):
    im = Image.new("RGBA", (w, w // 2), (0, 0, 0, 0)); d = ImageDraw.Draw(im); h = w // 2; r = h * 0.36
    d.ellipse([6, h / 2 - r, 6 + 2 * r, h / 2 + r], outline=col, width=max(4, w // 22))
    d.line([6 + 2 * r, h / 2, w - 8, h / 2], fill=col, width=max(5, w // 18))
    for x in (w - 30, w - 58):
        d.line([x, h / 2, x, h / 2 + h * 0.28], fill=col, width=max(5, w // 18))
    return im

def sc_keys(img, sc, t, D, tg, k):
    """Premise: a padlock with three keyholes; two keys are the popular answer, the third is a mystery."""
    a = ease(clamp(t / 0.4)); kat = sc.get("key_at", [0.6, 1.6, 3.2]); cx = W / 2
    d = ImageDraw.Draw(img)
    sh = 0 if t < kat[2] else 6 * math.sin((t - kat[2]) * 30) * max(0, 1 - (t - kat[2]) / 0.6)
    bx0, by0, bx1, by1 = cx - 260 + sh, 470, cx + 260 + sh, 830
    d.arc([cx - 170 + sh, 300, cx + 170 + sh, 640], 180, 360, fill=(170, 170, 160, int(255 * a)), width=34)
    d.line([cx - 170 + sh, 470, cx - 170 + sh, 485], fill=(170, 170, 160, int(255 * a)), width=34)
    d.line([cx + 170 + sh, 470, cx + 170 + sh, 485], fill=(170, 170, 160, int(255 * a)), width=34)
    rect_a(img, (bx0, by0, bx1, by1), (58, 50, 30), a, 40, T["accent"], 4)
    for i in range(3):
        hx = cx + sh + (i - 1) * 150; hy = 640; on = t >= kat[i]
        col = (T["accent2"] if i < 2 else T["alert"]) if on else (20, 18, 12)
        if on and i == 2 and int(t * 4) % 2: col = (255, 150, 140)
        d.ellipse([hx - 26, hy - 44, hx + 26, hy + 8], fill=col + (255,))
        d.polygon([(hx - 16, hy), (hx + 16, hy), (hx + 26, hy + 70), (hx - 26, hy + 70)], fill=col + (255,))
    tw, th, gap = 300, 230, 30; x0 = cx - (3 * tw + 2 * gap) / 2
    for i, (lab, sub) in enumerate(sc.get("keys", [])):
        q = ease(clamp((t - kat[i]) / 0.4))
        if q <= 0: continue
        x = x0 + i * (tw + gap); y = 900 + 60 * (1 - q); mystery = (lab == "?")
        rect_a(img, (x, y, x + tw, y + th), (30, 26, 16) if not mystery else (50, 16, 16), q * 0.92, 26, T["alert"] if mystery else T["accent"], 3)
        if mystery:
            text_a(img, (x + tw / 2, y + 100), "?", F("anton", 140), T["alert"], q, "mm", shadow=6)
        else:
            ki = key_icon(160, T["accent2"] + (255,)); paste_a(img, ki, (x + tw / 2 - 80, y + 26), q)
            text_a(img, (x + tw / 2, y + 140), lab, fit_font("anton", 66, lab, tw - 30), WHITE, q, "mm", shadow=4)
        text_a(img, (x + tw / 2, y + 200), sub, fit_font("inter", 28, sub, tw - 30, "Bold"), MUTED if not mystery else (255, 160, 150), q, "mm")
    text_a(img, (W / 2, 1220), typed(sc.get("kicker", ""), prog(t, 0.2, 0.5)), F("mono", 32), T["accent"], 1, "mm", shadow=4)
    for i, ln in enumerate(sc.get("lines", [])):
        rise_line(img, ln, W / 2, 1320 + i * 72, fit_font("disp", 58, ln, W - 120, "Bold"), t - kat[min(i + 1, 2)])
    chrome(img, tg, a)

def sc_pricefall(img, sc, t, D, tg, k):
    """Data price per GB: a tall 2016 bar collapses to today's sliver; then data use per person shoots up."""
    a = ease(clamp(t / 0.4)); da = sc.get("drop_at", 2.5); ua = sc.get("use_at", da + 2.0)
    text_a(img, (W / 2, 330), typed(sc.get("kicker", ""), prog(t, 0.1, 0.5)), F("mono", 32), T["accent"], 1, "mm", shadow=4)
    text_a(img, (W / 2, 392), sc.get("plabel", ""), F("disp", 40, "Black"), MUTED, a, "mm")
    base = 960; hmax = 400; p0, p1 = sc["p0"], sc["p1"]
    g0 = ease(clamp((t - 0.3) / 0.8)); h0 = hmax * g0
    rect_a(img, (190, base - h0, 450, base), T["alert"], a, 16)
    text_a(img, (320, base - h0 - 60), f"₹{int(p0 * g0)}", F("anton", 96), WHITE, g0, "mm", shadow=8)
    text_a(img, (320, base + 50), "2015–16", F("disp", 40, "Black"), MUTED, a, "mm")
    q = ease(clamp((t - da) / 0.55)); h1 = hmax * (p0 + (p1 - p0) * q) / p0
    if t >= da - 0.01:
        cc = tuple(int(T["alert"][j] + (T["accent2"][j] - T["alert"][j]) * q) for j in range(3))
        rect_a(img, (630, base - h1, 890, base), cc, 1, 16)
        v = p0 + (p1 - p0) * q
        text_a(img, (760, base - h1 - 60), f"₹{v:.1f}" if q >= 1 else f"₹{int(v)}", F("anton", 96), cc, 1, "mm", shadow=8)
        text_a(img, (760, base + 50), "TODAY", F("disp", 40, "Black"), MUTED, q, "mm")
        if q >= 1:
            ca = back(clamp((t - da - 0.55) / 0.4)); s = "−97%"
            f = F("anton", int(88 * clamp(ca, 0, 1.2))) if ca > 0.05 else None
            if f: rect_a(img, (585, 640, 935, 780), T["alert"], clamp((t - da - 0.55) / 0.2), 24); text_a(img, (760, 710), s, f, WHITE, 1, "mm")
    else:
        rect_a(img, (630, base - 4, 890, base), (70, 70, 60), a, 2)
    rect_a(img, (150, base, W - 150, base + 4), (120, 110, 80), a)
    u = ease(clamp((t - ua) / 1.2))
    if t >= ua:
        text_a(img, (W / 2, 1100), sc.get("ulabel", ""), F("disp", 38, "Black"), MUTED, clamp((t - ua) / 0.3), "mm")
        rect_a(img, (120, 1150, W - 120, 1210), (40, 38, 30), 0.9, 30)
        u0, u1 = sc["u0"], sc["u1"]; v = u0 + (u1 - u0) * u
        rect_a(img, (120, 1150, 120 + max(30, (W - 240) * v / u1), 1210), T["accent"], 1, 30)
        text_a(img, (W / 2, 1270), f"{u0} GB  →  {v:.1f} GB", F("anton", 64), WHITE, clamp((t - ua) / 0.3), "mm", shadow=6)
    for i, ln in enumerate(sc.get("lines", [])):
        rise_line(img, ln, W / 2, 1380 + i * 70, fit_font("disp", 58, ln, W - 120, "Bold"), t - ua - 1.4)
    chrome(img, tg, a)

def shop_icon(w, qr=0.0, lit=0.0, seed=0):
    h = int(w * 0.9); im = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    st = 6; aw = h * 0.3
    for j in range(st):
        x0 = j * w / st; col = (T["accent"] if j % 2 == 0 else (240, 236, 224)) if lit > 0.5 else ((120, 100, 50) if j % 2 == 0 else (110, 108, 100))
        d.polygon([(x0, 0), (x0 + w / st, 0), (x0 + w / st + 2, aw), (x0 - 2, aw)], fill=col + (255,))
    d.rectangle([w * 0.06, aw, w * 0.94, h - 2], fill=(46, 40, 30, 255) if lit > 0.5 else (34, 32, 28, 255))
    d.rectangle([w * 0.06, h * 0.68, w * 0.94, h * 0.76], fill=(80, 64, 40, 255))
    if qr > 0:
        s = int(w * 0.38 * clamp(back(qr), 0, 1.2))
        if s > 4: im.alpha_composite(qr_img(15, s, seed), (int(w / 2 - s / 2), int(aw + (h * 0.66 - aw) / 2 - s / 2 + 4)))
    return im

def sc_qrshops(img, sc, t, D, tg, k):
    """A town of stalls; QR stickers pop from the centre outward (no card machine needed)."""
    a = ease(clamp(t / 0.4)); qa = sc.get("qr_at", 1.0); ca = sc.get("count_at", qa + 2.4)
    cols, rows, cw = 6, 4, 150; gx = W / 2 - cols * (cw + 14) / 2; gy = 340
    for r_ in range(rows):
        for c in range(cols):
            dist = math.hypot(c - (cols - 1) / 2, (r_ - (rows - 1) / 2) * 1.1)
            q = clamp((t - qa - dist * 0.32) / 0.35)
            ic = shop_icon(cw, q, q, seed=r_ * cols + c)
            paste_a(img, ic, (gx + c * (cw + 14), gy + r_ * (cw * 0.9 + 18)), a * (0.55 + 0.45 * (q > 0)))
    if t >= ca:
        cq = clamp((t - ca) / 0.3); p = ease(clamp((t - ca) / 1.0)); v = 5 + 5 * p
        rect_a(img, (W / 2 - 330, 975, W / 2 + 330, 1125), (14, 40, 26), cq * 0.95, 28, T["accent2"], 3)
        text_a(img, (W / 2, 1030), f"5 LAKH → {v:.0f} LAKH", F("anton", 84), WHITE, cq, "mm", shadow=6)
        text_a(img, (W / 2, 1095), "PAYTM MERCHANTS · SEPT → NOV 2016", F("inter", 28, "Bold"), T["accent2"], cq, "mm")
    caption(img, sc, t, D, 1190)
    chrome(img, tg, a)

def sc_network(img, sc, t, D, tg, k):
    """UPI: every bank on the left, every app on the right, joined through one switch in the middle."""
    a = ease(clamp(t / 0.4)); la = sc.get("link_at", 1.6); hx, hy = W / 2, 690
    banks, apps = sc.get("banks", []), sc.get("apps", [])
    ys = [400 + i * 145 for i in range(5)]
    d = ImageDraw.Draw(img); lp = ease(clamp((t - la) / 0.9))
    for side, items in ((0, banks), (1, apps)):
        for i, lab in enumerate(items):
            y = ys[i]; x0 = 70 if side == 0 else W - 70 - 300
            ex = x0 + 300 if side == 0 else x0
            if lp > 0:
                x2 = ex + (hx - ex) * lp; y2 = y + (hy - y) * lp
                d.line([ex, y, x2, y2], fill=T["accent2"] + (200,), width=4)
                if lp >= 1:
                    for j in range(2):
                        f = ((tg * 0.9 + i * 0.37 + j * 0.5 + side * 0.2) % 1.0)
                        f = f if side == 0 else 1 - f
                        px = ex + (hx - ex) * f; py = y + (hy - y) * f
                        d.ellipse([px - 7, py - 7, px + 7, py + 7], fill=T["accent"] + (255,))
            q = ease(clamp((t - 0.2 - i * 0.1 - side * 0.3) / 0.4))
            first = (side == 0 and i == 0)
            rect_a(img, (x0, y - 50, x0 + 300, y + 50), (40, 34, 20) if first else (26, 26, 24), q * 0.95, 20,
                   T["accent"] if (first or lp > 0) else (90, 90, 84), 3)
            f = fit_font("disp" if not first else "anton", 44 if not first else 50, lab, 270, "Black" if not first else None)
            text_a(img, (x0 + 150, y), lab, f, WHITE if (first or lp > 0) else MUTED, q, "mm")
    text_a(img, (225, 330), "BANKS", F("mono", 28), MUTED, a, "mm"); text_a(img, (W - 225, 330), "APPS", F("mono", 28), MUTED, a, "mm")
    g = ease(clamp((t - la + 0.3) / 0.6))
    if g > 0:
        glow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        ImageDraw.Draw(glow).ellipse([hx - 170, hy - 170, hx + 170, hy + 170], fill=T["accent"] + (int(120 * g),))
        img.alpha_composite(glow.filter(ImageFilter.GaussianBlur(40)))
        rr = 105 * clamp(back((t - la + 0.3) / 0.6), 0, 1.15)
        d = ImageDraw.Draw(img); d.ellipse([hx - rr, hy - rr, hx + rr, hy + rr], fill=(24, 20, 10, 255), outline=T["accent"] + (255,), width=6)
        text_a(img, (hx, hy - 6), sc.get("hub", "UPI"), F("anton", int(86 * clamp(rr / 105, 0, 1))), T["accent"], g, "mm", shadow=6)
    caption(img, sc, t, D, 1160)
    chrome(img, tg, a)

def sc_share(img, sc, t, D, tg, k):
    """Market share bars; the highlighted app pulses; a chip explains the fall."""
    a = ease(clamp(t / 0.4)); ba = sc.get("bars_at", 0.5); ha = sc.get("hl_at", ba + 1.6); cha = sc.get("chip_at", ha + 1.2)
    text_a(img, (W / 2, 330), typed(sc.get("kicker", ""), prog(t, 0.1, 0.5)), F("mono", 32), T["accent"], 1, "mm", shadow=4)
    x0, xm = 330, W - 150; sc_max = 50.0
    for i, (lab, v) in enumerate(sc.get("bars", [])):
        y = 470 + i * 150; q = ease(clamp((t - ba - i * 0.25) / 0.8)); hl = (lab == sc.get("hl"))
        col = T["alert"] if (hl and t >= ha) else (T["accent"] if i < 2 else (120, 116, 100))
        text_a(img, (x0 - 24, y), lab, fit_font("disp", 50, lab, 260, "Black"), WHITE if (not hl or t < ha) else T["alert"], clamp((t - ba - i * 0.25) / 0.3), "rm")
        bw = (xm - x0) * v / sc_max * q
        rect_a(img, (x0, y - 42, x0 + max(8, bw), y + 42), col, clamp((t - ba - i * 0.25) / 0.3), 14)
        text_a(img, (x0 + bw + 20, y), f"{v * q:.1f}%", F("anton", 60), WHITE, clamp((t - ba - i * 0.25) / 0.3), "lm", shadow=4)
        if hl and t >= ha:
            pa = 0.5 + 0.5 * math.sin((t - ha) * 6)
            rect_a(img, (x0 - 290, y - 58, xm + 40, y + 58), None, 0.5 + 0.5 * pa, 20, T["alert"], 4)
    if t >= cha:
        q = back(clamp((t - cha) / 0.45)); s = sc.get("chip", "")
        f = fit_font("disp", 50, s, W - 220, "Black"); w = ImageDraw.Draw(img).textlength(s, font=f)
        rect_a(img, (W / 2 - w / 2 - 34, 1060, W / 2 + w / 2 + 34, 1160), T["alert"], clamp((t - cha) / 0.2), 26)
        text_a(img, (W / 2, 1110), s, f, WHITE, clamp((t - cha) / 0.2), "mm")
    for i, ln in enumerate(sc.get("lines", [])):
        rise_line(img, ln, W / 2, 1260 + i * 70, fit_font("disp", 48, ln, W - 120, "Bold"), t - cha - 0.5)
    chrome(img, tg, a)

R.SCENE_FN.update({"scanpay": sc_scanpay, "keys": sc_keys, "pricefall": sc_pricefall, "qrshops": sc_qrshops,
                   "network": sc_network, "share": sc_share})


# ---------------------------------------------------------------- reel 019: peacekeeping
def _heli(d, x, y, sc_, col, rot):
    d.ellipse([x - 60 * sc_, y - 22 * sc_, x + 40 * sc_, y + 22 * sc_], fill=col)
    d.polygon([(x + 30 * sc_, y - 6 * sc_), (x + 120 * sc_, y - 14 * sc_), (x + 120 * sc_, y - 2 * sc_), (x + 30 * sc_, y + 8 * sc_)], fill=col)
    d.line([x + 118 * sc_, y - 30 * sc_, x + 118 * sc_, y + 6 * sc_], fill=col, width=max(2, int(4 * sc_)))
    d.line([x - 10 * sc_, y - 22 * sc_, x - 10 * sc_, y - 36 * sc_], fill=col, width=max(2, int(5 * sc_)))
    L = 110 * sc_ * abs(math.cos(rot)); d.line([x - 10 * sc_ - L, y - 38 * sc_, x - 10 * sc_ + L, y - 38 * sc_], fill=col, width=max(2, int(5 * sc_)))
    d.line([x - 60 * sc_, y + 30 * sc_, x + 30 * sc_, y + 30 * sc_], fill=col, width=max(2, int(4 * sc_)))

def sc_airlift(img, sc, t, D, tg, k):
    """Korea 1953: helicopters lift troops from ships at sea straight to the demilitarised zone (no road through the country)."""
    d = ImageDraw.Draw(img); top, bot = 300, 1060
    q = clamp(t / 0.5)
    rect_a(img, (60, top, W - 60, bot), (8, 18, 30), 0.85 * q, 26, T["accent"], 2)
    sea_x = 330
    d.rectangle([62, top + 2, sea_x, bot - 2], fill=(14, 40, 70, int(255 * q)))
    for j in range(9):
        y = top + 50 + j * 80; ph = math.sin(tg * 2 + j)
        d.arc([80 + 10 * ph, y, 300 + 10 * ph, y + 30], 200, 340, fill=(80, 140, 200, int(200 * q)), width=3)
    land = [(sea_x, top + 2), (W - 62, top + 2), (W - 62, bot - 2), (sea_x, bot - 2)]
    d.polygon(land, fill=(26, 40, 32, int(255 * q)))
    dz = W - 260
    for y in range(top + 20, bot - 20, 34): d.line([dz, y, dz, y + 18], fill=T["alert"] + (int(255 * q),), width=6)
    text_a(img, (dz, top + 40), "DMZ", F("anton", 52), T["alert"], q, "mm", shadow=6)
    text_a(img, (196, bot - 40), "SHIPS", F("mono", 28), (180, 210, 240), q, "mm")
    text_a(img, ((sea_x + dz) / 2, bot - 40), "NO PASSAGE BY ROAD", F("mono", 28), T["alert"], clamp((t - 1.2) / 0.5), "mm")
    for j in range(3):
        y = top + 170 + j * 220
        d.polygon([(110, y), (290, y), (270, y + 40), (130, y + 40)], fill=(150, 160, 170, int(255 * q)))
        d.rectangle([170, y - 34, 230, y], fill=(150, 160, 170, int(255 * q)))
    la = sc.get("lift_at", 1.0)
    for j in range(5):
        p = ((t - la) / 3.2 - j * 0.22) % 1.3
        if t < la or p > 1: continue
        x = 200 + (dz - 140 - 200) * ease_io(p); y = top + 170 + (j % 3) * 220 - 80 - 120 * math.sin(p * math.pi) + 60 * (j // 3)
        _heli(d, x, y, 0.75, (230, 236, 240, 255), tg * 30 + j)
    ca = sc.get("count_at", 2.0)
    if t > ca:
        rect_a(img, (dz - 150, top + 280, dz + 150, top + 560), (60, 20, 16), 0.9 * clamp((t - ca) / 0.4), 18, T["alert"], 3)
        text_a(img, (dz, top + 360), "POW", F("mono", 34), T["alert"], clamp((t - ca) / 0.4), "mm")
        for j in range(6):
            for i2 in range(5):
                xx, yy = dz - 110 + i2 * 55, top + 410 + j * 22
                d.ellipse([xx, yy, xx + 14, yy + 14], fill=(230, 210, 190, int(255 * clamp((t - ca - (j * 5 + i2) * 0.02) / 0.2))))
    caption(img, sc, t, D, 1130)
    chrome(img, tg)

def sc_medal(img, sc, t, D, tg, k):
    """A generic gallantry medal (not a reproduction of any real design) swinging in on its ribbon."""
    cx, cy = W / 2, 640; q = back(clamp((t - 0.2) / 0.8)); a = clamp((t - 0.2) / 0.4)
    glow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(glow).ellipse([cx - 360, cy - 360, cx + 360, cy + 300], fill=(255, 190, 90, int(120 * a)))
    img.alpha_composite(glow.filter(ImageFilter.GaussianBlur(90)))
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    d.polygon([(cx - 90, 220), (cx + 90, 220), (cx + 70, 470), (cx - 70, 470)], fill=(150, 40, 60, 255))
    d.rectangle([cx - 20, 220, cx + 20, 470], fill=(110, 26, 44, 255))
    d.rectangle([cx - 100, 470, cx + 100, 500], fill=(190, 150, 70, 255))
    r = 190; my = 700
    d.ellipse([cx - r, my - r, cx + r, my + r], fill=(176, 120, 60, 255), outline=(240, 200, 120, 255), width=10)
    d.ellipse([cx - r + 34, my - r + 34, cx + r - 34, my + r - 34], outline=(120, 76, 34, 255), width=6)
    for j in range(8):
        an = j * math.pi / 4 + math.pi / 8
        d.line([cx + 40 * math.cos(an), my + 40 * math.sin(an), cx + 120 * math.cos(an), my + 120 * math.sin(an)], fill=(240, 200, 120, 255), width=10)
    d.ellipse([cx - 40, my - 40, cx + 40, my + 40], fill=(240, 200, 120, 255))
    sh = int(255 * (0.25 + 0.25 * math.sin(tg * 3)))
    d.chord([cx - r + 10, my - r + 10, cx + r - 10, my + r - 10], 200, 250, fill=(255, 240, 200, sh // 3))
    ang = 8 * math.sin(t * 2.2) * math.exp(-t * 0.6)
    lay = lay.rotate(ang, center=(cx, 220), resample=Image.BICUBIC)
    s = clamp(q, 0.3, 1.1)
    if s != 1:
        lay = lay.resize((int(W * s), int(H * s)), Image.LANCZOS)
        off = (int(cx - cx * s), int(220 - 220 * s)); tmp = Image.new("RGBA", (W, H), (0, 0, 0, 0)); tmp.alpha_composite(lay.crop((max(0, -off[0]), 0, max(0, -off[0]) + W, H)) if off[0] < 0 else lay, (max(0, off[0]), max(0, off[1]))); lay = tmp
    paste_a(img, lay, (0, 0), a)
    caption(img, sc, t, D, 1130)
    chrome(img, tg)

R.SCENE_FN.update({"airlift": sc_airlift, "medal": sc_medal})


# ---------------------------------------------------------------- reel 020: who pays, who serves
def sc_split(img, sc, t, D, tg, k):
    """Two tall columns compared: each {flags, label, value, frac, color: accent|alert|gold, sub}. Bars grow, numbers count up."""
    chrome(img, tg)
    text_a(img, (W / 2, 300), sc.get("title", ""), fit_font("disp", 78, sc.get("title", ""), W - 120, "Black"), WHITE, clamp(t / 0.3), "mm", shadow=8)
    text_a(img, (W / 2, 384), typed(sc.get("kicker", ""), prog(t, 0.2, 0.8)), F("mono", 30), T["accent2"], 1, "mm")
    cols = sc["cols"]; ats = sc.get("col_at", [0.6 + i * 1.6 for i in range(len(cols))])
    base, top = 1500, 640; cw = 330
    for i, c in enumerate(cols):
        cx = W / 2 + (i - (len(cols) - 1) / 2) * 460; a = clamp((t - ats[i]) / 0.3); g = ease(clamp((t - ats[i] - 0.2) / 1.2))
        if a <= 0: continue
        col = {"accent": T["accent"], "alert": T["alert"], "gold": T["accent2"]}.get(c.get("color", "accent"), T["accent"])
        rect_a(img, (cx - cw / 2, top, cx + cw / 2, base), (10, 16, 26), 0.85 * a, 22, col, 2)
        h = (base - top - 40) * c["frac"] * g
        rect_a(img, (cx - cw / 2 + 20, base - 20 - max(8, h), cx + cw / 2 - 20, base - 20), col, 0.9 * a, 14)
        val = c["value"]
        try:
            num = float(val.replace(",", "").replace("%", "")); dec = len(val.replace("%", "").split(".")[1]) if "." in val else 0
            shown = f"{num * g:,.{dec}f}" + ("%" if val.endswith("%") else "")
        except ValueError:
            shown = val
        vy = max(top + 90, min(base - 90, base - 20 - h - 70))
        text_a(img, (cx, vy), shown, fit_font("anton", 110, val + "0", cw + 60), WHITE, a, "mm", shadow=10)
        text_a(img, (cx, base + 60), c["label"], fit_font("disp", 50, c["label"], cw + 100, "Black"), col, a, "mm")
        if c.get("sub"): text_a(img, (cx, base + 120), c["sub"], fit_font("inter", 34, c["sub"], cw + 110, "SemiBold"), MUTED, a, "mm")
        fl = c.get("flags", [])
        if fl:
            fw = min(96, int((cw + 80) / len(fl)) - 10); x0 = cx - (len(fl) * (fw + 10) - 10) / 2
            for j, code in enumerate(fl): paste_a(img, R.flag(code, fw), (x0 + j * (fw + 10), top - fw * 0.7 - 30), a)
    if sc.get("note"):
        na = sc.get("note_at", D * 0.75); text_a(img, (W / 2, 1730), sc["note"], fit_font("disp", 52, sc["note"], W - 120, "Black"), T["accent2"], clamp((t - na) / 0.4), "mm", shadow=8)

def sc_ledger(img, sc, t, D, tg, k):
    """Rows: [code, name, pay_label, pay_frac, men_label, men_frac] with two bars each: share of the bill vs soldiers sent."""
    chrome(img, tg)
    text_a(img, (80, 300), sc.get("title", ""), fit_font("disp", 76, sc.get("title", ""), W - 160, "Black"), WHITE, clamp(t / 0.3), shadow=6)
    text_a(img, (84, 392), typed(sc.get("kicker", ""), prog(t, 0.2, 0.8)), F("mono", 28), T["accent2"], 1)
    hx = [560, 840]; text_a(img, (hx[0], 470), "PAYS", F("mono", 30), T["accent2"], clamp(t / 0.4), "lm"); text_a(img, (hx[1], 470), "SOLDIERS", F("mono", 30), T["accent"], clamp(t / 0.4), "lm")
    rows = sc["rows"]; ats = sc.get("row_at", [0.5 + i * (D * 0.55) / len(rows) for i in range(len(rows))])
    for i, (code, name, pl, pf, ml, mf) in enumerate(rows):
        a = clamp((t - ats[i]) / 0.3); g = ease(clamp((t - ats[i] - 0.1) / 0.9)); y = 520 + i * 230
        if a <= 0: continue
        hl = i in sc.get("hl", [])
        rect_a(img, (50, y, W - 50, y + 200), (8, 13, 22), 0.85 * a, 20, T["alert"] if hl else None, 3)
        paste_a(img, R.flag(code, 110), (80, y + 30), a)
        text_a(img, (80, y + 160), name, fit_font("inter", 34, name, 400, "SemiBold"), WHITE, a, "lm")
        text_a(img, (hx[0], y + 60), pl, F("anton", 64), T["accent2"], a, "lm")
        rect_a(img, (hx[0], y + 120, hx[0] + max(6, 240 * pf * g), y + 150), T["accent2"], a, 6)
        text_a(img, (hx[1], y + 60), ml, F("anton", 64), WHITE, a, "lm")
        rect_a(img, (hx[1], y + 120, hx[1] + max(6, 180 * mf * g), y + 150), T["accent"], a, 6)
    if sc.get("note"):
        na = sc.get("note_at", D * 0.8); text_a(img, (W / 2, 520 + len(rows) * 230 + 40), sc["note"], fit_font("disp", 50, sc["note"], W - 120, "Black"), T["alert"], clamp((t - na) / 0.4), "mm", shadow=8)

R.SCENE_FN.update({"split": sc_split, "ledger": sc_ledger})


# ---------------------------------------------------------------- reel 020: Cipla (light "pharma" theme)
INKD = (22, 30, 40); TEAL = (0, 140, 130); SAFF = (240, 120, 20); GRN = (19, 136, 8); REDC = (214, 48, 60)

def card(img, box, a=1.0, r=28, fill=(255, 255, 255), outline=None):
    """White card with a soft drop shadow (light themes)."""
    if a <= 0: return
    x0, y0, x1, y1 = [int(v) for v in box]
    sh = Image.new("RGBA", (x1 - x0 + 80, y1 - y0 + 80), (0, 0, 0, 0))
    ImageDraw.Draw(sh).rounded_rectangle([40, 52, x1 - x0 + 40, y1 - y0 + 52], r, fill=(30, 50, 60, int(60 * a)))
    img.alpha_composite(sh.filter(ImageFilter.GaussianBlur(18)), (x0 - 40, y0 - 40))
    rect_a(img, (x0, y0, x1, y1), fill, a, r, outline or (220, 228, 230), 2)

def pill(w, h, c1, c2, band=None, label=None):
    """Horizontal capsule image."""
    K = 2; im = Image.new("RGBA", (w * K, h * K), (0, 0, 0, 0)); d = ImageDraw.Draw(im); r = h * K // 2
    d.rounded_rectangle([0, 0, w * K - 1, h * K - 1], r, fill=c1 + (255,))
    half = Image.new("RGBA", im.size, (0, 0, 0, 0)); ImageDraw.Draw(half).rounded_rectangle([0, 0, w * K - 1, h * K - 1], r, fill=c2 + (255,))
    mask = Image.new("L", im.size, 0); ImageDraw.Draw(mask).rectangle([w * K // 2, 0, w * K, h * K], fill=255)
    im.paste(half, (0, 0), mask)
    if band: d.rectangle([w * K // 2 - 8 * K, 0, w * K // 2 + 8 * K, h * K], fill=band + (255,))
    d.rounded_rectangle([0, 0, w * K - 1, h * K - 1], r, outline=(255, 255, 255, 200), width=3 * K)
    d.rounded_rectangle([r * 0.6, h * K * 0.16, w * K * 0.42, h * K * 0.3], h * K // 10, fill=(255, 255, 255, 120))
    im = im.resize((w, h), Image.LANCZOS)
    if label:
        d = ImageDraw.Draw(im); f = fit_font("disp", int(h * 0.36), label, w - h, "Black")
        d.text((w / 2, h / 2), label, font=f, fill=(255, 255, 255, 255), anchor="mm")
    return im

def sc_l_hook(img, sc, t, D, tg, k):
    """David vs Goliath: a small India-coloured capsule faces five 'Big Pharma' towers, then knocks them off balance."""
    base = 1520; hit = sc.get("hit_at", 2.4)
    shake = 0
    if t > hit: shake = 14 * math.exp(-(t - hit) * 2.5) * math.sin((t - hit) * 40)
    lean = clamp((t - hit) / 1.2) * 4
    for i in range(5):
        x = 470 + i * 112; h = 560 + (i * 137) % 220; a = clamp((t - 0.1 * i) / 0.4)
        lay = Image.new("RGBA", (130, h + 20), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
        d.rectangle([5, 10, 120, h + 19], fill=(84, 98, 118, 255)); d.rectangle([5, 10, 120, 40], fill=(62, 74, 92, 255))
        for r_ in range(int((h - 60) / 54)):
            for c in range(3): d.rectangle([20 + c * 34, 60 + r_ * 54, 40 + c * 34, 90 + r_ * 54], fill=(200, 216, 232, 255) if (r_ + c + i) % 4 else (255, 214, 120, 255))
        lay = lay.rotate(-lean * (1 + i * 0.2), center=(65, h + 20), resample=Image.BICUBIC, expand=False)
        paste_a(img, lay, (x + shake, base - h - 20), a)
    rect_a(img, (470, base - 4, 1040, base + 8), (62, 74, 92), clamp(t / 0.4))
    ba = clamp((t - 0.6) / 0.4)
    rect_a(img, (520, 1110, 1000, 1190), (40, 50, 64), ba * 0.95, 16)
    text_a(img, (760, 1150), "BIG PHARMA", F("anton", 64), (255, 255, 255), ba, "mm")
    p = pill(300, 120, SAFF, GRN, band=(255, 255, 255))
    if t < hit - 0.9:
        x, y, ang = 250, base - 70 + 6 * math.sin(tg * 3), 0
    else:
        q = clamp((t - (hit - 0.9)) / 0.9); x = 250 + 200 * ease(q); y = base - 70 - 260 * math.sin(q * math.pi) * (1 - q * 0.3); ang = -360 * ease(q)
        if t > hit: x, y, ang = 450 - 30 * clamp((t - hit) / 0.5), base - 70, 0
    pr = p.rotate(ang, expand=True, resample=Image.BICUBIC)
    paste_a(img, pr, (x - pr.width / 2, y - pr.height / 2), clamp(t / 0.3))
    text_a(img, (250, base + 70), "1 INDIAN COMPANY", F("disp", 34, "Black"), SAFF, clamp((t - 0.8) / 0.4), "mm")
    for i, (s, col) in enumerate(sc.get("title", [])):
        ta = sc.get("title_at", 0.6) + i * 0.35; q = back(clamp((t - ta) / 0.45))
        text_a(img, (80, 330 + i * 140), s, F("anton", int(130 * clamp(q, 0.3, 1.1))), T.get(col, INKD) if col != "WHITE" else INKD, clamp((t - ta) / 0.25), shadow=6)
    chrome(img, tg)

def sc_l_pricetag(img, sc, t, D, tg, k):
    """A swinging paper price tag with the year-2000 price."""
    q = back(clamp((t - 0.2) / 0.7)); a = clamp((t - 0.2) / 0.3)
    ang = 10 * math.sin(t * 2.4) * math.exp(-t * 0.5)
    w, h = 760, 430; lay = Image.new("RGBA", (w + 200, h + 300), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    ox, oy = 100, 160
    d.line([ox + w / 2 - 260, 0, ox + 70, oy + h / 2], fill=(150, 120, 80, 255), width=6)
    d.polygon([(ox, oy + h / 2), (ox + 120, oy), (ox + w, oy), (ox + w, oy + h), (ox + 120, oy + h)], fill=(255, 236, 200, 255), outline=(200, 160, 100, 255))
    d.ellipse([ox + 50, oy + h / 2 - 22, ox + 94, oy + h / 2 + 22], fill=(246, 248, 245, 255), outline=(200, 160, 100, 255), width=4)
    f = fit_font("anton", 170, sc["price"], w - 220); d.text((ox + 160, oy + 160), sc["price"], font=f, fill=REDC + (255,), anchor="lm")
    d.text((ox + 165, oy + 320), sc.get("per", "PER PATIENT · PER YEAR"), font=F("disp", 40, "Black"), fill=INKD + (255,), anchor="lm")
    lay = lay.rotate(ang, center=(ox + w / 2 - 260, 0), resample=Image.BICUBIC)
    s = clamp(q, 0.4, 1.1); lay = lay.resize((int(lay.width * s), int(lay.height * s)), Image.LANCZOS)
    paste_a(img, lay, (W / 2 - lay.width / 2 + 100 * s, 430), a)
    caption(img, sc, t, D, 1150)
    chrome(img, tg)

def sc_l_pills(img, sc, t, D, tg, k):
    """Three separate medicines slide together into one pill."""
    names = sc.get("names", ["STAVUDINE", "LAMIVUDINE", "NEVIRAPINE"]); cols = [((90, 140, 220), (60, 110, 200)), ((240, 170, 40), (226, 140, 20)), ((120, 190, 120), (80, 160, 90))]
    ma = sc.get("merge_at", 2.5); m = ease(clamp((t - ma) / 0.9))
    for i in range(3):
        a = clamp((t - 0.3 - i * 0.35) / 0.3)
        y0 = 520 + i * 230; y = y0 + (750 - y0) * m
        x = W / 2 + (i - 1) * 40 * (1 - m)
        p = pill(420, 150, *cols[i], label=names[i])
        paste_a(img, p, (x - 210, y - 75), a * (1 - clamp((t - ma - 0.7) / 0.3)))
    if t > ma + 0.6:
        q = back(clamp((t - ma - 0.6) / 0.6)); s = clamp(q, 0.3, 1.15)
        p = pill(int(560 * s), int(200 * s), TEAL, (0, 110, 104), label="3-IN-1")
        glow = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ImageDraw.Draw(glow).ellipse([W / 2 - 380, 520, W / 2 + 380, 980], fill=TEAL + (int(70 * clamp(q, 0, 1)),))
        img.alpha_composite(glow.filter(ImageFilter.GaussianBlur(60)))
        paste_a(img, p, (W / 2 - p.width / 2, 750 - p.height / 2), 1)
    caption(img, sc, t, D, 1150)
    chrome(img, tg)

def sc_l_slash(img, sc, t, D, tg, k):
    """Old price struck through, new price counts down, then the discount stamp and the 'less than $1 a day' chip."""
    card(img, (90, 330, W - 90, 1060), clamp(t / 0.3))
    text_a(img, (W / 2, 400), sc.get("kicker", ""), F("mono", 32), TEAL, clamp(t / 0.3), "mm")
    text_a(img, (W / 2, 520), sc.get("old_label", "USA PRICE"), F("disp", 36, "Bold"), R.MUTED, clamp(t / 0.3), "mm")
    text_a(img, (W / 2, 620), sc["old"], F("anton", 130), (150, 158, 166), clamp(t / 0.3), "mm")
    sa = sc.get("slash_at", 1.0); q = ease(clamp((t - sa) / 0.4))
    if q > 0:
        d = ImageDraw.Draw(img); d.line([W / 2 - 300, 650, W / 2 - 300 + 600 * q, 590], fill=REDC + (255,), width=14)
    na = sc.get("new_at", 1.6); g = ease(clamp((t - na) / 1.2))
    if t > na:
        o, n = float(sc["old"].replace("$", "").replace(",", "")), float(sc["new"].replace("$", "").replace(",", ""))
        v = o + (n - o) * g
        text_a(img, (W / 2, 760), sc.get("new_label", "CIPLA OFFER"), F("disp", 36, "Bold"), TEAL, clamp((t - na) / 0.3), "mm")
        text_a(img, (W / 2, 890), f"${v:,.0f}", F("anton", 190), TEAL, clamp((t - na) / 0.3), "mm", shadow=6)
    st = sc.get("stamp_at", 3.2)
    if t > st:
        q = back(clamp((t - st) / 0.4)); s = clamp(q, 0.3, 1.2)
        lay = Image.new("RGBA", (520, 190), (0, 0, 0, 0)); ld = ImageDraw.Draw(lay)
        ld.rounded_rectangle([6, 6, 514, 184], 26, outline=REDC + (255,), width=10); ld.text((260, 95), sc.get("stamp", "−96.6%"), font=F("anton", 110), fill=REDC + (255,), anchor="mm")
        lay = lay.rotate(-8, expand=True, resample=Image.BICUBIC); lay = lay.resize((int(lay.width * s), int(lay.height * s)), Image.LANCZOS)
        paste_a(img, lay, (W - 120 - lay.width, 1000 - lay.height / 2), clamp((t - st) / 0.15))
    ca = sc.get("chip_at", 4.2)
    if t > ca:
        q = clamp((t - ca) / 0.4); s = sc.get("chip", "LESS THAN $1 A DAY"); f = F("disp", 56, "Black")
        w = ImageDraw.Draw(img).textlength(s, font=f)
        rect_a(img, (W / 2 - w / 2 - 40, 1150, W / 2 + w / 2 + 40, 1250), SAFF, q, 50)
        text_a(img, (W / 2, 1200), s, f, (255, 255, 255), q, "mm")
    for i, ln in enumerate(sc.get("lines", [])):
        text_a(img, (W / 2, 1340 + i * 70), typed(ln, prog(t, 1.0 + i * 0.6, 0.7)), fit_font("disp", 50, ln, W - 140, "Bold"), INKD, 1, "mm")
    chrome(img, tg)

def lock(d, x, y, s, closed, col):
    d.rounded_rectangle([x - 50 * s, y, x + 50 * s, y + 80 * s], 12 * s, fill=col + (255,))
    if closed: d.arc([x - 34 * s, y - 60 * s, x + 34 * s, y + 20 * s], 180, 360, fill=col + (255,), width=int(14 * s))
    else: d.arc([x - 34 * s + 40 * s, y - 70 * s, x + 34 * s + 40 * s, y + 10 * s], 180, 330, fill=col + (255,), width=int(14 * s))
    d.ellipse([x - 10 * s, y + 25 * s, x + 10 * s, y + 45 * s], fill=(255, 255, 255, 255))

def sc_l_law(img, sc, t, D, tg, k):
    """India's patent law: the medicine itself could not be patented, only the method. Then the 'PIRATE?' stamp."""
    for i, (title, sub, closed, col) in enumerate(sc["cards"]):
        col = tuple(col)
        ca = sc.get("card_at", [0.4, 1.8])[i]; a = clamp((t - ca) / 0.4); y0 = 340 + i * 420
        if a <= 0: continue
        card(img, (90, y0, W - 90, y0 + 370), a)
        lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); lock(ImageDraw.Draw(lay), 220, y0 + 130, 1.2, closed, col); img.alpha_composite(lay)
        text_a(img, (340, y0 + 110), title, fit_font("disp", 56, title, W - 480, "Black"), INKD, a)
        for j, ln in enumerate(sub): text_a(img, (342, y0 + 200 + j * 56), ln, fit_font("inter", 40, ln, W - 480, "SemiBold"), col, a)
    pa = sc.get("pirate_at", D * 0.65)
    if t > pa:
        q = back(clamp((t - pa) / 0.4)); s = clamp(q, 0.3, 1.2)
        lay = Image.new("RGBA", (640, 200), (0, 0, 0, 0)); ld = ImageDraw.Draw(lay)
        ld.rounded_rectangle([6, 6, 634, 194], 26, outline=REDC + (255,), width=10); ld.text((320, 100), sc.get("stamp", "“PIRATE?”"), font=F("anton", 110), fill=REDC + (255,), anchor="mm")
        lay = lay.rotate(6, expand=True, resample=Image.BICUBIC); lay = lay.resize((int(lay.width * s), int(lay.height * s)), Image.LANCZOS)
        paste_a(img, lay, (W / 2 - lay.width / 2, 1250 - lay.height / 2), clamp((t - pa) / 0.15))
        if sc.get("stamp_sub"): text_a(img, (W / 2, 1420), sc["stamp_sub"], fit_font("inter", 38, sc["stamp_sub"], W - 160, "SemiBold"), R.MUTED, clamp((t - pa - 0.4) / 0.4), "mm")
    chrome(img, tg)

def sc_l_court(img, sc, t, D, tg, k):
    """39 company blocks line up against one country; on drop_at they topple and fade."""
    text_a(img, (W / 2, 340), sc.get("title", ""), fit_font("disp", 62, sc.get("title", ""), W - 140, "Black"), INKD, clamp(t / 0.3), "mm")
    text_a(img, (W / 2, 420), typed(sc.get("kicker", ""), prog(t, 0.2, 0.7)), F("mono", 30), TEAL, 1, "mm")
    da = sc.get("drop_at", D * 0.6); n = sc.get("n", 39)
    for i in range(n):
        r_, c = divmod(i, 8); x = 150 + c * 105; y = 520 + r_ * 110
        a = clamp((t - 0.4 - i * 0.03) / 0.2)
        if t > da:
            q = clamp((t - da - (i % 8) * 0.05) / 0.6); y += 500 * q * q; a *= 1 - q
        if a <= 0: continue
        rect_a(img, (x, y, x + 86, y + 90), (84, 98, 118), a, 10)
        for wy in range(2):
            for wx in range(3): rect_a(img, (x + 12 + wx * 24, y + 16 + wy * 30, x + 26 + wx * 24, y + 36 + wy * 30), (200, 216, 232), a, 2)
    if t > 0.8:
        a = clamp((t - 0.8) / 0.4); card(img, (300, 1100, 780, 1240), a)
        text_a(img, (540, 1170), sc.get("vs", "vs SOUTH AFRICA"), F("disp", 48, "Black"), INKD, a, "mm")
    if t > da + 0.5:
        q = back(clamp((t - da - 0.5) / 0.5)); a = clamp((t - da - 0.5) / 0.3)
        text_a(img, (W / 2, 1350), sc.get("result", "CASE DROPPED"), F("anton", int(130 * clamp(q, 0.3, 1.1))), TEAL, a, "mm", shadow=6)
        text_a(img, (W / 2, 1460), sc.get("date", ""), F("mono", 36), R.MUTED, a, "mm")
    chrome(img, tg)

def sc_l_chart(img, sc, t, D, tg, k):
    """Price per patient per year falling: bars with labels."""
    text_a(img, (W / 2, 340), sc.get("title", ""), fit_font("disp", 60, sc.get("title", ""), W - 140, "Black"), INKD, clamp(t / 0.3), "mm")
    text_a(img, (W / 2, 420), typed(sc.get("kicker", ""), prog(t, 0.2, 0.7)), F("mono", 30), TEAL, 1, "mm")
    card(img, (90, 480, W - 90, 1420), clamp(t / 0.3))
    bars = sc["bars"]; mx = max(b[1] for b in bars); ats = sc.get("bar_at", [0.6 + i * 1.2 for i in range(len(bars))])
    base = 1280; top = 600; bw = 200
    for i, (lab, v, vs) in enumerate(bars):
        x = 200 + i * 270; g = ease(clamp((t - ats[i]) / 0.9)); a = clamp((t - ats[i]) / 0.3)
        if a <= 0: continue
        h = max(10, (base - top) * v / mx * g)
        rect_a(img, (x, base - h, x + bw, base), REDC if i == 0 else TEAL, a, 14)
        text_a(img, (x + bw / 2, base - h - 50), vs, F("anton", 70), REDC if i == 0 else TEAL, a, "mm")
        text_a(img, (x + bw / 2, base + 60), lab, F("disp", 46, "Black"), INKD, a, "mm")
    if sc.get("note"):
        na = sc.get("note_at", D * 0.75); text_a(img, (W / 2, 1520), sc["note"], fit_font("disp", 52, sc["note"], W - 140, "Black"), SAFF, clamp((t - na) / 0.4), "mm")
    chrome(img, tg)

def sc_l_donut(img, sc, t, D, tg, k):
    """Donut share with the India flag at the centre."""
    cx, cy, r = W / 2, 760, 330; g = ease(clamp((t - 0.6) / 1.6)); a = clamp(t / 0.3)
    card(img, (90, 330, W - 90, 1190), a)
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(226, 232, 236, int(255 * a)))
    d.pieslice([cx - r, cy - r, cx + r, cy + r], -90, -90 + 360 * sc["share"] * g, fill=SAFF + (int(255 * a),))
    d.ellipse([cx - r * 0.62, cy - r * 0.62, cx + r * 0.62, cy + r * 0.62], fill=(255, 255, 255, int(255 * a)))
    img.alpha_composite(lay)
    paste_a(img, R.flag("IN", 150), (cx - 75, cy - 150), a)
    text_a(img, (cx, cy + 70), f"{round(sc['share'] * 100 * g)}%", F("anton", 120), SAFF, a, "mm")
    caption(img, sc, t, D, 1290)
    chrome(img, tg)

def person_icon(d, x, y, s, col):
    d.ellipse([x - 14 * s, y, x + 14 * s, y + 28 * s], fill=col + (255,))
    d.rounded_rectangle([x - 22 * s, y + 32 * s, x + 22 * s, y + 80 * s], 14 * s, fill=col + (255,))

def sc_l_people(img, sc, t, D, tg, k):
    """People on treatment: a grid of figures that light up from the old number to the new one, with a counter."""
    a = clamp(t / 0.3); card(img, (90, 330, W - 90, 1130), a)
    n0, n1 = sc["from"], sc["to"]; g = ease(clamp((t - sc.get("grow_at", 1.0)) / 2.2)); v = n0 + (n1 - n0) * g
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    total = int(round(n1)); lit = v
    for i in range(total + 3):
        r_, c = divmod(i, 7); x = 210 + c * 110; y = 380 + r_ * 140
        if y > 1050: break
        col = TEAL if i < int(lit) else (214, 222, 226)
        if i < int(round(n0)): col = (0, 110, 104)
        person_icon(d, x, y, 1.0, col)
    paste_a(img, lay, (0, 0), a)
    text_a(img, (W / 2, 1230), f"{v:.1f} MILLION", F("anton", 140), TEAL, clamp((t - 0.6) / 0.3), "mm", shadow=6)
    for i, ln in enumerate(sc.get("lines", [])):
        text_a(img, (W / 2, 1360 + i * 66), typed(ln, prog(t, 1.2 + i * 0.6, 0.7)), fit_font("disp", 48, ln, W - 140, "Bold"), INKD, 1, "mm")
    chrome(img, tg)

R.SCENE_FN.update({"l_hook": sc_l_hook, "l_pricetag": sc_l_pricetag, "l_pills": sc_l_pills, "l_slash": sc_l_slash, "l_law": sc_l_law,
                   "l_court": sc_l_court, "l_chart": sc_l_chart, "l_donut": sc_l_donut, "l_people": sc_l_people})


# ---------------------------------------------------------------- reel 022: weapon material left over (punch format)
def atom(img, cx, cy, r, tg, a, col):
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    for j in range(3):
        e = Image.new("RGBA", (int(r * 2.4), int(r * 2.4)), (0, 0, 0, 0)); ImageDraw.Draw(e).ellipse([r * 0.2, r * 0.85, r * 2.2, r * 1.55], outline=col + (230,), width=max(4, r // 30))
        e = e.rotate(j * 60 + tg * 12, resample=Image.BICUBIC); lay.alpha_composite(e, (int(cx - r * 1.2), int(cy - r * 1.2)))
        ang = tg * (2.2 + j * 0.7) + j * 2.1; ex, ey = r * math.cos(ang), r * 0.35 * math.sin(ang)
        rot = math.radians(-(j * 60 + tg * 12)); px, py = cx + ex * math.cos(rot) - ey * math.sin(rot), cy + ex * math.sin(rot) + ey * math.cos(rot)
        d.ellipse([px - r * 0.07, py - r * 0.07, px + r * 0.07, py + r * 0.07], fill=(255, 255, 255, 255))
    g = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ImageDraw.Draw(g).ellipse([cx - r * 0.5, cy - r * 0.5, cx + r * 0.5, cy + r * 0.5], fill=col + (200,))
    img.alpha_composite(g.filter(ImageFilter.GaussianBlur(r // 4))); d.ellipse([cx - r * 0.18, cy - r * 0.18, cx + r * 0.18, cy + r * 0.18], fill=col + (255,))
    paste_a(img, lay, (0, 0), a)

def sc_n_hook(img, sc, t, D, tg, k):
    """Frame one is already loud: crossed-out bombs number, then the 'material left' reveal."""
    atom(img, W / 2, 1060, 230, tg, 1.0, T["accent"])
    text_a(img, (W / 2, 330), sc.get("top", ""), fit_font("anton", 150, sc.get("top", ""), W - 120), WHITE, 1, "mm", shadow=10)
    q = ease(clamp((t - 0.25) / 0.35)); d = ImageDraw.Draw(img)
    if q > 0: d.line([150, 370, 150 + (W - 300) * q, 290], fill=T["alert"] + (255,), width=18)
    text_a(img, (W / 2, 450), sc.get("top_sub", ""), F("hindi", 64), MUTED, 1, "mm", shadow=6)
    ra = sc.get("reveal_at", 2.0)
    if t > ra:
        q = back(clamp((t - ra) / 0.5))
        text_a(img, (W / 2, 620), sc.get("big", ""), fit_font("anton", int(190 * clamp(q, 0.3, 1.1)), sc.get("big", ""), W - 100), T["accent"], clamp((t - ra) / 0.2), "mm", shadow=12)
        text_a(img, (W / 2, 760), sc.get("big_sub", ""), F("hindi", 66), WHITE, clamp((t - ra - 0.2) / 0.3), "mm", shadow=8)
    chrome(img, tg)

def cylinder(img, x, y0, y1, w, frac, col, a, label, val):
    rect_a(img, (x - w / 2, y0, x + w / 2, y1), (20, 24, 26), 0.85 * a, 30, col, 3)
    h = (y1 - y0 - 16) * frac
    rect_a(img, (x - w / 2 + 8, y1 - 8 - h, x + w / 2 - 8, y1 - 8), col, 0.85 * a, 24)
    text_a(img, (x, y1 - 8 - h - 60), val, F("anton", 84), WHITE, a, "mm", shadow=8)
    text_a(img, (x, y1 + 56), label, fit_font("disp", 44, label, w + 140, "Black"), col, a, "mm")

def sc_n_stock(img, sc, t, D, tg, k):
    text_a(img, (W / 2, 330), sc.get("kicker", ""), F("mono", 34), T["accent2"], clamp(t / 0.2), "mm")
    g = ease(clamp((t - 0.2) / 1.4)); tot = sc["total"]
    text_a(img, (W / 2, 460), f"{tot * g:,.0f} TONNES", F("anton", 140), WHITE, 1, "mm", shadow=10)
    for i, (lab, v, col) in enumerate(sc["parts"]):
        a = clamp((t - 0.6 - i * 0.4) / 0.3); cylinder(img, W / 2 + (i - 0.5) * 420, 640, 1210, 300, v / tot * g, T[col], a, lab, f"{v * g:,.0f} t")
    chrome(img, tg)

def bomb_icon(d, x, y, s, col):
    d.ellipse([x - 22 * s, y - 22 * s, x + 22 * s, y + 22 * s], fill=col + (255,)); d.rectangle([x - 6 * s, y - 34 * s, x + 6 * s, y - 20 * s], fill=col + (255,))
    d.line([x, y - 34 * s, x + 10 * s, y - 44 * s], fill=(255, 200, 80, 255), width=max(2, int(3 * s)))

def sc_n_math(img, sc, t, D, tg, k):
    """8 kg = 1 bomb, then a field of bombs and a counter racing past today's arsenal."""
    a = clamp(t / 0.2)
    rect_a(img, (90, 290, W - 90, 520), (16, 20, 22), 0.85 * a, 26, T["accent"], 2)
    text_a(img, (W / 2, 360), sc.get("eq1", ""), F("anton", 80), WHITE, a, "mm"); text_a(img, (W / 2, 460), sc.get("eq2", ""), F("anton", 60), MUTED, a, "mm")
    ca = sc.get("count_at", 2.5); g = ease(clamp((t - ca) / 2.0))
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    n = int(100 * g)
    for i in range(100):
        r_, c = divmod(i, 10); col = T["alert"] if i < 10 else T["accent"]
        if i < n: bomb_icon(d, 150 + c * 87, 610 + r_ * 56, 0.85, col)
    paste_a(img, lay, (0, 0), 1)
    if t > ca:
        v = sc["count"] * g
        text_a(img, (W / 2, 1280), f"≈ {v:,.0f}", F("anton", 120), T["accent"], clamp((t - ca) / 0.3), "mm", shadow=10)
    if t > ca + 2.3:
        text_a(img, (W / 2, 1180), sc.get("vs", ""), F("disp", 40, "Black"), T["alert"], clamp((t - ca - 2.3) / 0.4), "mm")
    chrome(img, tg)

def sc_n_flagstat(img, sc, t, D, tg, k):
    a = clamp(t / 0.2); q = back(clamp(t / 0.5))
    paste_a(img, R.flag(sc["code"], int(300 * clamp(q, 0.3, 1.1))), (W / 2 - 150 * clamp(q, 0.3, 1.1), 330), a)
    text_a(img, (W / 2, 640), sc.get("big", ""), fit_font("anton", 170, sc.get("big", ""), W - 120), WHITE, a, "mm", shadow=10)
    text_a(img, (W / 2, 770), sc.get("sub", ""), fit_font("disp", 50, sc.get("sub", ""), W - 140, "Black"), MUTED, clamp((t - 0.4) / 0.3), "mm")
    ra = sc.get("reveal_at", 1.8)
    if t > ra:
        q2 = back(clamp((t - ra) / 0.5)); s = sc.get("reveal", "")
        rect_a(img, (110, 880, W - 110, 1180), (16, 20, 22), 0.9 * clamp((t - ra) / 0.2), 30, T["alert"], 4)
        text_a(img, (W / 2, 990), s, fit_font("anton", int(130 * clamp(q2, 0.3, 1.1)), s, W - 280), T["alert"], clamp((t - ra) / 0.2), "mm", shadow=8)
        text_a(img, (W / 2, 1110), sc.get("reveal_sub", ""), fit_font("disp", 44, sc.get("reveal_sub", ""), W - 280, "Black"), WHITE, clamp((t - ra - 0.3) / 0.3), "mm")
    chrome(img, tg)

R.SCENE_FN.update({"n_hook": sc_n_hook, "n_stock": sc_n_stock, "n_math": sc_n_math, "n_flagstat": sc_n_flagstat})


# ---------------------------------------------------------------- reel 024: America restarts bomb-core (pit) production
_sph = {}
def pit_sphere(r):
    """Metallic plutonium ball (cached RGBA, 2r x 2r) with a warm rim light."""
    if r in _sph: return _sph[r]
    yy, xx = np.mgrid[-r:r, -r:r].astype(np.float32) / r
    rr = np.sqrt(xx ** 2 + yy ** 2); m = rr <= 1
    z = np.sqrt(np.clip(1 - rr ** 2, 0, 1))
    L = np.clip(-0.45 * xx - 0.55 * yy + 0.7 * z, 0, 1)
    spec = np.clip(L, 0, 1) ** 18
    base = np.stack([150 + 70 * L, 152 + 64 * L, 150 + 52 * L], -1)
    rim = np.clip((rr - 0.72) / 0.28, 0, 1)[..., None] ** 2 * np.array([255, 120, 40])
    col = np.clip(base * (0.35 + 0.65 * L[..., None]) + rim * 0.9 + spec[..., None] * 255, 0, 255)
    a = (np.clip((1 - rr) * r / 1.5, 0, 1) * 255)
    im = Image.fromarray(np.dstack([col, a]).astype(np.uint8), "RGBA"); _sph[r] = im; return im

def draw_pit(img, cx, cy, r, tg, a=1.0, heat=1.0, beat=True):
    p = 0.5 + 0.5 * math.sin(tg * 7.0) if beat else 0.5
    p = max(0.0, math.sin(tg * 6.3)) ** 6 if beat else 0.3
    g = Image.new("RGBA", (W, H), (0, 0, 0, 0)); gr = r * (1.55 + 0.25 * p)
    ImageDraw.Draw(g).ellipse([cx - gr, cy - gr, cx + gr, cy + gr], fill=(255, 90, 30, int((90 + 110 * p) * heat * a)))
    img.alpha_composite(g.filter(ImageFilter.GaussianBlur(r * 0.45)))
    s = pit_sphere(int(r)); paste_a(img, s, (cx - s.width / 2, cy - s.height / 2), a)

def alarm(img, tg, s=1.0):
    """Red siren wash pulsing in from the screen edges."""
    if s <= 0: return
    p = (0.5 + 0.5 * math.sin(tg * 2 * math.pi * 1.1)) ** 2 * s
    if p < 0.02: return
    global _alarm
    try: _alarm
    except NameError:
        yy, xx = np.mgrid[0:H, 0:W]; e = np.clip(np.maximum(np.abs(xx - W / 2) / (W / 2), np.abs(yy - H / 2) / (H / 2)) - 0.55, 0, 1) / 0.45
        _alarm = (e ** 1.6 * 255).astype(np.uint8)
    lay = Image.new("RGBA", (W, H), (255, 30, 30, 0)); lay.putalpha(Image.fromarray((_alarm * (0.75 * p)).astype(np.uint8)))
    img.alpha_composite(lay)

def stamp_img(lab, size=84, col=(220, 40, 40), rot=-10):
    f = F("anton", size); tw = ImageDraw.Draw(Image.new("L", (1, 1))).textlength(lab, font=f)
    st = Image.new("RGBA", (int(tw) + 70, int(size * 1.6)), (0, 0, 0, 0)); sd = ImageDraw.Draw(st)
    sd.rounded_rectangle([6, 6, st.width - 6, st.height - 6], 12, outline=col + (240,), width=8)
    sd.text((st.width / 2, st.height / 2), lab, font=f, fill=col + (240,), anchor="mm")
    return st.rotate(rot, expand=True, resample=Image.BICUBIC)

def slam(img, st, cx, cy, t0, t, max_w=None):
    sp = clamp((t - t0) / 0.18)
    if sp <= 0: return
    s = (2.0 - 1.0 * ease(sp)) * (min(1, max_w / st.width) if max_w else 1)
    im = st.resize((int(st.width * s), int(st.height * s)), Image.LANCZOS)
    sh = 10 * max(0, 1 - (t - t0) / 0.3)
    paste_a(img, im, (cx - im.width / 2 + sh * math.sin(t * 90), cy - im.height / 2), clamp(sp * 1.5))

def sc_p_hook(img, sc, t, D, tg, k):
    """Frame one is already loud: red headline + beating plutonium heart under a siren; then 180/YEAR slams, then a NO LIMITS stamp."""
    beat = max(0.0, math.sin(tg * 6.3)) ** 6
    alarm(img, tg, 0.85)
    sh = 7 * beat
    text_a(img, (W / 2 + sh, 320), sc.get("top", ""), fit_font("anton", 112, sc.get("top", ""), W - 130), WHITE, 1, "mm", shadow=10)
    text_a(img, (W / 2 - sh, 450), sc.get("top2", ""), fit_font("anton", 132, sc.get("top2", ""), W - 90), T["alert"], 1, "mm", shadow=12)
    ra, sa = sc.get("reveal_at", 3.0), sc.get("stamp_at", 6.0)
    py = 850 - 140 * ease(clamp((t - ra) / 0.5))
    draw_pit(img, W / 2, py, int(200 + 12 * beat - 60 * ease(clamp((t - ra) / 0.5))), tg)
    if t > ra:
        g = back(clamp((t - ra) / 0.45)); s_ = clamp(g, 0.3, 1.12)
        text_a(img, (W / 2, 1010), sc.get("num", ""), F("anton", int(250 * s_)), T["accent"], clamp((t - ra) / 0.12), "mm", shadow=14)
        text_a(img, (W / 2, 1165), sc.get("num_sub", ""), F("disp", 50, "Black"), WHITE, clamp((t - ra - 0.2) / 0.2), "mm", shadow=6)
        if t < ra + 0.15: img.alpha_composite(Image.new("RGBA", (W, H), (255, 240, 200, int(140 * (1 - (t - ra) / 0.15)))))
    if t > sa: slam(img, stamp_img(sc.get("stamp", ""), 86, rot=-9), W / 2, 1310, sa, t, max_w=W - 100)
    chrome(img, tg)

def sc_p_pit(img, sc, t, D, tg, k):
    """Warhead cross-section: explosive lenses around the pit; at squeeze_at they crush inward -> flash."""
    cx, cy = W / 2, 880; sq = sc.get("squeeze_at", 5.0); u = clamp((t - sq) / 0.35)
    a = clamp(t / 0.3)
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    rc = 400
    d.ellipse([cx - rc, cy - rc, cx + rc, cy + rc], fill=(26, 30, 28, 235), outline=(120, 130, 120, 255), width=6)
    rin, rout = 205 - 80 * ease(u), 380 - 150 * ease(u); n = 24
    for i in range(n):
        a0 = 2 * math.pi * i / n + 0.03; a1 = 2 * math.pi * (i + 1) / n - 0.03
        pts = [(cx + rin * math.cos(a0), cy + rin * math.sin(a0)), (cx + rout * math.cos(a0), cy + rout * math.sin(a0)),
               (cx + rout * math.cos(a1), cy + rout * math.sin(a1)), (cx + rin * math.cos(a1), cy + rin * math.sin(a1))]
        c = (255, 140, 40) if i % 2 == 0 else (220, 100, 30)
        d.polygon(pts, fill=c + (255,))
        if t > sq - 0.6 and t < sq:   # detonators flash around the rim just before the squeeze
            if int(tg * 30 + i) % 3 == 0:
                px, py = cx + (rout + 14) * math.cos((a0 + a1) / 2), cy + (rout + 14) * math.sin((a0 + a1) / 2)
                d.ellipse([px - 9, py - 9, px + 9, py + 9], fill=(255, 255, 200, 255))
    paste_a(img, lay, (0, 0), a)
    draw_pit(img, cx, cy, int(170 - 70 * ease(u)), tg, a, heat=1 + 2 * u)
    # labels
    la = clamp((t - 0.5) / 0.4) * (1 - clamp((t - sq) / 0.3))
    text_a(img, (W / 2, 330), sc.get("label", ""), F("anton", 110), T["accent"], la, "mm", shadow=10)
    text_a(img, (W / 2, 425), sc.get("label_sub", ""), F("disp", 42, "Black"), WHITE, la, "mm", shadow=6)
    hb = clamp((t - 1.8) / 0.4) * (1 - clamp((t - sq) / 0.3))
    text_a(img, (W / 2, 1330), "▲ " + sc.get("he", "") + " ▲", F("disp", 44, "Black"), (255, 150, 60), hb, "mm", shadow=6)
    if t > sq:   # flash + shock ring + shake
        f_ = max(0, 1 - (t - sq - 0.3) / 0.9)
        ring = Image.new("RGBA", (W, H), (0, 0, 0, 0)); rr_ = 60 + 1400 * clamp((t - sq - 0.25) / 1.1)
        ImageDraw.Draw(ring).ellipse([cx - rr_, cy - rr_, cx + rr_, cy + rr_], outline=(255, 240, 200, int(220 * f_)), width=30)
        img.alpha_composite(ring.filter(ImageFilter.GaussianBlur(8)))
        if t > sq + 0.3:
            fl = max(0, 1 - (t - sq - 0.3) / 0.7); img.alpha_composite(Image.new("RGBA", (W, H), (255, 250, 235, int(255 * fl))))
        if t > sq + 0.9:
            text_a(img, (W / 2, 330), sc.get("boom1", "NUCLEAR"), F("anton", 140), T["alert"], clamp((t - sq - 0.9) / 0.2), "mm", shadow=12)
            text_a(img, (W / 2, 470), sc.get("boom2", "EXPLOSION"), fit_font("anton", 140, sc.get("boom2", "EXPLOSION"), W - 100), WHITE, clamp((t - sq - 1.0) / 0.2), "mm", shadow=12)
    chrome(img, tg)

def factory_icon(d, x, y, w, h, tg, lit=(255, 200, 80)):
    """Saw-tooth factory silhouette with two stacks; (x, y) = bottom-left."""
    teeth = 4; tw = w * 0.7 / teeth; base = y - h * 0.45
    pts = [(x, y), (x, base)]
    for i in range(teeth): pts += [(x + i * tw, base - h * 0.25), (x + (i + 1) * tw, base)]
    pts += [(x + w * 0.7, base), (x + w * 0.7, y - h * 0.55), (x + w, y - h * 0.55), (x + w, y)]
    d.polygon(pts, fill=(30, 36, 32, 255), outline=(110, 130, 110, 255))
    for sx in (x + w * 0.76, x + w * 0.9):
        d.rectangle([sx, y - h, sx + w * 0.06, y - h * 0.55], fill=(36, 42, 38, 255), outline=(110, 130, 110, 255))
    for i in range(9):
        wx = x + 30 + i * (w - 60) / 9; on = (math.sin(i * 2.3 + tg * 3) > -0.3)
        d.rectangle([wx, y - h * 0.3, wx + 34, y - h * 0.18], fill=(lit + (230,)) if on else (60, 60, 50, 255))

def sc_p_factory(img, sc, t, D, tg, k):
    a = clamp(t / 0.3)
    text_a(img, (W / 2, 300), sc.get("place", ""), F("mono", 38), T["accent2"], a, "mm", shadow=4)
    text_a(img, (W / 2, 350), sc.get("years", ""), F("mono", 32), MUTED, a, "mm")
    g = ease(clamp((t - 0.3) / 1.6))
    lo, hi = 1000 * g, 2000 * g
    text_a(img, (W / 2, 500), f"{lo:,.0f} – {hi:,.0f}", fit_font("anton", 170, "2,000 – 2,000", W - 100), T["accent"], a, "mm", shadow=12)
    text_a(img, (W / 2, 625), sc.get("big_sub", ""), F("disp", 54, "Black"), WHITE, clamp((t - 0.6) / 0.3), "mm", shadow=6)
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    for j in range(4):   # smoke puffs
        ph = (tg * 0.35 + j / 4) % 1
        for sx in (130 + 600 * 0.76, 130 + 600 * 0.9):
            r_ = 18 + 40 * ph; d.ellipse([sx + 18 - r_, 760 - 330 * ph - r_, sx + 18 + r_, 760 - 330 * ph + r_], fill=(120, 130, 120, int(110 * (1 - ph))))
    lay = lay.filter(ImageFilter.GaussianBlur(6)); d = ImageDraw.Draw(lay)
    factory_icon(d, 130, 1120, 600, 360, tg)
    d.rectangle([100, 1130, W - 60, 1150], fill=(70, 80, 72, 255))
    for i in range(14):
        x = 120 + ((tg * 160 + i * 75) % (W - 160)); d.ellipse([x - 4, 1132, x + 4, 1148], fill=(40, 44, 40, 255))
    paste_a(img, lay, (0, 0), a)
    for i in range(6):   # pits rolling out of the factory on the belt
        x = 700 + ((tg * 160 + i * 70) % 340)
        draw_pit(img, x, 1100, 26, tg + i, a * clamp((x - 700) / 40), heat=0.6, beat=False)
    chrome(img, tg)

def sc_p_years(img, sc, t, D, tg, k):
    """Year counter racing past a flat line of 'few pits', then the first new pit with its diamond stamp."""
    da = sc.get("date_at", 4.0); y0, y1 = sc.get("from", 1989), sc.get("to", 2024)
    p = ease_io(clamp((t - 0.3) / max(0.5, da - 0.8)))
    yr = int(round(y0 + (y1 - y0) * p))
    a = clamp(t / 0.3) * (1 - clamp((t - da) / 0.3))
    text_a(img, (W / 2, 420), str(yr), F("anton", 230), WHITE, a, "mm", shadow=12)
    x0, x1, gy = 110, W - 110, 900
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    d.line([x0, gy, x1, gy], fill=(80, 90, 80, 200), width=3)
    pts = [(x0, gy - 300), (x0 + 30, gy - 300), (x0 + 60, gy - 8)]
    for i in range(1, 60):
        xx = x0 + 60 + i * (x1 - x0 - 60) / 60; bump = 22 if 22 < i < 30 else 0
        pts.append((xx, gy - 8 - bump * abs(math.sin(i))))
    n = max(2, int(len(pts) * clamp(p * 1.02)))
    d.line(pts[:n], fill=T["accent"] + (255,), width=8, joint="curve")
    paste_a(img, lay, (0, 0), a)
    text_a(img, (x0, gy - 330), "1980s: THOUSANDS", F("mono", 28), MUTED, a * clamp(t / 0.6), "la")
    text_a(img, (W / 2, gy + 60), sc.get("flat", ""), F("disp", 46, "Black"), T["accent"], a * clamp((t - 1.2) / 0.4), "mm", shadow=6)
    if t > da:
        q = back(clamp((t - da) / 0.5)); cx, cy = W / 2, 800
        rd = 300 * clamp(q, 0.3, 1.1)
        dl = Image.new("RGBA", (W, H), (0, 0, 0, 0)); dd = ImageDraw.Draw(dl)
        dd.polygon([(cx, cy - rd), (cx + rd, cy), (cx, cy + rd), (cx - rd, cy)], outline=T["accent"] + (255,), width=10)
        img.alpha_composite(dl)
        draw_pit(img, cx, cy, int(150 * clamp(q, 0.3, 1.05)), tg)
        text_a(img, (W / 2, 330), sc.get("date", ""), F("anton", 130), T["alert"], clamp((t - da) / 0.2), "mm", shadow=10)
        text_a(img, (W / 2, 1180), sc.get("what", ""), fit_font("anton", 80, sc.get("what", ""), W - 120), WHITE, clamp((t - da - 0.3) / 0.3), "mm", shadow=8)
        text_a(img, (W / 2, 1270), sc.get("where", ""), F("mono", 32), T["accent2"], clamp((t - da - 0.5) / 0.3), "mm")
    chrome(img, tg)

def sc_p_ramp(img, sc, t, D, tg, k):
    """Three rising bars: pits per year targets, the last (biggest) one in red with the siren."""
    bars = sc["bars"]; ats = sc.get("bar_at", [1.0 + 2.0 * i for i in range(len(bars))]); mx = max(b[1] for b in bars)
    text_a(img, (W / 2, 310), sc.get("kicker", ""), F("mono", 38), T["accent2"], clamp(t / 0.3), "mm", shadow=4)
    base, top = 1250, 520; bw = 230
    for i, (yr, v, lab) in enumerate(bars):
        x = W / 2 + (i - 1) * 310; g = ease(clamp((t - ats[i]) / 0.8)); last = i == len(bars) - 1
        col = T["alert"] if last else T["accent"]
        rect_a(img, (x - bw / 2, top, x + bw / 2, base), (20, 24, 22), 0.6, 18, (60, 70, 60), 2)
        if g > 0:
            h = (base - top) * v / mx * g
            rect_a(img, (x - bw / 2 + 8, base - h, x + bw / 2 - 8, base - 6), col, 0.92, 14)
            text_a(img, (x, base - h - 70), f"{v * g:.0f}", F("anton", 110 if last else 92), col, clamp((t - ats[i]) / 0.2), "mm", shadow=8)
        text_a(img, (x, base + 50), yr, F("anton", 64), WHITE, clamp((t - ats[i] + 0.4) / 0.3), "mm")
        text_a(img, (x, base + 110), lab, fit_font("disp", 30, lab, 290, "Black"), MUTED, clamp((t - ats[i]) / 0.3), "mm")
    alarm(img, tg, clamp((t - ats[-1]) / 0.5))
    chrome(img, tg)

def bolt(d, x, y, s, col):
    d.polygon([(x + 8 * s, y - 40 * s), (x - 16 * s, y + 6 * s), (x, y + 6 * s), (x - 8 * s, y + 40 * s), (x + 18 * s, y - 8 * s), (x + 2 * s, y - 8 * s)], fill=col + (255,))

def sc_p_mox(img, sc, t, D, tg, k):
    """The twist: the half-built 'bombs -> electricity' plant becomes the bomb-core factory."""
    na, sa, ca = sc.get("now_at", 4.0), sc.get("stamp_at", 7.0), sc.get("cost_at", 9.0)
    a = clamp(t / 0.3)
    text_a(img, (W / 2, 300), sc.get("place", ""), fit_font("mono", 34, sc.get("place", ""), W - 120), T["accent2"], a, "mm", shadow=4)
    red = clamp((t - na) / 0.6)
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    bx0, by0, bx1, by1 = 170, 500, 910, 830
    d.rectangle([bx0, by0, bx1, by1], fill=(32, 36, 34, 255), outline=(120, 130, 120, 255), width=4)
    for i in range(6):   # unfinished: open grid at the right end
        x = bx0 + 40 + i * 120
        for j in range(2):
            y = by0 + 60 + j * 130
            c = (int(70 + 185 * red), int(70 - 30 * red), int(60 - 30 * red), 255) if i < 5 else (0, 0, 0, 0)
            if i < 5: d.rectangle([x, y, x + 80, y + 70], fill=c)
            else: d.rectangle([x, y, x + 80, y + 70], outline=(120, 130, 120, 255), width=3)
    d.line([bx1 - 40, by0, bx1 - 40, by0 - 120], fill=(200, 170, 60, 255), width=10)   # crane
    d.line([bx1 - 220, by0 - 120, bx1 + 60, by0 - 120], fill=(200, 170, 60, 255), width=10)
    d.line([bx1 - 180, by0 - 120, bx1 - 180, by0 - 40 + 10 * math.sin(tg * 2)], fill=(160, 160, 150, 255), width=3)
    paste_a(img, lay, (0, 0), a)
    # the original purpose
    wa = clamp((t - 0.6) / 0.4)
    rect_a(img, (110, 880, W - 110, 1060), (12, 40, 24), 0.9 * wa, 22, (90, 220, 120), 3)
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    bomb_icon(d, 190, 980, 1.3, (200, 200, 190)); d.line([240, 970, 290, 970], fill=(90, 220, 120, 255), width=6)
    d.polygon([(290, 958), (306, 970), (290, 982)], fill=(90, 220, 120, 255)); bolt(d, 335, 970, 1.2, (255, 220, 60))
    paste_a(img, lay, (0, 0), wa)
    text_a(img, (620, 940), sc.get("was", ""), fit_font("disp", 36, sc.get("was", ""), 560, "Black"), WHITE, wa, "mm")
    text_a(img, (620, 1000), sc.get("was2", ""), fit_font("disp", 36, sc.get("was2", ""), 560, "Black"), (130, 235, 150), wa, "mm")
    if t > na:
        q = clamp((t - na) / 0.3); d = ImageDraw.Draw(img)
        d.line([120, 890, 120 + (W - 240) * q, 1050], fill=T["alert"] + (255,), width=14)
        d.line([W - 120, 890, W - 120 - (W - 240) * q, 1050], fill=T["alert"] + (255,), width=14)
        text_a(img, (W / 2, 1140), sc.get("now", ""), fit_font("anton", 100, sc.get("now", ""), W - 120), T["alert"], clamp((t - na - 0.2) / 0.25), "mm", shadow=10)
        draw_pit(img, bx0 + 80 + 360, by0 + 165, int(60 * clamp((t - na) / 0.5)), tg, clamp((t - na) / 0.4))
    if t > sa: slam(img, stamp_img(sc.get("stamp", ""), 66, rot=-8), W / 2, 670, sa, t, max_w=W - 120)
    if t > ca:
        g = back(clamp((t - ca) / 0.45)); s_ = clamp(g, 0.3, 1.1)
        rect_a(img, (W / 2 - 330 * s_, 1290 - 85 * s_, W / 2 + 330 * s_, 1290 + 85 * s_), (40, 30, 6), 0.95, 24, T["accent"], 5)
        text_a(img, (W / 2, 1270), sc.get("cost", ""), F("anton", int(110 * s_)), T["accent"], clamp((t - ca) / 0.15), "mm", shadow=8)
        text_a(img, (W / 2, 1345), sc.get("cost_sub", ""), F("mono", 26), WHITE, clamp((t - ca - 0.2) / 0.2), "mm")
    chrome(img, tg)

def sc_p_debate(img, sc, t, D, tg, k):
    ra = sc.get("right_at", 4.0)
    for side, (lines, at, col, x0) in enumerate([(sc["left"], 0.2, T["accent2"], 70), (sc["right"], ra, T["accent"], W / 2 + 15)]):
        a = clamp((t - at) / 0.35); dx = (1 - ease(a)) * (-120 if side == 0 else 120)
        x1 = x0 + W / 2 - 85
        rect_a(img, (x0 + dx, 380, x1 + dx, 1120), (16, 20, 18), 0.92 * a, 26, col, 4)
        cx = (x0 + x1) / 2 + dx
        if side == 0: paste_a(img, R.flag("US", 150), (cx - 75, 430), a)
        elif a > 0: atom(img, cx, 500, 70, tg, a, col)
        text_a(img, (cx, 640), lines[0], fit_font("anton", 58, lines[0], x1 - x0 - 40), col, a, "mm", shadow=6)
        for j, s in enumerate(lines[1:]):
            words = s.split(); half = (len(words) + 1) // 2
            for m, part in enumerate([" ".join(words[:half]), " ".join(words[half:])]):
                text_a(img, (cx, 760 + j * 170 + m * 62), part, fit_font("disp", 48, part, x1 - x0 - 50, "Black"), WHITE, clamp((t - at - 0.3 - j * 0.6) / 0.3), "mm")
    va = clamp((t - ra) / 0.3)
    if va > 0:
        rect_a(img, (W / 2 - 60, 690, W / 2 + 60, 810), T["alert"], va, 60)
        text_a(img, (W / 2, 748), "VS", F("anton", 64), (255, 255, 255), va, "mm")
    text_a(img, (W / 2, 1180), sc.get("note", ""), fit_font("disp", 32, sc.get("note", ""), W - 140, "Medium"), MUTED, clamp((t - ra - 1.5) / 0.4), "mm")
    chrome(img, tg)

def sc_p_treaty(img, sc, t, D, tg, k):
    """The treaty paper tears in two, EXPIRED stamp, then NO LIMITS under the siren."""
    ta, sa, ba = sc.get("tear_at", 2.0), sc.get("stamp_at", 2.6), sc.get("big_at", 5.0)
    pw, ph = 760, 600; card = paper(pw, ph).copy(); d = ImageDraw.Draw(card)
    d.rectangle([0, 0, pw, 60], fill=(160, 40, 40, 255)); d.text((pw / 2, 30), "TREATY", font=F("mono", 30), fill=(250, 240, 230), anchor="mm")
    d.text((pw / 2, 170), sc.get("title", ""), font=F("anton", 120), fill=(30, 26, 22), anchor="mm")
    d.text((pw / 2, 280), sc.get("years", ""), font=F("anton", 64), fill=(90, 70, 50), anchor="mm")
    d.text((pw / 2, 360), sc.get("sub", ""), font=fit_font("disp", 34, sc.get("sub", ""), pw - 60, "Black"), fill=(60, 50, 40), anchor="mm")
    for j in range(4): d.line([60, 430 + j * 36, pw - 60 - (j * 70) % 200, 430 + j * 36], fill=(150, 135, 110), width=4)
    tq = ease(clamp((t - ta) / 0.7)); a = clamp(t / 0.3); bx, by = W / 2 - pw / 2, 330
    if tq <= 0:
        paste_a(img, card, (bx, by), a)
    else:   # zig-zag tear down the middle, halves drift apart and tilt
        m = Image.new("L", (pw, ph), 0); md = ImageDraw.Draw(m)
        zz = [(pw / 2 + (18 if j % 2 else -18), j * ph / 14) for j in range(15)]
        md.polygon([(0, 0)] + zz + [(0, ph)], fill=255)
        L_ = card.copy(); L_.putalpha(Image.fromarray(np.minimum(np.asarray(card.getchannel("A")), np.asarray(m))))
        Rm = Image.fromarray(255 - np.asarray(m)); R_ = card.copy(); R_.putalpha(Image.fromarray(np.minimum(np.asarray(card.getchannel("A")), np.asarray(Rm))))
        Lr = L_.rotate(8 * tq, expand=True, resample=Image.BICUBIC); Rr = R_.rotate(-8 * tq, expand=True, resample=Image.BICUBIC)
        paste_a(img, Lr, (bx - 90 * tq - (Lr.width - pw) / 2, by + 30 * tq - (Lr.height - ph) / 2), a)
        paste_a(img, Rr, (bx + 90 * tq - (Rr.width - pw) / 2, by + 30 * tq - (Rr.height - ph) / 2), a)
    if t > sa: slam(img, stamp_img(sc.get("stamp", ""), 70), W / 2, by + ph / 2 + 40, sa, t, max_w=W - 140)
    if t > ba:
        g = back(clamp((t - ba) / 0.5)); s_ = clamp(g, 0.3, 1.1)
        text_a(img, (W / 2, 1110), sc.get("big", ""), F("anton", int(190 * s_)), T["alert"], clamp((t - ba) / 0.15), "mm", shadow=14)
        text_a(img, (W / 2, 1260), sc.get("big_sub", ""), F("disp", 50, "Black"), WHITE, clamp((t - ba - 0.3) / 0.3), "mm", shadow=6)
        alarm(img, tg, clamp((t - ba) / 0.4))
    chrome(img, tg)

R.SCENE_FN.update({"p_hook": sc_p_hook, "p_pit": sc_p_pit, "p_factory": sc_p_factory, "p_years": sc_p_years, "p_ramp": sc_p_ramp,
                   "p_mox": sc_p_mox, "p_debate": sc_p_debate, "p_treaty": sc_p_treaty})


# ---------------------------------------------------------------- reel 025: newsroom "Reality Check" (light theme "news")
def rcol(name):
    if isinstance(name, (list, tuple)): return tuple(name)
    return {"alert": T["alert"], "amber": T.get("amber", (206, 132, 0)), "green": T.get("green", (14, 132, 78)),
            "navy": T["accent"], "WHITE": WHITE}.get(name, T["accent"])

def rc_chrome(img, tg):
    """Newsroom furniture: red REALITY CHECK badge with a live dot, hairline rule."""
    f = F("anton", 44); w = ImageDraw.Draw(Image.new("L", (1, 1))).textlength("REALITY CHECK", font=f)
    rect_a(img, (60, 118, 60 + w + 86, 190), T["alert"], 1, 10)
    p = 0.5 + 0.5 * math.sin(tg * 5)
    d = ImageDraw.Draw(img); d.ellipse([82, 142, 104, 164], fill=(255, 255, 255, int(120 + 135 * p)))
    text_a(img, (120, 154), "REALITY CHECK", f, (255, 255, 255), 1, "lm")
    text_a(img, (60, 218), "OFFICIAL DATA · VERIFIED SOURCES", F("mono", 24), MUTED, 1, "lm")
    rect_a(img, (60, 244, W - 60, 247), T["accent"], 0.9)

def verdict_banner(img, t, at, label, col, sub="", y=1265):
    if at is None or t < at: return
    g = back(clamp((t - at) / 0.4)); s_ = clamp(g, 0.2, 1.06); col = rcol(col)
    cx = W / 2; hw = (W - 120) / 2 * s_; hh = 75 * s_
    card(img, (cx - hw, y - hh, cx + hw, y + hh), clamp((t - at) / 0.15), 18, (255, 255, 255), col)
    rect_a(img, (cx - hw, y - hh, cx - hw + 230 * s_, y + hh), col, clamp((t - at) / 0.15), 18)
    text_a(img, (cx - hw + 115 * s_, y), "VERDICT", F("anton", int(46 * s_) or 1), (255, 255, 255), clamp((t - at) / 0.15), "mm")
    tx0 = cx - hw + 260 * s_; tw = 2 * hw - 290 * s_
    text_a(img, (tx0, y - (22 if sub else 0) * s_), label, fit_font("anton", int(70 * s_) or 1, label, max(10, tw)), col, clamp((t - at - 0.1) / 0.2), "lm")
    if sub: text_a(img, (tx0, y + 40 * s_), sub, fit_font("disp", int(30 * s_) or 1, sub, max(10, tw), "Bold"), MUTED, clamp((t - at - 0.2) / 0.2), "lm")

def wrap_lines(s, f, maxw):
    words = s.split(); lines = []; cur = ""
    meas = ImageDraw.Draw(Image.new("L", (1, 1)))
    for w_ in words:
        tryl = (cur + " " + w_).strip()
        if meas.textlength(tryl, font=f) <= maxw: cur = tryl
        else: lines.append(cur); cur = w_
    if cur: lines.append(cur)
    return lines

def sc_rc_hook(img, sc, t, D, tg, k):
    rc_chrome(img, tg)
    ats = sc.get("claim_at", [0.0, 1.5, 3.0]); qa = sc.get("q_at", 4.5)
    for i, (lab, col) in enumerate(sc["claims"]):
        a = 1.0 if i == 0 else clamp((t - ats[i]) / 0.3); dx = (1 - ease(a)) * 200
        y = 420 + i * 210; c = rcol(col)
        card(img, (80 + dx, y - 80, W - 80 + dx, y + 80), a, 20)
        rect_a(img, (80 + dx, y - 80, 96 + dx, y + 80), c, a, 4)
        text_a(img, (130 + dx, y), lab, fit_font("anton", 84, lab, W - 300), c, a, "lm")
        text_a(img, (W - 120 + dx, y), "?", F("anton", 90), (190, 196, 210), a, "rm")
    if t > qa:
        a = clamp((t - qa) / 0.35)
        text_a(img, (W / 2, 1110), sc.get("q", ""), fit_font("anton", 92, sc.get("q", ""), W - 120), T["accent"], a, "mm")
        rect_a(img, (W / 2 - 160 * ease(a), 1190, W / 2 + 160 * ease(a), 1196), T["alert"], a)
        text_a(img, (W / 2, 1250), "OFFICIAL DATA · IMF · GOVT SURVEYS", F("mono", 28), MUTED, clamp((t - qa - 0.3) / 0.3), "mm")
    chrome(img, tg)

def sc_rc_claim(img, sc, t, D, tg, k):
    rc_chrome(img, tg)
    c = rcol(sc.get("col", "navy")); a = clamp(t / 0.35); dy = (1 - ease(a)) * 60
    x0, x1, y0, y1 = 80, W - 80, 320 + dy, 1240 + dy
    card(img, (x0, y0, x1, y1), a, 26); rect_a(img, (x0, y0, x0 + 18, y1), c, a, 6)
    text_a(img, (x0 + 70, y0 + 80), sc.get("n", ""), F("mono", 32), c, a, "lm")
    text_a(img, (x0 + 60, y0 + 190), "“", F("anton", 220), c, 0.25 * a, "lm")
    f = F("disp", 66, "Bold"); lines = wrap_lines(sc["quote"], f, x1 - x0 - 140)
    nwords = len(sc["quote"].split()); shown = int(nwords * clamp((t - 0.3) / 1.6)) + 1; cnt = 0
    for j, ln in enumerate(lines):
        ws = ln.split(); vis = " ".join(ws[:max(0, shown - cnt)]); cnt += len(ws)
        if vis: text_a(img, (x0 + 70, y0 + 300 + j * 86), vis, f, (22, 30, 44), a, "lm")
    yb = y0 + 300 + len(lines) * 86 + 40
    q = clamp((t - 1.2) / 0.4)
    rect_a(img, (x0 + 70, yb, x0 + 70 + 220 * ease(q), yb + 4), c, q)
    text_a(img, (x0 + 70, yb + 70), sc.get("who", ""), fit_font("anton", 70, sc.get("who", ""), x1 - x0 - 140), T["accent"], q, "lm")
    text_a(img, (x0 + 70, yb + 135), sc.get("role", ""), fit_font("disp", 36, sc.get("role", ""), x1 - x0 - 140, "Bold"), MUTED, q, "lm")
    text_a(img, (x0 + 70, yb + 190), sc.get("when", ""), fit_font("mono", 28, sc.get("when", ""), x1 - x0 - 140), MUTED, clamp((t - 1.5) / 0.4), "lm")
    chrome(img, tg)

def bars_h(img, rows, x0, y0, t, at, maxv, w=560, hl=0):
    for i, (name, v, code) in enumerate(rows):
        y = y0 + i * 112; g = ease(clamp((t - at - i * 0.25) / 0.7)); a = clamp((t - at - i * 0.25) / 0.3)
        if code: paste_a(img, R.flag(code, 64), (x0, y - 30), a)
        text_a(img, (x0 + 84, y), name, F("anton", 46), (40, 48, 64), a, "lm")
        bx = x0 + 300; rect_a(img, (bx, y - 26, bx + w, y + 26), (226, 230, 238), a, 10)
        col = rcol("green") if i == hl else (150, 158, 176)
        if g > 0: rect_a(img, (bx, y - 26, bx + w * v / maxv * g, y + 26), col, a, 10)
        text_a(img, (bx + w * v / maxv * g + 18, y), f"{v * g:.1f}%", F("anton", 48), col, a, "lm")

def sc_rc_growth(img, sc, t, D, tg, k):
    rc_chrome(img, tg)
    a = clamp(t / 0.3); g = ease(clamp((t - 0.2) / 1.4))
    card(img, (80, 300, W - 80, 660), a, 24)
    text_a(img, (W / 2, 450), f"{sc['big'] * g:.1f}%", F("anton", 210), rcol("green"), a, "mm")
    text_a(img, (W / 2, 575), sc.get("big_lbl", ""), fit_font("disp", 40, sc.get("big_lbl", ""), W - 220, "Bold"), (40, 48, 64), a, "mm")
    text_a(img, (W / 2, 625), sc.get("big_src", ""), F("mono", 24), MUTED, a, "mm")
    ba = sc.get("bars_at", 3.0); qa = clamp((t - ba + 0.3) / 0.3)
    text_a(img, (90, 740), sc.get("bars_lbl", ""), fit_font("disp", 36, sc.get("bars_lbl", ""), W - 180, "Bold"), T["accent"], qa, "lm")
    bars_h(img, sc["bars"], 90, 830, t, ba, max(b[1] for b in sc["bars"]) * 1.05, w=520)
    text_a(img, (90, 1150), sc.get("bars_src", ""), fit_font("mono", 24, sc.get("bars_src", ""), W - 180), MUTED, qa, "lm")
    verdict_banner(img, t, sc.get("verdict_at"), sc.get("verdict", ""), sc.get("vcol", "alert"), sc.get("vsub", ""))
    chrome(img, tg)

def sc_rc_jobs(img, sc, t, D, tg, k):
    rc_chrome(img, tg)
    L = sc["left"]; a = clamp(t / 0.3)
    card(img, (80, 290, W - 80, 450), a, 22); rect_a(img, (80, 290, 96, 450), rcol(L[3]), a, 4)
    text_a(img, (130, 370), L[0], F("anton", 96), rcol(L[3]), a, "lm")
    text_a(img, (380, 345), L[1], F("anton", 44), (40, 48, 64), a, "lm")
    text_a(img, (380, 400), L[2], F("disp", 34, "Bold"), MUTED, a, "lm")
    ja = sc.get("jobs_at", 3.0)
    if t > ja - 0.3:
        b = clamp((t - ja + 0.3) / 0.3); g = ease(clamp((t - ja) / 1.4)); v = sc["big_from"] + (sc["big"] - sc["big_from"]) * g
        card(img, (80, 500, W - 80, 960), b, 24); rect_a(img, (80, 500, 96, 960), rcol("amber"), b, 4)
        text_a(img, (W / 2, 560), sc.get("big_lbl", ""), fit_font("disp", 36, sc.get("big_lbl", ""), W - 220, "Bold"), T["accent"], b, "mm")
        text_a(img, (W / 2, 720), f"{v:.1f}%", F("anton", 220), rcol("amber"), b, "mm")
        text_a(img, (W / 2, 860), sc.get("big_sub", ""), F("disp", 40, "Bold"), (40, 48, 64), b, "mm")
        text_a(img, (W / 2, 915), sc.get("big_src", ""), F("mono", 24), MUTED, b, "mm")
    ua = sc.get("urban_at", 6.0)
    if t > ua:
        u = back(clamp((t - ua) / 0.4)); s_ = clamp(u, 0.3, 1.08)
        card(img, (W / 2 - 330 * s_, 1060 - 65 * s_, W / 2 + 330 * s_, 1060 + 65 * s_), clamp((t - ua) / 0.15), 20)
        text_a(img, (W / 2 - 300 * s_, 1060), sc.get("urban", ""), F("anton", int(84 * s_)), T["alert"], clamp((t - ua) / 0.15), "lm")
        text_a(img, (W / 2 - 110 * s_, 1060), sc.get("urban_lbl", ""), fit_font("disp", int(30 * s_), sc.get("urban_lbl", ""), int(420 * s_), "Bold"), (40, 48, 64), clamp((t - ua) / 0.2), "lm")
    verdict_banner(img, t, sc.get("verdict_at"), sc.get("verdict", ""), sc.get("vcol", "amber"), sc.get("vsub", ""))
    chrome(img, tg)

def sc_rc_picture(img, sc, t, D, tg, k):
    rc_chrome(img, tg)
    ra, ka, pa = sc.get("rupee_at", 1.0), sc.get("rank_at", 4.0), sc.get("pc_at", 8.0)
    # 1) rupee line
    a = clamp((t - ra + 0.4) / 0.3)
    card(img, (80, 280, W - 80, 640), a, 22)
    text_a(img, (110, 320), sc.get("rupee_lbl", ""), F("disp", 34, "Bold"), T["accent"], a, "lm")
    text_a(img, (W - 110, 320), "higher = weaker rupee", F("mono", 22), MUTED, a, "rm")
    pts = sc["rupee"]; lo, hi = 82, 99; gx0, gx1, gy0, gy1 = 160, W - 180, 590, 380
    P = [(gx0 + (gx1 - gx0) * p[0] / (len(pts) - 1), gy0 + (gy1 - gy0) * (p[1] - lo) / (hi - lo)) for p in pts]
    g = clamp((t - ra) / 1.6); n = g * (len(P) - 1)
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    seg = [P[0]]
    for j in range(1, len(P)):
        if n >= j: seg.append(P[j])
        elif n > j - 1:
            f_ = n - (j - 1); seg.append((P[j - 1][0] + (P[j][0] - P[j - 1][0]) * f_, P[j - 1][1] + (P[j][1] - P[j - 1][1]) * f_)); break
    if len(seg) > 1: d.line(seg, fill=T["accent"] + (255,), width=8, joint="curve")
    paste_a(img, lay, (0, 0), a)
    for j, (x, y) in enumerate(P):
        if n >= j - 0.05:
            rec = abs(pts[j][1] - max(p[1] for p in pts)) < 1e-6; c = T["alert"] if rec else T["accent"]
            ImageDraw.Draw(img).ellipse([x - 12, y - 12, x + 12, y + 12], fill=c + (255,))
            text_a(img, (x, y - 40), f"{pts[j][1]:.2f}".rstrip("0").rstrip("."), F("anton", 40), c, 1, "mm")
            text_a(img, (x, 615), pts[j][2], fit_font("mono", 20, pts[j][2], 230), MUTED, 1, "mm")
    # 2) rank
    b = clamp((t - ka) / 0.3)
    if b > 0:
        card(img, (80, 680, W - 80, 960), b, 22)
        text_a(img, (110, 720), sc.get("rank_lbl", ""), F("disp", 34, "Bold"), T["accent"], b, "lm")
        for j, (yr, rk, note) in enumerate(sc["rank"]):
            q = back(clamp((t - ka - j * 0.5) / 0.4)); x = 260 + j * 280; c = T["alert"] if rk > 4 else rcol("green")
            if q > 0:
                rr = 62 * clamp(q, 0.3, 1.1)
                ImageDraw.Draw(img).ellipse([x - rr, 830 - rr, x + rr, 830 + rr], fill=c + (255,))
                text_a(img, (x, 830), f"#{rk}", F("anton", int(64 * clamp(q, 0.3, 1.1))), (255, 255, 255), 1, "mm")
                text_a(img, (x, 920), f"{yr} · {note}", F("mono", 22), MUTED, clamp(q, 0, 1), "mm")
            if j > 0 and q > 0:
                ImageDraw.Draw(img).line([x - 210, 830, x - 80, 830], fill=(170, 176, 190, 255), width=5)
    # 3) per capita
    c_ = clamp((t - pa) / 0.3)
    if c_ > 0:
        card(img, (80, 1000, W - 80, 1150), c_, 22)
        text_a(img, (120, 1075), sc.get("pc", ""), F("anton", 92), T["alert"], c_, "lm")
        text_a(img, (430, 1075), sc.get("pc_lbl", ""), fit_font("disp", 32, sc.get("pc_lbl", ""), W - 560, "Bold"), (40, 48, 64), c_, "lm")
    verdict_banner(img, t, sc.get("verdict_at"), sc.get("verdict", ""), sc.get("vcol", "green"), sc.get("vsub", ""))
    chrome(img, tg)

def sc_rc_score(img, sc, t, D, tg, k):
    rc_chrome(img, tg)
    text_a(img, (W / 2, 330), "THE VERDICT", F("anton", 110), T["accent"], clamp(t / 0.3), "mm")
    ats = sc.get("row_at", [0.4, 1.0, 1.6])
    for i, (claim, who, ver, col) in enumerate(sc["rows"]):
        a = clamp((t - ats[i]) / 0.3); dx = (1 - ease(a)) * 160; y = 520 + i * 230; c = rcol(col)
        card(img, (80 + dx, y - 95, W - 80 + dx, y + 95), a, 22); rect_a(img, (80 + dx, y - 95, 98 + dx, y + 95), c, a, 4)
        text_a(img, (130 + dx, y - 38), claim, fit_font("anton", 58, claim, 560), (30, 38, 54), a, "lm")
        text_a(img, (130 + dx, y + 30), who, F("mono", 28), MUTED, a, "lm")
        f = fit_font("anton", 40, ver, 300); lines = ver.split(" · ")
        for m, ln in enumerate(lines):
            text_a(img, (W - 110 + dx, y + (m - (len(lines) - 1) / 2) * 50), ln, fit_font("anton", 44, ln, 330), c, a, "rm")
    la = clamp((t - sc.get("line_at", 3.0)) / 0.4)
    text_a(img, (W / 2, 1260), sc.get("line", ""), fit_font("disp", 54, sc.get("line", ""), W - 140, "Black"), T["accent"], la, "mm")
    rect_a(img, (W / 2 - 200 * ease(la), 1310, W / 2 + 200 * ease(la), 1315), T["alert"], la)
    chrome(img, tg)

R.SCENE_FN.update({"rc_hook": sc_rc_hook, "rc_claim": sc_rc_claim, "rc_growth": sc_rc_growth, "rc_jobs": sc_rc_jobs,
                   "rc_picture": sc_rc_picture, "rc_score": sc_rc_score})


# ---------------------------------------------------------------- reel 026: ORS (light theme)
def sc_o_compare(img, sc, t, D, tg, k):
    """Two big horizontal bars on white cards (e.g. 30% vs 3.6% deaths), then an ironic stamp."""
    a = clamp(t / 0.3)
    text_a(img, (W / 2, 330), sc.get("kicker", ""), fit_font("anton", 70, sc.get("kicker", ""), W - 140), T["accent"], a, "mm")
    ats = sc.get("row_at", [0.6, 3.0]); mx = max(r[1] for r in sc["rows"])
    for i, (lab, v, vs, col) in enumerate(sc["rows"]):
        y = 560 + i * 330; b = clamp((t - ats[i] + 0.3) / 0.3); g = ease(clamp((t - ats[i]) / 0.9)); c = T.get(col, T["accent"]) if isinstance(col, str) else tuple(col)
        card(img, (80, y - 120, W - 80, y + 150), b, 26)
        text_a(img, (120, y - 70), lab, fit_font("disp", 42, lab, W - 260, "Bold"), WHITE, b, "lm")
        rect_a(img, (120, y + 10, W - 120, y + 90), (232, 238, 236), b, 16)
        if g > 0: rect_a(img, (120, y + 10, 120 + (W - 240) * max(0.04, v / mx) * g, y + 90), c, b, 16)
        text_a(img, (W - 130, y - 70), vs, F("anton", 96), c, clamp((t - ats[i] - 0.4) / 0.3), "rm")
    text_a(img, (W / 2, 1250), sc.get("src", ""), fit_font("mono", 24, sc.get("src", ""), W - 140), MUTED, a, "mm")
    sa = sc.get("stamp_at")
    if sa is not None and t > sa:
        sp = clamp((t - sa) / 0.18); s_ = 1.8 - 0.8 * ease(sp)
        f = F("anton", 72); lab = sc.get("stamp", ""); tw = ImageDraw.Draw(Image.new("L", (1, 1))).textlength(lab, font=f)
        st = Image.new("RGBA", (int(tw) + 70, 120), (0, 0, 0, 0)); sd = ImageDraw.Draw(st)
        sd.rounded_rectangle([5, 5, st.width - 5, 115], 12, outline=T["alert"] + (235,), width=8); sd.text((st.width / 2, 60), lab, font=f, fill=T["alert"] + (235,), anchor="mm")
        st = st.rotate(-7, expand=True, resample=Image.BICUBIC); st = st.resize((int(st.width * s_), int(st.height * s_)), Image.LANCZOS)
        paste_a(img, st, (W / 2 - st.width / 2, 1110 - st.height / 2), clamp(sp * 1.5))
    chrome(img, tg)

R.SCENE_FN.update({"o_compare": sc_o_compare})


# ---------------------------------------------------------------- reel 029: India-Pakistan nuclear-site list (nuclear theme)
def envelope(img, cx, cy, s, a, label="LIST OF NUCLEAR INSTALLATIONS", sealed=True):
    if a <= 0: return
    w, h = 520 * s, 330 * s
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    d.rounded_rectangle([cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2], 14, fill=(232, 222, 196, 255), outline=(150, 130, 90, 255), width=4)
    d.line([cx - w / 2, cy - h / 2, cx, cy + h * 0.05, cx + w / 2, cy - h / 2], fill=(150, 130, 90, 255), width=4)
    if sealed: d.ellipse([cx - 36 * s, cy - 6 * s, cx + 36 * s, cy + 66 * s], fill=(170, 30, 30, 255))
    d.text((cx, cy + h * 0.32), label, font=fit_font("mono", int(26 * s), label, w - 40), fill=(60, 50, 40, 255), anchor="mm")
    d.text((cx, cy - h * 0.3), "CONFIDENTIAL", font=F("anton", int(34 * s)), fill=(170, 30, 30, 255), anchor="mm")
    sh = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ImageDraw.Draw(sh).rounded_rectangle([cx - w / 2 + 12, cy - h / 2 + 18, cx + w / 2 + 12, cy + h / 2 + 18], 14, fill=(0, 0, 0, 150))
    paste_a(img, sh.filter(ImageFilter.GaussianBlur(14)), (0, 0), a); paste_a(img, lay, (0, 0), a)

def sc_np_hook(img, sc, t, D, tg, k):
    """Frame one: Wagah photo, the question in three lines; a sealed list slides between the two flags; WRONG stamp."""
    if sc.get("img"): kenburns(img, sc["img"], t, D, k)
    img.alpha_composite(Image.new("RGBA", (W, H), (0, 0, 0, 150))); shade(img)
    text_a(img, (W / 2, 330), sc.get("q1", ""), fit_font("anton", 96, sc.get("q1", ""), W - 140), WHITE, 1, "mm", shadow=10)
    text_a(img, (W / 2, 450), sc.get("q2", ""), fit_font("anton", 104, sc.get("q2", ""), W - 100), T["accent"], 1, "mm", shadow=10)
    text_a(img, (W / 2, 565), sc.get("q3", ""), fit_font("anton", 96, sc.get("q3", ""), W - 140), WHITE, 1, "mm", shadow=10)
    paste_a(img, R.flag("IN", 200), (90, 780), 1); paste_a(img, R.flag("PK", 200), (W - 290, 780), 1)
    p = 0.5 + 0.5 * math.sin(tg * 1.6)
    envelope(img, W / 2 + (p - 0.5) * 260, 1000, 0.85, 1)
    wa = sc.get("wrong_at", 5.0)
    if t > wa:
        sp = clamp((t - wa) / 0.18); s_ = 1.8 - 0.8 * ease(sp)
        f = F("anton", 150); lab = sc.get("wrong", "WRONG."); tw = ImageDraw.Draw(Image.new("L", (1, 1))).textlength(lab, font=f)
        st = Image.new("RGBA", (int(tw) + 90, 230), (0, 0, 0, 0)); sd = ImageDraw.Draw(st)
        sd.rounded_rectangle([6, 6, st.width - 6, 224], 18, outline=T["alert"] + (245,), width=12); sd.text((st.width / 2, 115), lab, font=f, fill=T["alert"] + (245,), anchor="mm")
        st = st.rotate(-8, expand=True, resample=Image.BICUBIC); st = st.resize((int(st.width * s_), int(st.height * s_)), Image.LANCZOS)
        paste_a(img, st, (W / 2 - st.width / 2, 1240 - st.height / 2), clamp(sp * 1.5))
    chrome(img, tg)

def sc_np_coord(img, sc, t, D, tg, k):
    """Calendar '1 JANUARY'; the envelope crosses from India to Pakistan and back; redacted coordinates type out."""
    a = clamp(t / 0.3)
    cx = W / 2; card(img, (cx - 230, 280, cx + 230, 700), a, 26) if False else None
    rect_a(img, (cx - 230, 280, cx + 230, 700), (240, 236, 226), a, 26)
    rect_a(img, (cx - 230, 280, cx + 230, 380), T["alert"], a, 26); rect_a(img, (cx - 230, 340, cx + 230, 380), T["alert"], a)
    text_a(img, (cx, 330), sc.get("mon", ""), F("anton", 60), (255, 255, 255), a, "mm")
    text_a(img, (cx, 545), sc.get("day", "1"), F("anton", 260), (30, 26, 22), a, "mm")
    text_a(img, (cx, 760), sc.get("sub", ""), F("anton", 64), T["accent"], clamp((t - 0.5) / 0.3), "mm", shadow=6)
    ea = sc.get("env_at", 2.0)
    if t > ea - 0.3:
        b = clamp((t - ea + 0.3) / 0.3)
        paste_a(img, R.flag("IN", 150), (70, 880), b); paste_a(img, R.flag("PK", 150), (W - 220, 880), b)
        ph = ((t - ea) / 2.4) % 2; x = 300 + (ph if ph < 1 else 2 - ph) * (W - 600)
        envelope(img, x, 960, 0.55, b)
        d = ImageDraw.Draw(img)
        for j in range(18):
            xx = 230 + j * 35
            if xx < W - 230: d.line([xx, 960, xx + 16, 960], fill=(200, 200, 190, int(120 * b)), width=3)
    ca = sc.get("coord_at", 5.0)
    if t > ca:
        for j, key in enumerate(("lat", "lon")):
            s = sc.get(key, ""); n = int(len(s) * clamp((t - ca - j * 0.5) / 0.9))
            rect_a(img, (90, 1150 + j * 110 - 45, W - 90, 1150 + j * 110 + 45), (14, 18, 14), 0.9 * clamp((t - ca - j * 0.5) / 0.2), 12, T["accent2"], 2)
            text_a(img, (120, 1150 + j * 110), s[:n], F("mono", 44), T["accent2"], 1, "lm")
    chrome(img, tg)

def sc_np_list(img, sc, t, D, tg, k):
    pw, ph = 860, 980; card_ = paper(pw, ph).copy(); d = ImageDraw.Draw(card_)
    d.rectangle([0, 0, pw, 80], fill=(150, 30, 30, 255)); d.text((pw / 2, 40), sc.get("title", ""), font=fit_font("mono", 34, sc.get("title", ""), pw - 40), fill=(250, 240, 230), anchor="mm")
    items = sc["items"]; ats = sc.get("item_at", [0.6 + 0.9 * i for i in range(len(items))])
    for i, it in enumerate(items):
        y = 150 + i * 150
        if t > ats[i]:
            q = clamp((t - ats[i]) / 0.3)
            d.text((50, y), f"{i + 1:02d}", font=F("anton", 56), fill=(120, 100, 80), anchor="lm")
            d.text((150, y - 20), it, font=fit_font("anton", 54, it, pw - 200), fill=(30, 26, 22), anchor="lm")
            d.rectangle([150, y + 26, 150 + (pw - 240) * q, y + 56], fill=(20, 20, 20, 255))
    d.text((pw / 2, ph - 60), "LAT/LONG ATTACHED · 1 JAN", font=F("mono", 30), fill=(120, 100, 80), anchor="mm")
    paste_a(img, card_, (W / 2 - pw / 2, 300), clamp(t / 0.3))
    sa = sc.get("stamp_at")
    if sa is not None and t > sa:
        sp = clamp((t - sa) / 0.18); s_ = 1.8 - 0.8 * ease(sp)
        f = F("anton", 76); lab = sc.get("stamp", ""); tw = ImageDraw.Draw(Image.new("L", (1, 1))).textlength(lab, font=f)
        st = Image.new("RGBA", (int(tw) + 70, 130), (0, 0, 0, 0)); sd = ImageDraw.Draw(st)
        sd.rounded_rectangle([5, 5, st.width - 5, 125], 12, outline=(200, 30, 30, 240), width=9); sd.text((st.width / 2, 65), lab, font=f, fill=(200, 30, 30, 240), anchor="mm")
        st = st.rotate(-10, expand=True, resample=Image.BICUBIC); st = st.resize((int(st.width * s_), int(st.height * s_)), Image.LANCZOS)
        paste_a(img, st, (W / 2 - st.width / 2, 820 - st.height / 2), clamp(sp * 1.5))
    chrome(img, tg)

def sc_np_timeline(img, sc, t, D, tg, k):
    rows = sc["rows"]; ats = sc.get("row_at", [0.5 + 1.2 * i for i in range(len(rows))])
    text_a(img, (W / 2, 320), "WAR · CRISIS · CONFLICT", F("anton", 72), T["alert"], clamp(t / 0.3), "mm", shadow=8)
    x0 = 150; rect_a(img, (x0 - 4, 420, x0 + 4, 400 + 230 * len(rows)), (90, 90, 80), clamp(t / 0.3))
    for i, (yr, ev) in enumerate(rows):
        y = 500 + i * 230; a = clamp((t - ats[i]) / 0.3); dx = (1 - ease(a)) * 120
        ImageDraw.Draw(img).ellipse([x0 - 22, y - 22, x0 + 22, y + 22], fill=T["alert"] + (int(255 * a),))
        text_a(img, (x0 + 60 + dx, y - 38), yr, F("anton", 64), WHITE, a, "lm", shadow=6)
        text_a(img, (x0 + 60 + dx, y + 30), ev, fit_font("disp", 40, ev, 560, "Black"), MUTED, a, "lm")
        ta = clamp((t - ats[i] - 0.5) / 0.3)
        if ta > 0:
            rect_a(img, (W - 330, y - 50, W - 80, y + 50), (16, 60, 30), ta, 16, (90, 220, 120), 3)
            text_a(img, (W - 205, y - 12), "✓ " if False else "LIST", F("anton", 40), (130, 240, 150), ta, "mm")
            text_a(img, (W - 205, y + 26), "EXCHANGED", F("mono", 24), (130, 240, 150), ta, "mm")
    chrome(img, tg)

def sc_np_counter(img, sc, t, D, tg, k):
    g = ease(clamp((t - 0.2) / 2.2)); n = int(round(sc["n"] * g))
    text_a(img, (W / 2, 640), str(n), F("anton", 420), T["accent"], clamp(t / 0.3), "mm", shadow=16)
    text_a(img, (W / 2, 900), sc.get("lbl", ""), fit_font("anton", 80, sc.get("lbl", ""), W - 120), WHITE, clamp((t - 0.4) / 0.3), "mm", shadow=8)
    text_a(img, (W / 2, 990), sc.get("sub", ""), fit_font("mono", 34, sc.get("sub", ""), W - 140), T["accent2"], clamp((t - 0.6) / 0.3), "mm")
    text_a(img, (W / 2, 1180), sc.get("note", ""), fit_font("disp", 44, sc.get("note", ""), W - 140, "Bold"), MUTED, clamp((t - 2.6) / 0.4), "mm")
    for j in range(min(n, 35)):   # one dot per year
        x = 120 + (j % 18) * 50; y = 1280 + (j // 18) * 50
        ImageDraw.Draw(img).ellipse([x - 14, y - 14, x + 14, y + 14], fill=T["accent"] + (230,))
    chrome(img, tg)

def sc_np_two(img, sc, t, D, tg, k):
    ra = sc.get("right_at", 4.0)
    for side, (lines, at, col, x0) in enumerate([(sc["left"], 0.2, (90, 220, 120), 70), (sc["right"], ra, T["alert"], W / 2 + 15)]):
        a = clamp((t - at) / 0.35); dx = (1 - ease(a)) * (-120 if side == 0 else 120); x1 = x0 + W / 2 - 85; cx = (x0 + x1) / 2 + dx
        rect_a(img, (x0 + dx, 380, x1 + dx, 1180), (16, 20, 18), 0.92 * a, 26, col, 4)
        if side == 0:
            ImageDraw.Draw(img).line([cx - 140, 520, cx + 140, 520], fill=col + (int(255 * a),), width=14)
        else:
            dd = ImageDraw.Draw(img); r_ = 80
            for rr in (r_, r_ * 0.6, r_ * 0.2): dd.ellipse([cx - rr, 520 - rr, cx + rr, 520 + rr], outline=col + (int(255 * a),), width=8)
        text_a(img, (cx, 700), lines[0], fit_font("anton", 70, lines[0], x1 - x0 - 40), col, a, "mm", shadow=6)
        for j, s in enumerate(lines[1:]):
            text_a(img, (cx, 830 + j * 70), s, fit_font("disp", 44, s, x1 - x0 - 50, "Black"), WHITE, clamp((t - at - 0.3 - j * 0.3) / 0.3), "mm")
    va = clamp((t - ra) / 0.3)
    if va > 0:
        rect_a(img, (W / 2 - 60, 720, W / 2 + 60, 840), T["accent"], va, 60)
        text_a(img, (W / 2, 778), "OR", F("anton", 60), (20, 20, 20), va, "mm")
    chrome(img, tg)

R.SCENE_FN.update({"np_hook": sc_np_hook, "np_coord": sc_np_coord, "np_list": sc_np_list, "np_timeline": sc_np_timeline, "np_counter": sc_np_counter, "np_two": sc_np_two})


# ---------------------------------------------------------------- reel 030: nuclear reactors in orbit (cinematic, photo-led)
AMBER = (255, 196, 92); ICE = (196, 226, 255)

def cine_bg(img, sc, t, D, k, key="bg", dark=0.45):
    p = sc.get(key)
    if not p: return
    kenburns(img, p, t, D, k)
    img.alpha_composite(Image.new("RGBA", (W, H), (0, 0, 0, int(255 * sc.get("dark", dark)))))
    shade(img)

def title_block(img, t, kicker="", big="", sub="", y=300, t0=0.0, big_col=WHITE, sub_col=None, big_size=128):
    sub_col = sub_col or T["accent"]
    a = ease(clamp((t - t0) / 0.5)); dy = 24 * (1 - a)
    if kicker:
        text_a(img, (W / 2, y), typed(kicker, prog(t, t0, 0.6)), F("mono", 30), T["accent"], 0.95, "mm", shadow=4)
    if big:
        text_a(img, (W / 2, y + 105 + dy), big, fit_font("anton", big_size, big, W - 120), big_col, a, "mm", shadow=14)
    if sub:
        b = ease(clamp((t - t0 - 0.35) / 0.5))
        text_a(img, (W / 2, y + 205 + 20 * (1 - b)), sub, fit_font("disp", 50, sub, W - 140, "Bold"), sub_col, b, "mm", shadow=8)

def glow_dot(lay, x, y, r, col, a=1.0):
    g = Image.new("RGBA", (int(r * 8), int(r * 8)), (0, 0, 0, 0)); c = r * 4
    ImageDraw.Draw(g).ellipse([c - r * 2.6, c - r * 2.6, c + r * 2.6, c + r * 2.6], fill=col + (int(110 * a),))
    g = g.filter(ImageFilter.GaussianBlur(r * 1.1)); ImageDraw.Draw(g).ellipse([c - r, c - r, c + r, c + r], fill=(255, 246, 220, int(255 * a)))
    lay.alpha_composite(g, (int(x - c), int(y - c)))

def sc_or_hook(img, sc, t, D, tg, k):
    cine_bg(img, sc, t, D, k, dark=0.18)
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    fa = sc.get("fell_at", 4.5)
    sats = [(0.10, 0.30, 1.0), (0.55, 0.22, 0.8), (0.25, 0.48, 0.9), (0.80, 0.40, 1.1), (0.40, 0.62, 0.7), (0.70, 0.12, 0.85)]
    for j, (fx, fy, sp) in enumerate(sats):
        x = ((fx + 0.035 * sp * (t + 2)) % 1.1 - 0.05) * W; y = fy * H * 0.95 + 120 + 40 * math.sin(j + t * 0.1)
        if j == 0 and t > fa: continue
        for q in range(16):
            d.line([x - (q + 1) * 9 * sp, y - (q + 1) * 2, x - q * 9 * sp, y - q * 2], fill=AMBER + (int(120 * (1 - q / 16)),), width=2)
        glow_dot(lay, x, y, 5, AMBER, clamp(t / 0.6))
    if t > fa:   # one of them drops: a fireball streak
        q = clamp((t - fa) / 1.6); e = q * q
        x0, y0 = ((0.10 + 0.035 * (fa + 2)) % 1.1 - 0.05) * W, 0.30 * H * 0.95 + 120
        x, y = x0 + 420 * e, y0 + 1000 * e
        for m in range(40):
            f = m / 40; px, py = x - (x - x0) * f * 0.5, y - (y - y0) * f * 0.5
            r_ = 16 * (1 - f) + 2
            d.ellipse([px - r_, py - r_, px + r_, py + r_], fill=(255, int(160 - 90 * f), 60, int(200 * (1 - f))))
        lay = lay.filter(ImageFilter.GaussianBlur(1.5)); glow_dot(lay, x, y, 12, (255, 140, 50))
        if q >= 1:
            fl = clamp((t - fa - 1.6) / 1.2)
            hz = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ImageDraw.Draw(hz).ellipse([x - 500, y - 160, x + 500, y + 160], fill=(255, 130, 50, int(150 * (1 - fl))))
            img.alpha_composite(hz.filter(ImageFilter.GaussianBlur(60)))
    img.alpha_composite(lay)
    title_block(img, t, sc.get("kicker", ""), sc.get("top", ""), sc.get("top2", ""), y=260, t0=0.1)
    if t > fa + 1.0:
        b = ease(clamp((t - fa - 1.0) / 0.5))
        d2 = ImageDraw.Draw(img); d2.line([W / 2 - 170 * b, 1255, W / 2 + 170 * b, 1255], fill=AMBER + (230,), width=3)
        text_a(img, (W / 2, 1320), sc.get("fell_txt", "ONE HAS ALREADY FALLEN"), F("anton", 74), WHITE, b, "mm", shadow=10)
    credit(img, sc.get("bg"), clamp(t / 0.6)); chrome(img, tg)

def sc_or_count(img, sc, t, D, tg, k):
    cine_bg(img, sc, t, D, k, dark=0.5)
    g = ease(clamp((t - 0.2) / 2.0)); n = int(round(sc["n"] * g))
    a = clamp(t / 0.4)
    text_a(img, (W / 2, 420), f"{n}", F("anton", 300), WHITE, a, "mm", shadow=16)
    if g > 0.99:
        w = ImageDraw.Draw(img).textlength(f"{n}", font=F("anton", 300))
        text_a(img, (W / 2 + w / 2 + 50, 380), sc.get("plus", ""), F("anton", 170), AMBER, clamp((t - 2.2) / 0.3), "mm", shadow=12)
    text_a(img, (W / 2, 620), sc.get("lbl", ""), fit_font("anton", 64, sc.get("lbl", ""), W - 140), WHITE, clamp((t - 0.4) / 0.4), "mm", shadow=8)
    text_a(img, (W / 2, 700), sc.get("lbl2", ""), F("disp", 46, "Bold"), AMBER, clamp((t - 0.6) / 0.4), "mm", shadow=8)
    d = ImageDraw.Draw(img); x0 = 120; step = (W - 240) / 30
    for j in range(31):
        on = j < n + 1 and g > j / 31; col = (120, 180, 255) if j == 30 else AMBER
        h = 46 if on else 20
        d.rounded_rectangle([x0 + j * step - 4, 800 - h / 2, x0 + j * step + 4, 800 + h / 2], 4, fill=(col + (235,)) if on else (255, 255, 255, 60))
    sa = sc.get("split_at", 3.0)
    for i, (who, txt, col) in enumerate(sc.get("split", [])):
        b = ease(clamp((t - sa - i * 0.7) / 0.4)); y = 1110 + i * 92; c = AMBER if col == "alert" else (120, 180, 255)
        rect_a(img, (110, y - 38, W - 110, y + 38), (8, 10, 14), 0.55 * b, 14)
        rect_a(img, (110, y - 38, 116, y + 38), c, b)
        text_a(img, (150, y), who, F("anton", 48), c, b, "lm"); text_a(img, (330, y), txt, fit_font("disp", 40, txt, W - 460, "Bold"), WHITE, b, "lm")
    if sc.get("photo_lbl"): text_a(img, (W / 2, 1600), sc["photo_lbl"], F("mono", 24), (220, 220, 210), 0.8 * a, "mm", shadow=4)
    credit(img, sc.get("bg"), a); chrome(img, tg)

def sc_or_file(img, sc, t, D, tg, k):
    cine_bg(img, sc, t, D, k, dark=0.55)
    a = draw_dossier(img, sc, t, y0=sc.get("y0", 330))
    credit(img, sc.get("bg"), a); chrome(img, tg, a)

def _map_card(sc, t, D, cw, ch, lat0, lon0, zoom, hl):
    G = R.GLOBE; g = G.render(lat0, lon0, highlight=hl, hl_alpha=0.35, dim_others=0.0)
    s_ = zoom / G.R; gs = g.resize((int(g.width * s_), int(g.height * s_)), Image.BICUBIC).filter(ImageFilter.GaussianBlur(1.2))
    card = Image.new("RGBA", (cw, ch), (6, 10, 14, 255)); card.alpha_composite(gs, (int(cw / 2 - gs.width / 2), int(ch / 2 - gs.height / 2)))
    def P(lo, la):
        p, v = G.project(np.radians([lo]), np.radians([la]), math.radians(lat0), math.radians(lon0))
        return cw / 2 + (p[0][0] - G.S / 2) * s_, ch / 2 + (p[0][1] - G.S / 2) * s_
    return card, P

def _round_paste(img, card, x, y, a=1.0, r=26, border=(255, 255, 255, 70)):
    m = Image.new("L", card.size, 0); ImageDraw.Draw(m).rounded_rectangle([0, 0, card.width - 1, card.height - 1], r, fill=int(255 * a))
    sh = Image.new("RGBA", (card.width + 80, card.height + 80), (0, 0, 0, 0)); ImageDraw.Draw(sh).rounded_rectangle([40, 50, card.width + 40, card.height + 50], r, fill=(0, 0, 0, int(160 * a)))
    img.alpha_composite(sh.filter(ImageFilter.GaussianBlur(20)), (int(x - 40), int(y - 40)))
    img.paste(card, (int(x), int(y)), Image.composite(card.getchannel("A"), Image.new("L", card.size, 0), m).point(lambda v: int(v * a)) if a < 1 else m)
    ImageDraw.Draw(img).rounded_rectangle([x, y, x + card.width, y + card.height], r, outline=border[:3] + (int(border[3] * a),), width=2)

def sc_or_debris(img, sc, t, D, tg, k):
    cine_bg(img, sc, t, D, k, dark=0.55)
    title_block(img, t, sc.get("kicker", ""), sc.get("area", ""), sc.get("area_lbl", ""), y=230, t0=0.1, big_col=WHITE, big_size=140)
    cw, ch = 900, 500; zoom = 1500 + 250 * ease_io(clamp(t / max(D, 1)))
    card, P = _map_card(sc, t, D, cw, ch, 63.0, -104.5, zoom, ["CA"])
    a0, b0 = P(-112.5, 61.6); a1, b1 = P(-96.0, 64.3)
    q = ease(clamp((t - 0.8) / 2.4)); lay = Image.new("RGBA", card.size, (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    import random; rnd = random.Random(954); s_ = zoom / R.GLOBE.R
    for j in range(int(380 * q)):
        f = rnd.random() * q; x = a0 + (a1 - a0) * f + rnd.gauss(0, (60 * (1 - f) + 20) * s_ / 4.2); y = b0 + (b1 - b0) * f + rnd.gauss(0, (50 * (1 - f) + 16) * s_ / 4.2)
        r_ = rnd.choice((2, 3, 3, 4, 5)); d.ellipse([x - r_, y - r_, x + r_, y + r_], fill=(255, 120, 60, 220))
    card.alpha_composite(lay.filter(ImageFilter.GaussianBlur(6))); card.alpha_composite(lay)
    dd = ImageDraw.Draw(card)
    for (x, y, nm, an) in ((a0, b0, "GREAT SLAVE LAKE", "rm"), (a1, b1, "BAKER LAKE", "lm")):
        if q > (0.05 if an == "rm" else 0.95):
            dd.ellipse([x - 9, y - 9, x + 9, y + 9], outline=(255, 255, 255, 255), width=3)
            dd.text((x - 18 if an == "rm" else x + 18, y + 34), nm, font=F("mono", 26), fill=(240, 240, 235), anchor=an)
    dd.text((24, ch - 24), sc.get("trail", ""), font=F("mono", 22), fill=AMBER + (230,), anchor="ld")
    _round_paste(img, card, W / 2 - cw / 2, 560, clamp((t - 0.3) / 0.5))
    ra = sc.get("rec_at", 7.0)
    if t > ra:
        b = ease(clamp((t - ra) / 0.5))
        text_a(img, (W / 2, 1170 + 20 * (1 - b)), "ONLY " + sc.get("rec", ""), F("anton", 120), AMBER, b, "mm", shadow=12)
        text_a(img, (W / 2, 1265), sc.get("rec_lbl", ""), fit_font("disp", 44, sc.get("rec_lbl", ""), W - 160, "Bold"), WHITE, b, "mm", shadow=8)
    pa = sc.get("pay_at", 12.0)
    if t > pa:
        b = ease(clamp((t - pa) / 0.5))
        text_a(img, (W / 2, 1345), sc.get("pay", ""), fit_font("mono", 28, sc.get("pay", ""), W - 140), (230, 230, 222), b, "mm", shadow=6)
    credit(img, sc.get("bg"), clamp(t / 0.6)); chrome(img, tg)

def sc_or_k1402(img, sc, t, D, tg, k):
    cine_bg(img, sc, t, D, k, dark=0.5)
    title_block(img, t, sc.get("kicker", ""), sc.get("big", ""), sc.get("sub", ""), y=230, t0=0.1)
    G = R.GLOBE; lat0, lon0 = -5.0, 32.0 + 6 * ease_io(clamp(t / max(D, 1)))
    g = G.render(lat0, lon0, highlight=["IN"], hl_alpha=0.9, dim_others=0.0)
    gr = 380; s_ = gr / G.R; gs = g.resize((int(g.width * s_), int(g.height * s_)), Image.LANCZOS)
    cx, cy = W / 2, 900; a = clamp((t - 0.3) / 0.6)
    paste_a(img, gs, (cx - gs.width / 2, cy - gs.height / 2), a)
    def P(lo, la):
        p, v = G.project(np.radians([lo]), np.radians([la]), math.radians(lat0), math.radians(lon0))
        return cx + (p[0][0] - G.S / 2) * s_, cy + (p[0][1] - G.S / 2) * s_
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    ix, iy = P(78, 22); d.text((ix + 30, iy - 30), "INDIA", font=F("mono", 26), fill=(255, 255, 255, int(230 * a)))
    hit = sc.get("hit_at", 2.0); core = sc.get("core_at", 6.0)
    for (lo, la, at_, lbl, side) in ((84, -25, hit, sc.get("hit_lbl", ""), 1), (-22, -19, core, sc.get("core_lbl", ""), -1)):
        if t > at_:
            b = clamp((t - at_) / 0.5); x, y = P(lo, la)
            rr = 14 + 50 * ((t - at_) % 1.6) / 1.6
            d.ellipse([x - rr, y - rr, x + rr, y + rr], outline=AMBER + (int(200 * (1 - ((t - at_) % 1.6) / 1.6)),), width=3)
            glow_dot(lay, x, y, 7, (255, 120, 50), b)
            tx = min(max(x, 200), W - 200); d.text((tx, y + 46), lbl, font=F("mono", 24), fill=(255, 255, 255, int(240 * b)), anchor="mm")
    if t > core:
        x0_, y0_ = P(84, -25); x1_, y1_ = P(-22, -19); q = ease(clamp((t - core + 0.6) / 1.0))
        for m in range(30):
            if m % 2: continue
            f0, f1 = m / 30 * q, (m + 1) / 30 * q
            def B(f): mx, my = (x0_ + x1_) / 2, min(y0_, y1_) + 160; return ((1 - f) ** 2 * x0_ + 2 * (1 - f) * f * mx + f * f * x1_, (1 - f) ** 2 * y0_ + 2 * (1 - f) * f * my + f * f * y1_)
            d.line([B(f0), B(f1)], fill=AMBER + (200,), width=3)
    img.alpha_composite(lay)
    credit(img, sc.get("bg"), clamp(t / 0.6)); chrome(img, tg)

def sc_or_orbit(img, sc, t, D, tg, k):
    cine_bg(img, sc, t, D, k, dark=0.28)
    wa = sc.get("warn_at", 6.0); dec = ease(clamp((t - wa) / 5.0))
    title_block(img, t, sc.get("kicker", ""), sc.get("ring", ""), "", y=250, t0=0.1, big_size=84)
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    Rr = 2600; cy0 = 700 + Rr + 60 * dec
    for m in range(0, 120, 2):
        a0 = -110 + m * 0.33; a1 = a0 + 0.33
        d.arc([W / 2 - Rr, cy0 - Rr, W / 2 + Rr, cy0 + Rr], a0 - 90 + 90, a1 - 90 + 90, fill=AMBER + (150,), width=3)
    for j in range(7):
        ang = math.radians(-90 + (-12 + j * 4 + t * 0.35) % 24 - 12 + 12 - 12)
        x = W / 2 + Rr * math.cos(ang) ; y = cy0 + Rr * math.sin(ang)
        glow_dot(lay, x, y, 6, AMBER, clamp((t - 0.6) / 0.6))
    img.alpha_composite(lay)
    ya = ease(clamp((t - 1.5) / 0.5))
    text_a(img, (W / 2, 1000), sc.get("years", ""), F("anton", 120), WHITE, ya, "mm", shadow=12)
    text_a(img, (W / 2, 1090), sc.get("years_lbl", ""), F("disp", 44, "Bold"), (220, 220, 214), ya, "mm", shadow=8)
    if t > wa:
        b = ease(clamp((t - wa) / 0.5))
        text_a(img, (W / 2, 1250), sc.get("warn", ""), fit_font("anton", 96, sc.get("warn", ""), W - 120), AMBER, b, "mm", shadow=12)
    credit(img, sc.get("bg"), clamp(t / 0.6)); chrome(img, tg)

_drops = None
def sc_or_nak(img, sc, t, D, tg, k):
    global _drops
    cine_bg(img, sc, t, D, k, dark=0.35)
    if _drops is None:
        r = np.random.default_rng(1980); n = 260
        _drops = np.stack([r.uniform(-0.1, 1.1, n), r.uniform(0.05, 0.95, n), r.uniform(0.2, 1.0, n) ** 2.5, r.uniform(0, 6.28, n)], 1)
    da = sc.get("drop_at", 3.0); q = clamp((t - da + 1.5) / 3.0)
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    for j, (x, y, z, ph) in enumerate(_drops):
        if j > len(_drops) * q: break
        px = ((x + 0.012 * (0.4 + z) * t) % 1.2 - 0.1) * W; py = y * H + 14 * math.sin(t * 0.5 + ph)
        r_ = 1.5 + 9 * z; sh = 150 + int(90 * (0.5 + 0.5 * math.sin(t * 2 + ph)))
        d.ellipse([px - r_, py - r_, px + r_, py + r_], fill=(sh, sh, min(255, sh + 15), int(150 + 100 * z)))
        if r_ > 6: d.ellipse([px - r_ * 0.45, py - r_ * 0.6, px - r_ * 0.05, py - r_ * 0.2], fill=(255, 255, 255, 220))
    img.alpha_composite(lay.filter(ImageFilter.GaussianBlur(0.8)))
    title_block(img, t, sc.get("kicker", ""), sc.get("big", ""), sc.get("sub", ""), y=230, t0=0.1)
    if t > da:
        b = ease(clamp((t - da) / 0.5))
        rect_a(img, (110, 1110, W - 110, 1320), (6, 8, 12), 0.6 * b, 20)
        text_a(img, (W / 2, 1180), sc.get("drops", ""), fit_font("anton", 88, sc.get("drops", ""), W - 260), WHITE, b, "mm", shadow=8)
        text_a(img, (W / 2, 1265), sc.get("drops_lbl", ""), fit_font("disp", 42, sc.get("drops_lbl", ""), W - 260, "Bold"), AMBER, b, "mm", shadow=6)
    credit(img, sc.get("bg"), clamp(t / 0.6)); chrome(img, tg)

def sc_or_question(img, sc, t, D, tg, k):
    cine_bg(img, sc, t, D, k, dark=0.62)
    a = ease(clamp(t / 0.5)); q = sc.get("q", ""); words = q.split(); half = (len(words) + 1) // 2
    text_a(img, (W / 2, 330 + 20 * (1 - a)), " ".join(words[:half]), fit_font("anton", 120, " ".join(words[:half]), W - 120), WHITE, a, "mm", shadow=12)
    text_a(img, (W / 2, 470 + 20 * (1 - a)), " ".join(words[half:]), fit_font("anton", 132, " ".join(words[half:]), W - 120), AMBER, a, "mm", shadow=12)
    aa = sc.get("a_at", 4.0)
    for i, key in enumerate(("a1", "a2")):
        lab, ans, col = sc[key]; b = ease(clamp((t - aa - i * 1.6) / 0.5)); y = 760 + i * 250
        c = (140, 220, 160) if col == "green" else AMBER
        rect_a(img, (90, y - 95, W - 90, y + 95), (6, 8, 12), 0.62 * b, 18)
        rect_a(img, (90, y - 95, 97, y + 95), c, b)
        text_a(img, (130, y - 38), lab, fit_font("disp", 40, lab, W - 280, "Bold"), (225, 225, 220), b, "lm")
        text_a(img, (130, y + 34), ans, fit_font("anton", 66, ans, W - 280), c, b, "lm")
    credit(img, sc.get("bg"), a); chrome(img, tg)

def sc_or_photo2(img, sc, t, D, tg, k):
    kenburns(img, sc["img"], t, D, k); at_ = sc.get("img2_at", 99); cur = sc["img"]
    if sc.get("img2") and t > at_:
        b = ease(clamp((t - at_) / 0.8)); tmp = Image.new("RGBA", (W, H)); kenburns(tmp, sc["img2"], t - at_, D - at_, k + 1)
        img.paste(Image.blend(img, tmp, b))
        cur = sc["img2"] if b > 0.5 else cur
    img.alpha_composite(Image.new("RGBA", (W, H), (0, 0, 0, int(255 * sc.get("dark", 0.35)))))
    shade(img)
    if sc.get("img2") and t > at_ + 0.4:
        caption(img, dict(sc, kicker=sc.get("kicker2", ""), big=sc.get("big2", ""), lines=sc.get("lines2", [])), t - at_ - 0.4, D - at_, sc.get("cap_y", 1110))
    elif not (sc.get("img2") and t > at_):
        caption(img, sc, t + sc.get("cap_lead", 0.0), D, sc.get("cap_y", 1110))
    credit(img, cur, clamp(t / 0.6)); chrome(img, tg)

_outro = R.SCENE_FN["outro"]
def sc_or_outro(img, sc, t, D, tg, k):
    cine_bg(img, sc, t, D, k, dark=0.5); _outro(img, sc, t, D, tg, k)

R.SCENE_FN.update({"or_outro": sc_or_outro, "or_hook": sc_or_hook, "or_count": sc_or_count, "or_file": sc_or_file, "or_debris": sc_or_debris, "or_k1402": sc_or_k1402,
                   "or_orbit": sc_or_orbit, "or_nak": sc_or_nak, "or_question": sc_or_question, "or_photo2": sc_or_photo2})

# ---------------------------------------------------------------- reel 031: Tuvalu climate-visa lottery (ocean theme, cinematic)
def _num(n): return f"{int(n):,}"

def sc_tv_hook(img, sc, t, D, tg, k):
    cine_bg(img, sc, t, D, k, dark=0.45)
    g = ease(clamp((t - 0.2) / 2.6)); A = T["accent"]
    text_a(img, (W / 2, 470), _num(sc["n"] * g), F("anton", 250), WHITE, clamp(t / 0.3), "mm", shadow=16)
    text_a(img, (W / 2, 640), sc.get("lbl", ""), fit_font("anton", 66, sc.get("lbl", ""), W - 120), WHITE, clamp((t - 0.5) / 0.4), "mm", shadow=8)
    text_a(img, (W / 2, 720), sc.get("lbl2", ""), F("disp", 46, "Bold"), A, clamp((t - 0.8) / 0.4), "mm", shadow=8)
    ea = sc.get("eq_at", 4.0)
    if t > ea:
        b = ease(clamp((t - ea) / 0.5))
        rect_a(img, (130, 1110, W - 130, 1230), (6, 10, 14), 0.6 * b, 20)
        rect_a(img, (130, 1110, 137, 1230), T["alert"], b)
        text_a(img, (W / 2 + 4, 1170), sc.get("eq", ""), fit_font("anton", 68, sc.get("eq", ""), W - 320), T["alert"], b, "mm")
    credit(img, sc.get("bg"), clamp(t / 0.6)); chrome(img, tg)

def sc_tv_globe(img, sc, t, D, tg, k):
    cine_bg(img, sc, t, D, k, dark=0.55)
    title_block(img, t, sc.get("kicker", ""), sc.get("big", ""), sc.get("sub", ""), y=230, t0=0.1, big_size=150)
    G = R.GLOBE; lat0, lon0 = -12.0, 165.0 + 10 * ease_io(clamp(t / max(D, 1)))
    g = G.render(lat0, lon0, highlight=sc.get("highlight"), hl_alpha=0.6, dim_others=0.0)
    gr = 330; s_ = gr / G.R; gs = g.resize((int(g.width * s_), int(g.height * s_)), Image.LANCZOS)
    cx, cy = W / 2, 860; a = clamp((t - 0.3) / 0.6)
    paste_a(img, gs, (cx - gs.width / 2, cy - gs.height / 2), a)
    p, v = G.project(np.radians([179.2]), np.radians([-8.5]), math.radians(lat0), math.radians(lon0))
    x, y = cx + (p[0][0] - G.S / 2) * s_, cy + (p[0][1] - G.S / 2) * s_
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    if t > 0.9:
        b = clamp((t - 0.9) / 0.5); ph = ((t - 0.9) % 1.6) / 1.6; rr = 12 + 60 * ph
        d.ellipse([x - rr, y - rr, x + rr, y + rr], outline=T["accent"] + (int(220 * (1 - ph) * b),), width=3)
        glow_dot(lay, x, y, 7, T["accent"], b)
        d.text((x + 26, y - 4), "TUVALU", font=F("mono", 28), fill=(255, 255, 255, int(240 * b)), anchor="lm")
    img.alpha_composite(lay)
    ha = sc.get("h_at", 5.0)
    if t > ha:
        b = ease(clamp((t - ha) / 0.5))
        rect_a(img, (150, 1150, W - 150, 1350), (6, 10, 14), 0.6 * b, 20)
        text_a(img, (W / 2, 1225 + 16 * (1 - b)), sc.get("h", ""), F("anton", 110), T["accent"], b, "mm", shadow=8)
        text_a(img, (W / 2, 1310), sc.get("h_lbl", ""), F("disp", 40, "Bold"), WHITE, b, "mm", shadow=6)
    credit(img, sc.get("bg"), clamp(t / 0.6)); chrome(img, tg)

def sc_tv_stat(img, sc, t, D, tg, k):
    cine_bg(img, sc, t, D, k, dark=0.5)
    a = ease(clamp((t - 0.2) / 0.5))
    text_a(img, (W / 2, 270), typed(sc.get("kicker", ""), prog(t, 0.1, 0.6)), F("mono", 30), T["accent"], 0.95, "mm", shadow=4)
    text_a(img, (W / 2, 450 + 20 * (1 - a)), sc.get("big", ""), F("anton", 230), T["accent"], a, "mm", shadow=16)
    text_a(img, (W / 2, 620), sc.get("lbl", ""), fit_font("disp", 46, sc.get("lbl", ""), W - 140, "Bold"), WHITE, a, "mm", shadow=8)
    sa = sc.get("s2_at", 5.0)
    if t > sa:
        b = ease(clamp((t - sa) / 0.5))
        ImageDraw.Draw(img).line([W / 2 - 160 * b, 760, W / 2 + 160 * b, 760], fill=(255, 255, 255, 160), width=2)
        text_a(img, (W / 2, 930 + 20 * (1 - b)), sc.get("big2", ""), F("anton", 230), T["alert"], b, "mm", shadow=16)
        text_a(img, (W / 2, 1100), sc.get("lbl2", ""), fit_font("disp", 46, sc.get("lbl2", ""), W - 140, "Bold"), WHITE, b, "mm", shadow=8)
    credit(img, sc.get("bg"), clamp(t / 0.6)); chrome(img, tg)

def sc_tv_lottery(img, sc, t, D, tg, k):
    cine_bg(img, sc, t, D, k, dark=0.58)
    text_a(img, (W / 2, 270), typed(sc.get("kicker", ""), prog(t, 0.1, 0.8)), F("mono", 30), T["accent"], 0.95, "mm", shadow=4)
    d1, d2 = sc.get("d1_at", 4.0), sc.get("d2_at", 8.0)
    if t < d1: n = 0; lbl = ""
    elif t < d2: n = sc["d1"] * ease(clamp((t - d1) / 1.4)); lbl = sc.get("d1_lbl", "")
    else: n = sc["d1"] + (sc["d2"] - sc["d1"]) * ease(clamp((t - d2) / 1.6)); lbl = sc.get("d2_lbl", "")
    a = clamp((t - d1 + 0.3) / 0.4)
    text_a(img, (W / 2, 520), _num(n), F("anton", 250), WHITE, a, "mm", shadow=16)
    text_a(img, (W / 2, 690), "REGISTRATIONS", F("anton", 60), WHITE, a, "mm", shadow=8)
    if lbl: text_a(img, (W / 2, 770), lbl, F("disp", 46, "Bold"), T["accent"], a, "mm", shadow=8)
    pop = 10643; x0, x1, y = 130, W - 130, 940
    rect_a(img, (x0, y - 18, x1, y + 18), (255, 255, 255), 0.18 * a, 18)
    fw = (x1 - x0) * min(1, n / pop)
    if fw > 4: rect_a(img, (x0, y - 18, x0 + fw, y + 18), T["alert"] if n > pop / 2 else T["accent"], 0.95 * a, 18)
    text_a(img, (x0, y + 56), "RESIDENT POPULATION 10,643 (CENSUS 2022)", F("mono", 24), (225, 225, 220), a, "lm", shadow=4)
    text_a(img, (x1, y - 50), f"{int(round(100 * n / pop))}%", F("anton", 56), WHITE, a, "rm", shadow=6)
    credit(img, sc.get("bg"), clamp(t / 0.6)); chrome(img, tg)

def sc_tv_quota(img, sc, t, D, tg, k):
    cine_bg(img, sc, t, D, k, dark=0.62)
    a = ease(clamp(t / 0.5)); qa = sc.get("q_at", 0.6); ya = sc.get("y_at", 4.0)
    text_a(img, (W / 2, 270), f"{_num(sc['total'])} WANT TO GO", F("anton", 76), WHITE, a, "mm", shadow=8)
    cols, rows = 25, 14; gx, gy = (W - 200) / (cols - 1), 36; x0, y0 = 100, 380
    n_hl = round(sc["quota"] / sc["total"] * cols * rows)
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    q = ease(clamp((t - qa) / 0.8))
    for j in range(cols * rows):
        x = x0 + (j % cols) * gx; y = y0 + (j // cols) * gy; hl = j < n_hl and q > 0
        col = T["accent"] + (int(255 * q),) if hl else (255, 255, 255, int((150 - 90 * q) * a))
        d.ellipse([x - 7, y - 16, x + 7, y - 2], fill=col); d.rounded_rectangle([x - 10, y, x + 10, y + 16], 6, fill=col)
    img.alpha_composite(lay)
    if q > 0:
        text_a(img, (W / 2, 950), f"ONLY {sc['quota']}", F("anton", 120), T["accent"], q, "mm", shadow=10)
        text_a(img, (W / 2, 1045), sc.get("q_lbl", ""), F("anton", 52), WHITE, q, "mm", shadow=6)
    if t > ya:
        b = ease(clamp((t - ya) / 0.5))
        rect_a(img, (130, 1140, W - 130, 1340), (6, 10, 14), 0.6 * b, 20)
        text_a(img, (W / 2, 1215 + 16 * (1 - b)), sc.get("yrs", ""), F("anton", 104), T["alert"], b, "mm")
        text_a(img, (W / 2, 1300), sc.get("yrs_lbl", ""), F("disp", 40, "Bold"), WHITE, b, "mm")
    credit(img, sc.get("bg"), a); chrome(img, tg)

def sc_tv_law(img, sc, t, D, tg, k):
    cine_bg(img, sc, t, D, k, dark=0.55)
    text_a(img, (W / 2, 290), typed(sc.get("kicker", ""), prog(t, 0.1, 0.5)), F("mono", 34), T["alert"], 0.95, "mm", shadow=4)
    da = sc.get("doc_at", 2.0); b = ease(clamp((t - da) / 0.7))
    if b > 0:
        cw, ch = 860, 560; card = Image.new("RGBA", (cw, ch), (236, 230, 214, 255)); cd = ImageDraw.Draw(card)
        cd.rectangle([18, 18, cw - 18, ch - 18], outline=(120, 100, 70, 255), width=2)
        cd.text((cw / 2, 80), sc.get("doc", ""), font=F("mono", 30), fill=(60, 50, 40), anchor="mm")
        cd.line([120, 120, cw - 120, 120], fill=(120, 100, 70), width=2)
        cd.text((cw / 2, 175), "SECTION 2 · THE STATE OF TUVALU", font=F("mono", 24), fill=(110, 95, 75), anchor="mm")
        cd.text((cw / 2, 300), sc.get("quote", ""), font=fit_font("disp", 64, sc.get("quote", ""), cw - 100, "Bold"), fill=(25, 25, 25), anchor="mm")
        hl = ease(clamp((t - da - 1.2) / 0.8))
        if hl > 0:
            qf = fit_font("disp", 64, sc.get("quote", ""), cw - 100, "Bold"); w_ = cd.textlength(sc.get("quote", ""), font=qf)
            ov = Image.new("RGBA", (cw, ch), (0, 0, 0, 0)); ImageDraw.Draw(ov).rectangle([cw / 2 - w_ / 2 - 10, 270, cw / 2 - w_ / 2 - 10 + (w_ + 20) * hl, 334], fill=T["accent"] + (110,))
            card = Image.alpha_composite(card, ov); cd = ImageDraw.Draw(card)
        cd.text((cw / 2, 420), "notwithstanding the impacts of climate change", font=F("disp", 34, "Bold"), fill=(80, 70, 60), anchor="mm")
        card = card.rotate(-2 * (1 - b) - 1, expand=True, resample=Image.BICUBIC)
        sh = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ImageDraw.Draw(sh).rectangle([W / 2 - cw / 2 + 20, 470, W / 2 + cw / 2 + 20, 470 + ch + 30], fill=(0, 0, 0, int(170 * b)))
        img.alpha_composite(sh.filter(ImageFilter.GaussianBlur(24)))
        paste_a(img, card, (W / 2 - card.width / 2, 440 + 60 * (1 - b)), b)
    na = sc.get("note_at", da + 2.5)
    if t > na:
        c = ease(clamp((t - na) / 0.5))
        text_a(img, (W / 2, 1150), sc.get("note", ""), fit_font("anton", 62, sc.get("note", ""), W - 120), WHITE, c, "mm", shadow=10)
    credit(img, sc.get("bg"), clamp(t / 0.6)); chrome(img, tg)

R.SCENE_FN.update({"tv_hook": sc_tv_hook, "tv_globe": sc_tv_globe, "tv_stat": sc_tv_stat, "tv_lottery": sc_tv_lottery, "tv_quota": sc_tv_quota, "tv_law": sc_tv_law})

# ---------------------------------------------------------------- reel 032: Asia Power Index 2026 (cinematic countdown)
GOOD = (120, 225, 150)

def sc_ap_hook(img, sc, t, D, tg, k):
    cine_bg(img, sc, t, D, k, dark=0.45)
    title_block(img, t, sc.get("kicker", ""), sc.get("big", ""), sc.get("sub", ""), y=300, t0=0.1, big_size=110)
    qa = sc.get("q_at", 4.0)
    if t > qa:
        b = ease(clamp((t - qa) / 0.5)); fl = R.flag("IN", 200)
        paste_a(img, fl, (W / 2 - 330, 900 - fl.height / 2), b)
        pul = 1 + 0.06 * math.sin((t - qa) * 6)
        text_a(img, (W / 2 + 120, 900), "#?", F("anton", int(240 * pul)), T["accent"], b, "mm", shadow=14)
    credit(img, sc.get("bg"), clamp(t / 0.6)); chrome(img, tg)

def sc_ap_rank(img, sc, t, D, tg, k):
    india = sc.get("cc") == "IN"
    cine_bg(img, sc, t, D, k, dark=0.5)
    a = ease(clamp(t / 0.4)); A = T["accent"]
    text_a(img, (W / 2, 280), f"RANK {sc['rank']} OF 27", F("mono", 34), A, a, "mm", shadow=4)
    text_a(img, (W / 2, 480 + 30 * (1 - a)), f"#{sc['rank']}", F("anton", 300), A if india else WHITE, a, "mm", shadow=16)
    b = ease(clamp((t - 0.45) / 0.5)); fl = R.flag(sc["cc"], 170)
    paste_a(img, fl, (W / 2 - fl.width / 2, 700 - fl.height / 2 + 20 * (1 - b)), b)
    text_a(img, (W / 2, 880), sc["name"], fit_font("anton", 140, sc["name"], W - 120), WHITE, b, "mm", shadow=12)
    g = ease(clamp((t - 0.7) / 1.4)); sv = sc["score"] * g
    text_a(img, (W / 2, 1035), f"{sv:.1f}", F("anton", 110), A if india else WHITE, b, "mm", shadow=10)
    x0, x1, y = 140, W - 140, 1135
    rect_a(img, (x0, y - 14, x1, y + 14), (255, 255, 255), 0.18 * b, 14)
    if g > 0.01: rect_a(img, (x0, y - 14, x0 + (x1 - x0) * sv / 100, y + 14), A if india else (230, 230, 230), 0.95 * b, 14)
    text_a(img, (x1, y + 44), "/ 100", F("mono", 24), (220, 220, 214), b, "rm", shadow=4)
    if sc.get("badge") and t > 2.0:
        c = ease(clamp((t - 2.0) / 0.5))
        rect_a(img, (W / 2 - 250, 1210, W / 2 + 250, 1300), A, 0.95 * c, 18)
        text_a(img, (W / 2, 1255), sc["badge"], F("anton", 62), (20, 16, 8), c, "mm")
        if sc.get("note"): text_a(img, (W / 2, 1360), sc["note"], F("disp", 44, "Bold"), WHITE, c, "mm", shadow=8)
    credit(img, sc.get("bg"), a); chrome(img, tg)

def _half(path, t, D, k, top):
    tmp = Image.new("RGBA", (W, H), (0, 0, 0, 255)); kenburns(tmp, path, t, D, k)
    return tmp.crop((0, H // 4, W, H // 4 + H // 2))

def sc_ap_top2(img, sc, t, D, tg, k):
    A = T["accent"]; ba = sc.get("b_at", 4.0)
    up = _half(sc["bg"], t, D, k, True); img.paste(up, (0, 0))
    if t > ba - 0.3:
        lo = _half(sc["bg2"], t - ba, D, k + 1, False); m = clamp((t - ba + 0.3) / 0.6)
        img.paste(Image.blend(Image.new("RGBA", lo.size, (0, 0, 0, 255)), lo, m), (0, H // 2))
    else: img.paste(Image.new("RGBA", (W, H // 2), (0, 0, 0, 255)), (0, H // 2))
    img.alpha_composite(Image.new("RGBA", (W, H), (0, 0, 0, 120)))
    shade(img)
    for (cc, nm, sv, rk), y0, t0 in ((sc["a"], 230, 0.2), (sc["b"], 230 + H // 2, ba)):
        b = ease(clamp((t - t0) / 0.5))
        if b <= 0: continue
        fl = R.flag(cc, 120); paste_a(img, fl, (110, y0 + 60 - fl.height / 2), b)
        text_a(img, (260, y0 + 20), f"#{rk}", F("anton", 90), A, b, "lm", shadow=8)
        text_a(img, (260, y0 + 120), nm, fit_font("anton", 76, nm, W - 300), WHITE, b, "lm", shadow=8)
        g = ease(clamp((t - t0 - 0.2) / 1.2))
        text_a(img, (W - 110, y0 + 20), f"{sv * g:.1f}", F("anton", 110), WHITE, b, "rm", shadow=10)
        rect_a(img, (110, y0 + 200, W - 110, y0 + 222), (255, 255, 255), 0.2 * b, 11)
        rect_a(img, (110, y0 + 200, 110 + (W - 220) * sv * g / 100, y0 + 222), A if rk == 1 else (230, 230, 230), 0.95 * b, 11)
    ga = sc.get("gap_at", 7.0)
    if t > ga:
        c = ease(clamp((t - ga) / 0.5))
        rect_a(img, (W / 2 - 300, H / 2 - 80, W / 2 + 300, H / 2 + 80), (14, 10, 4), 0.92 * c, 30, A, 4)
        text_a(img, (W / 2, H / 2 - 20), sc.get("gap", ""), F("anton", 90), A, c, "mm")
        text_a(img, (W / 2, H / 2 + 50), sc.get("gap_lbl", ""), F("disp", 36, "Bold"), WHITE, c, "mm")
    credit(img, sc["bg2"] if t > ba else sc["bg"], 1.0); chrome(img, tg)

def sc_ap_drop(img, sc, t, D, tg, k):
    cine_bg(img, sc, t, D, k, dark=0.6)
    a = ease(clamp(t / 0.4)); g = ease(clamp((t - 0.8) / 1.6)); v = sc["frm"] + (sc["to"] - sc["frm"]) * g
    text_a(img, (W / 2, 290), typed(sc.get("kicker", ""), prog(t, 0.1, 0.7)), F("mono", 30), T["accent"], 0.95, "mm", shadow=4)
    fl = R.flag("US", 150); paste_a(img, fl, (W / 2 - fl.width / 2, 400), a)
    text_a(img, (W / 2, 690), f"{v:.1f}", F("anton", 220), WHITE, a, "mm", shadow=14)
    d = ImageDraw.Draw(img)
    if g > 0:
        c = T["alert"] + (int(255 * min(1, g * 2)),); ay = 860 + 30 * g
        d.polygon([(W / 2 - 60, ay - 40), (W / 2 + 60, ay - 40), (W / 2, ay + 40)], fill=c)
    da = sc.get("big_at", 3.0)
    if t > da:
        b = ease(clamp((t - da) / 0.5))
        text_a(img, (W / 2, 1050), sc.get("big", ""), F("anton", 170), T["alert"], b, "mm", shadow=14)
        text_a(img, (W / 2, 1185), sc.get("lbl", ""), fit_font("disp", 46, sc.get("lbl", ""), W - 140, "Bold"), WHITE, b, "mm", shadow=8)
    credit(img, sc.get("bg"), a); chrome(img, tg)

def sc_ap_india(img, sc, t, D, tg, k):
    cine_bg(img, sc, t, D, k, dark=0.6)
    a = ease(clamp(t / 0.4))
    text_a(img, (W / 2, 280), typed(sc.get("kicker", ""), prog(t, 0.1, 0.6)), F("mono", 32), T["accent"], 0.95, "mm", shadow=4)
    fl = R.flag("IN", 130); paste_a(img, fl, (W / 2 - fl.width / 2, 340), a)
    ats = sc.get("c_at", [0.5, 4.0, 8.0])
    for i, (lab, val, kind) in enumerate(sc.get("cards", [])):
        b = ease(clamp((t - ats[i]) / 0.5)); y = 600 + i * 230; c = GOOD if kind == "good" else T["alert"]
        if b <= 0: continue
        dx = 120 * (1 - b)
        rect_a(img, (90 + dx, y - 90, W - 90 + dx, y + 90), (6, 8, 12), 0.66 * b, 18)
        rect_a(img, (90 + dx, y - 90, 97 + dx, y + 90), c, b)
        text_a(img, (130 + dx, y - 38), lab, F("mono", 30), (215, 215, 210), b, "lm")
        text_a(img, (130 + dx, y + 30), val, fit_font("anton", 70, val, W - 280), c, b, "lm")
    credit(img, sc.get("bg"), a); chrome(img, tg)

R.SCENE_FN.update({"ap_hook": sc_ap_hook, "ap_rank": sc_ap_rank, "ap_top2": sc_ap_top2, "ap_drop": sc_ap_drop, "ap_india": sc_ap_india})

# ---------------------------------------------------------------- reel 032: BrahMos boosted India's ranking (cinematic)
def sc_bm_hook(img, sc, t, D, tg, k):
    cine_bg(img, sc, t, D, k, dark=0.42); A = T["accent"]
    a = 1.0 if sc.get("instant") else ease(clamp(t / 0.4))
    text_a(img, (W / 2, 330 + 20 * (1 - a)), sc.get("top", ""), F("anton", 190), A, a, "mm", shadow=16)
    text_a(img, (W / 2, 480), sc.get("top2", ""), fit_font("anton", 76, sc.get("top2", ""), W - 120), WHITE, 1.0 if sc.get("instant") else clamp((t - 0.3) / 0.4), "mm", shadow=10)
    ats = sc.get("f_at", [2.0, 3.5, 5.0])
    for i, (big, lbl) in enumerate(sc.get("facts", [])):
        b = ease(clamp((t - ats[i]) / 0.45)); y = 760 + i * 190
        if b <= 0: continue
        rect_a(img, (130, y - 75, W - 130, y + 75), (6, 8, 12), 0.6 * b, 18)
        rect_a(img, (130, y - 75, 137, y + 75), A, b)
        text_a(img, (180 + 30 * (1 - b), y - 12), big, F("anton", 84), WHITE, b, "lm")
        text_a(img, (W - 170, y + 4), lbl, fit_font("disp", 34, lbl, 420, "Bold"), A, b, "rm")
    credit(img, sc.get("bg"), a); chrome(img, tg)

def _cards(img, t, cards, ats, y0=600, step=230):
    for i, (lab, val, kind) in enumerate(cards):
        b = ease(clamp((t - ats[i]) / 0.5)); y = y0 + i * step
        c = GOOD if kind == "good" else (T["alert"] if kind == "bad" else T["accent"])
        if b <= 0: continue
        dx = 120 * (1 - b)
        rect_a(img, (90 + dx, y - 90, W - 90 + dx, y + 90), (6, 8, 12), 0.66 * b, 18)
        rect_a(img, (90 + dx, y - 90, 97 + dx, y + 90), c, b)
        text_a(img, (130 + dx, y - 38), lab, F("mono", 30), (215, 215, 210), b, "lm")
        text_a(img, (130 + dx, y + 30), val, fit_font("anton", 76, val, W - 280), c, b, "lm")

def sc_bm_report(img, sc, t, D, tg, k):
    cine_bg(img, sc, t, D, k, dark=0.6); a = ease(clamp(t / 0.4))
    text_a(img, (W / 2, 280), typed(sc.get("kicker", ""), prog(t, 0.1, 0.8)), F("mono", 30), T["accent"], 0.95, "mm", shadow=4)
    fa = sc.get("flag_at")  # optional delayed flag reveal (suspense: buyer named late)
    if sc.get("flag", "IN") and (fa is None or t > fa):
        fb = a if fa is None else ease(clamp((t - fa) / 0.35)); sz = 120 if fa is None else int(120 * (1.35 - 0.35 * fb))
        fl = R.flag(sc.get("flag", "IN"), sz); paste_a(img, fl, (W / 2 - fl.width / 2, 400 - fl.height / 2), fb)
    ats = sc.get("c_at", [0.4, 3.0, 6.0]); _cards(img, t, sc.get("cards", []), ats)
    wa = sc.get("why_at", ats[-1] + 1.5)
    if t > wa:
        b = ease(clamp((t - wa) / 0.5))
        text_a(img, (W / 2, 1290), sc.get("why", ""), fit_font("disp", 44, sc.get("why", ""), W - 140, "Bold"), GOOD, b, "mm", shadow=8)
    credit(img, sc.get("bg"), a); chrome(img, tg)

def sc_bm_specs(img, sc, t, D, tg, k):
    cine_bg(img, sc, t, D, k, dark=0.55); A = T["accent"]; a = ease(clamp(t / 0.4))
    na = sc.get("n_at", 1.5)
    if t > na:
        b = ease(clamp((t - na) / 0.5))
        text_a(img, (W / 2, 290), sc["name1"], F("anton", 84), WHITE, b, "mm", shadow=8)
        text_a(img, (W / 2, 370), "+", F("anton", 60), A, b, "mm")
        text_a(img, (W / 2, 450), sc["name2"], F("anton", 84), WHITE, b, "mm", shadow=8)
        c = ease(clamp((t - na - 0.9) / 0.5))
        text_a(img, (W / 2, 590), "= BRAHMOS", F("anton", 130), A, c, "mm", shadow=12)
    sa = sc.get("s_at", 5.0)
    for i, (lab, val) in enumerate(sc.get("specs", [])):
        b = ease(clamp((t - sa - i * 0.35) / 0.45)); x = 110 + (i % 2) * 440; y = 780 + (i // 2) * 220
        if b <= 0: continue
        rect_a(img, (x, y, x + 420, y + 190), (6, 8, 12), 0.62 * b, 18)
        text_a(img, (x + 30, y + 50), lab, F("mono", 26), (210, 210, 205), b, "lm")
        text_a(img, (x + 30, y + 125), val, fit_font("anton", 70, val, 370), A, b, "lm")
    credit(img, sc.get("bg"), a); chrome(img, tg)

def sc_bm_map(img, sc, t, D, tg, k):
    cine_bg(img, sc, t, D, k, dark=0.6); A = T["accent"]
    G = R.GLOBE; lat0, lon0 = 8.0, 104.0 + 6 * ease_io(clamp(t / max(D, 1)))
    codes = [b[0] for b in sc["buyers"]]
    g = G.render(lat0, lon0, highlight=codes, hl_alpha=0.85, dim_others=0.0)
    gr = 460; s_ = gr / G.R; gs = g.resize((int(g.width * s_), int(g.height * s_)), Image.LANCZOS)
    cx, cy = W / 2, 820; a = clamp((t - 0.1) / 0.5)
    paste_a(img, gs, (cx - gs.width / 2, cy - gs.height / 2), a)
    def P(lo, la):
        p, v = G.project(np.radians([lo]), np.radians([la]), math.radians(lat0), math.radians(lon0))
        return cx + (p[0][0] - G.S / 2) * s_, cy + (p[0][1] - G.S / 2) * s_
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    ix, iy = P(78.5, 17.4); glow_dot(lay, ix, iy, 8, (255, 160, 60), a)
    d.text((ix - 16, iy - 30), "INDIA", font=F("mono", 28), fill=(255, 255, 255, int(240 * a)), anchor="rm")
    sx, sy = P(114.0, 12.0); d.text((sx, sy), sc.get("sea", ""), font=F("mono", 24), fill=(170, 210, 255, int(200 * clamp((t - 0.6) / 0.6))), anchor="mm")
    ats = sc.get("b_at", [0.8, 1.6, 2.4])
    for i, (cc, nm, lo, la) in enumerate(sc["buyers"]):
        b = clamp((t - ats[i]) / 0.9)
        if b <= 0: continue
        x1, y1 = P(lo, la); mx, my = (ix + x1) / 2, min(iy, y1) - 140
        pts = [((1 - f) ** 2 * ix + 2 * (1 - f) * f * mx + f * f * x1, (1 - f) ** 2 * iy + 2 * (1 - f) * f * my + f * f * y1) for f in np.linspace(0, ease(b), 40)]
        d.line(pts, fill=A + (230,), width=4)
        if b >= 1:
            glow_dot(lay, x1, y1, 8, A)
            sd = -1 if cc == "VN" else 1; fl = R.flag(cc, 60)
            lay.alpha_composite(fl, (int(x1 + 18 if sd > 0 else x1 - 18 - fl.width), int(y1 - 60)))
            d.text((x1 + 18 * sd, y1 + 22), nm, font=F("anton", 34), fill=(255, 255, 255, 255), anchor="lm" if sd > 0 else "rm")
    img.alpha_composite(lay)
    da = sc.get("dispute_at", 5.0)
    if t > da:
        b = ease(clamp((t - da) / 0.5))
        rect_a(img, (110, 1230, W - 110, 1340), (40, 10, 6), 0.8 * b, 18, T["alert"], 3)
        text_a(img, (W / 2, 1285), "ALL 3 HAVE SEA DISPUTES WITH CHINA", fit_font("anton", 54, "ALL 3 HAVE SEA DISPUTES WITH CHINA", W - 280), WHITE, b, "mm")
    credit(img, sc.get("bg"), a); chrome(img, tg)

def sc_bm_money(img, sc, t, D, tg, k):
    cine_bg(img, sc, t, D, k, dark=0.62); A = T["accent"]; a = ease(clamp(t / 0.4))
    text_a(img, (W / 2, 280), "BRAHMOS EXPORT DEALS", F("mono", 32), A, a, "mm", shadow=4)
    ats = sc.get("r_at", [0.4, 4.0, 5.0])
    for i, (cc, lab, val, note) in enumerate(sc.get("rows", [])):
        b = ease(clamp((t - ats[i]) / 0.5)); y = 470 + i * 210
        if b <= 0: continue
        rect_a(img, (90, y - 85, W - 90, y + 85), (6, 8, 12), 0.66 * b, 18)
        fl = R.flag(cc, 80); paste_a(img, fl, (120, y - fl.height / 2), b)
        text_a(img, (230, y - 30), lab, F("mono", 28), (215, 215, 210), b, "lm")
        text_a(img, (230, y + 30), note, F("disp", 32, "Bold"), (190, 190, 185), b, "lm")
        text_a(img, (W - 120, y), val, fit_font("anton", 66, val, 330), A, b, "rm")
    ta = sc.get("t_at", 6.0)
    if t > ta:
        b = ease(clamp((t - ta) / 0.5))
        text_a(img, (W / 2, 1180 + 20 * (1 - b)), sc.get("total", ""), F("anton", 150), GOOD, b, "mm", shadow=14)
        text_a(img, (W / 2, 1290), "and counting", F("disp", 40, "Bold"), WHITE, b, "mm", shadow=6)
    credit(img, sc.get("bg"), a); chrome(img, tg)

def sc_bm_twist(img, sc, t, D, tg, k):
    cine_bg(img, sc, t, D, k, dark=0.6); A = T["accent"]
    text_a(img, (W / 2, 290), typed(sc.get("kicker", ""), prog(t, 0.1, 0.4)), F("mono", 36), T["alert"], 0.95, "mm", shadow=4)
    ats = sc.get("l_at", [0.6, 2.5, 5.0])
    for i, key in enumerate(("l1", "l2", "l3")):
        lab, val = sc[key]; b = ease(clamp((t - ats[i]) / 0.5)); y = 520 + i * 250
        if b <= 0: continue
        text_a(img, (W / 2, y - 45), lab, F("mono", 32), (215, 215, 210), b, "mm", shadow=4)
        text_a(img, (W / 2, y + 30 + 20 * (1 - b)), val, fit_font("anton", 92, val, W - 140), [WHITE, A, T["alert"]][i], b, "mm", shadow=10)
    credit(img, sc.get("bg"), clamp(t / 0.6)); chrome(img, tg)

R.SCENE_FN.update({"bm_hook": sc_bm_hook, "bm_report": sc_bm_report, "bm_specs": sc_bm_specs, "bm_map": sc_bm_map, "bm_money": sc_bm_money, "bm_twist": sc_bm_twist})

# ---------------------------------------------------------------- reel 034: India pharmacy of the world, China's raw material (forensic theme)
SAFF, CHN = (255, 153, 51), (230, 60, 60)

def sc_ph_hook(img, sc, t, D, tg, k):
    cine_bg(img, sc, t, D, k, dark=0.5); A = T["accent"]
    pul = 1 + 0.03 * math.sin(t * 5)
    text_a(img, (W / 2, 470), sc["big"], F("anton", int(300 * pul)), A, 1.0, "mm", shadow=18)       # readable at frame 0
    text_a(img, (W / 2, 680), sc["l1"], fit_font("anton", 70, sc["l1"], W - 120), WHITE, 1.0, "mm", shadow=10)
    text_a(img, (W / 2, 770), sc["l2"], F("anton", 84), SAFF, 1.0, "mm", shadow=10)
    fl = R.flag("IN", 150); paste_a(img, fl, (W / 2 - fl.width / 2, 860), 1.0)
    qa = sc.get("q_at", 3.5)
    if t > qa:
        b = ease(clamp((t - qa) / 0.4))
        rect_a(img, (90, 1130, W - 90, 1330), (8, 10, 14), 0.8 * b, 22, T["alert"], 4)
        text_a(img, (W / 2, 1230 + 14 * (1 - b)), sc["q"], fit_font("anton", 66, sc["q"], W - 260), WHITE, b, "mm")
    text_a(img, (W / 2, 1460), "SOURCE: " + sc.get("src", ""), F("mono", 22), (200, 200, 195), 0.8, "mm", shadow=4)
    chrome(img, tg)

def sc_ph_flow(img, sc, t, D, tg, k):
    cine_bg(img, sc, t, D, k, dark=0.62); A = T["accent"]; a = ease(clamp(t / 0.3))
    text_a(img, (W / 2, 290), sc["kicker"], F("anton", 72), WHITE, a, "mm", shadow=8)
    fl = R.flag("IN", 110); paste_a(img, fl, (W / 2 - fl.width / 2, 360), a)
    ats = sc.get("r_at", [0.3, 1.8, 3.4])
    for i, (cc, nm, pct, lab) in enumerate(sc["rows"]):
        b = ease(clamp((t - ats[i]) / 0.4)); y = 620 + i * 230
        if b <= 0: continue
        rect_a(img, (80, y - 95, W - 80, y + 95), (6, 10, 14), 0.7 * b, 20)
        if cc:
            f = R.flag(cc, 90); paste_a(img, f, (110, y - 70), b)
        else:
            ImageDraw.Draw(img).ellipse([125, y - 65, 195, y + 5], outline=SAFF + (int(255 * b),), width=5)
        text_a(img, (230, y - 40), nm, F("anton", 52), WHITE, b, "lm")
        g = ease(clamp((t - ats[i] - 0.2) / 1.0))
        rect_a(img, (230, y + 20, W - 260, y + 56), (255, 255, 255), 0.15 * b, 18)
        rect_a(img, (230, y + 20, 230 + (W - 490) * pct / 100 * g, y + 56), SAFF, 0.95 * b, 18)
        text_a(img, (W - 120, y + 10), lab, F("anton", 84), SAFF, b, "rm")
    text_a(img, (W / 2, 1360), sc.get("foot", ""), fit_font("mono", 24, sc.get("foot", ""), W - 140), (210, 210, 205), a, "mm", shadow=4)
    credit(img, sc.get("bg"), a); chrome(img, tg)

def sc_ph_china(img, sc, t, D, tg, k):
    cine_bg(img, sc, t, D, k, dark=0.62); a = ease(clamp(t / 0.3))
    text_a(img, (W / 2, 280), sc["kicker"], fit_font("anton", 70, sc["kicker"], W - 120), T["alert"], a, "mm", shadow=8)
    G = R.GLOBE; lat0, lon0 = 28.0, 95.0
    g = G.render(lat0, lon0, highlight=["IN"], hl_alpha=0.75, dim_others=0.0)
    gr = 330; s_ = gr / G.R; gs = g.resize((int(g.width * s_), int(g.height * s_)), Image.LANCZOS); cx, cy = W / 2, 690
    paste_a(img, gs, (cx - gs.width / 2, cy - gs.height / 2), a)
    def P(lo, la):
        p, v = G.project(np.radians([lo]), np.radians([la]), math.radians(lat0), math.radians(lon0))
        return cx + (p[0][0] - G.S / 2) * s_, cy + (p[0][1] - G.S / 2) * s_
    x0, y0 = P(112, 33); x1, y1 = P(80, 22); q = ease(clamp((t - 0.4) / 1.0))
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    mx, my = (x0 + x1) / 2, min(y0, y1) - 120
    pts = [((1 - f) ** 2 * x0 + 2 * (1 - f) * f * mx + f * f * x1, (1 - f) ** 2 * y0 + 2 * (1 - f) * f * my + f * f * y1) for f in np.linspace(0, q, 40)]
    if len(pts) > 1: d.line(pts, fill=CHN + (240,), width=9)
    glow_dot(lay, x0, y0, 9, CHN, a); d.text((x0 + 16, y0 - 40), "CHINA", font=F("mono", 28), fill=(255, 255, 255, int(240 * a)))
    if q > 0.98: glow_dot(lay, x1, y1, 9, SAFF)
    img.alpha_composite(lay)
    na = sc.get("n_at", 2.5); b = ease(clamp((t - na) / 0.4)); n = sc["n"] * ease(clamp((t - na) / 1.2))
    if b > 0:
        text_a(img, (W / 2, 1110), f"~{n:.0f}%", F("anton", 230), CHN, b, "mm", shadow=16)
        text_a(img, (W / 2, 1260), sc["lbl"], fit_font("anton", 50, sc["lbl"], W - 120), WHITE, b, "mm", shadow=8)
        text_a(img, (W / 2, 1330), sc["sub"], fit_font("mono", 24, sc["sub"], W - 140), (215, 215, 210), b, "mm", shadow=4)
        text_a(img, (W / 2, 1380), "SOURCE: " + sc["src"], fit_font("mono", 22, "SOURCE: " + sc["src"], W - 140), (190, 190, 185), b, "mm", shadow=4)
    credit(img, sc.get("bg"), a); chrome(img, tg)

def sc_ph_tb(img, sc, t, D, tg, k):
    cine_bg(img, sc, t, D, k, dark=0.68); a = ease(clamp(t / 0.3))
    rect_a(img, (70, 230, W - 70, 1400), (236, 232, 220), 0.96 * a, 18)
    text_a(img, (W / 2, 300), sc["file"], F("mono", 36), (40, 40, 40), a, "mm")
    text_a(img, (W / 2, 350), sc["ref"], fit_font("mono", 24, sc["ref"], W - 200), (90, 90, 90), a, "mm")
    ImageDraw.Draw(img).line([120, 390, W - 120, 390], fill=(120, 110, 90, int(255 * a)), width=2)
    text_a(img, (W / 2, 440), sc["lbl"], F("anton", 52), (30, 30, 30), a, "mm")
    ats = sc.get("r_at", [0.6, 1.6, 2.6, 3.4])
    for i, (nm, pct) in enumerate(sc["rows"]):
        b = ease(clamp((t - ats[i]) / 0.4)); y = 560 + i * 200
        if b <= 0: continue
        text_a(img, (120, y), nm, fit_font("anton", 44, nm, W - 420), (30, 30, 30), b, "lm")
        g = ease(clamp((t - ats[i]) / 0.9))
        rect_a(img, (120, y + 45, W - 370, y + 85), (0, 0, 0), 0.1 * b, 20)
        rect_a(img, (120, y + 45, 120 + (W - 490) * pct / 100 * g, y + 85), CHN, 0.95 * b, 20)
        text_a(img, (W - 120, y + 40), f"{pct * g:.0f}%", F("anton", 96 if pct == 100 else 76), CHN if pct == 100 else (60, 60, 60), b, "rm")
    credit(img, sc.get("bg"), a); chrome(img, tg)

def sc_ph_end(img, sc, t, D, tg, k):
    cine_bg(img, sc, t, D, k, dark=0.6); a = ease(clamp(t / 0.3))
    title_block(img, t, sc["kicker"], sc["big"], sc["sub"], y=260, t0=0.0, big_col=SAFF, big_size=150)
    qa = sc.get("q_at", 4.0)
    if t > qa:
        b = ease(clamp((t - qa) / 0.4))
        text_a(img, (W / 2, 860), sc["q"], fit_font("anton", 86, sc["q"], W - 120), WHITE, b, "mm", shadow=12)
        for i, (lab, col) in enumerate((("YES", (90, 210, 130)), ("NO", CHN))):
            x = W / 2 - 230 + i * 460; bb = ease(clamp((t - qa - 0.3 - i * 0.2) / 0.4))
            rect_a(img, (x - 190, 960, x + 190, 1150), (6, 10, 14), 0.75 * bb, 26, col, 5)
            text_a(img, (x, 1055), lab, F("anton", 110), col, bb, "mm")
        text_a(img, (W / 2, 1230), "COMMENT BELOW", F("mono", 30), (220, 220, 215), b, "mm", shadow=4)
    credit(img, sc.get("bg"), a); chrome(img, tg)

R.SCENE_FN.update({"ph_hook": sc_ph_hook, "ph_flow": sc_ph_flow, "ph_china": sc_ph_china, "ph_tb": sc_ph_tb, "ph_end": sc_ph_end})

# ---------------------------------------------------------------- reel 035: all the gold ever mined, as one 3D cube (software 3D)
GSIDE = 22.64          # m: 224,200 t / 19.32 t per m^3, cube root
RSIDE = 14.15          # m: 54,770 t reserves
class Cam:
    def __init__(self, yaw, pitch, dist, target, f=1150, cx=540, cy=930):
        self.t = np.array(target, float); cp = math.cos(math.radians(pitch))
        self.p = self.t + dist * np.array([math.sin(math.radians(yaw)) * cp, math.sin(math.radians(pitch)), math.cos(math.radians(yaw)) * cp])
        fw = self.t - self.p; self.fw = fw / np.linalg.norm(fw)
        r = np.cross(self.fw, [0, 1, 0]); self.r = r / np.linalg.norm(r); self.u = np.cross(self.r, self.fw)
        self.f, self.cx, self.cy = f, cx, cy
    def proj(self, P):
        d = np.asarray(P, float) - self.p; z = d @ self.fw
        z = np.maximum(z, 0.05)
        return np.stack([self.cx + self.f * (d @ self.r) / z, self.cy - self.f * (d @ self.u) / z], -1), z

GOLD_D, GOLD_M, GOLD_H = np.array([70, 42, 8]), np.array([214, 152, 38]), np.array([255, 236, 170])
def gold_face(img, pts, light, sheen_pos, tint=1.0, alpha=1.0):
    xs, ys = pts[:, 0], pts[:, 1]
    x0, y0, x1, y1 = int(max(0, xs.min())), int(max(0, ys.min())), int(min(W, xs.max() + 1)), int(min(H, ys.max() + 1))
    if x1 <= x0 or y1 <= y0: return
    m = Image.new("L", (x1 - x0, y1 - y0), 0); ImageDraw.Draw(m).polygon([(x - x0, y - y0) for x, y in pts], fill=int(255 * alpha))
    yy, xx = np.mgrid[y0:y1, x0:x1].astype(np.float32)
    v = (yy - ys.min()) / max(1, ys.max() - ys.min()); u = (xx - xs.min()) / max(1, xs.max() - xs.min())
    k = np.clip(0.12 + 0.88 * light ** 1.2, 0, 1) * (0.85 + 0.25 * (1 - v))
    sheen = np.exp(-((u * 0.8 + v * 0.6 - sheen_pos) / 0.12) ** 2) * 0.9 + np.exp(-((u * 0.8 + v * 0.6 - sheen_pos - 0.45) / 0.05) ** 2) * 0.5
    base = np.where(k[..., None] < 0.6, GOLD_D + (GOLD_M - GOLD_D) * (k[..., None] / 0.6), GOLD_M + (GOLD_H - GOLD_M) * ((k[..., None] - 0.6) / 0.4))
    col = base * tint + sheen[..., None] * np.array([255, 230, 160]) * 0.55
    rng = np.random.default_rng(int(x0 + y0)); col += (rng.standard_normal(col.shape[:2])[..., None] * 3)
    tile = Image.fromarray(np.clip(col, 0, 255).astype(np.uint8)).convert("RGBA"); tile.putalpha(m)
    img.alpha_composite(tile, (x0, y0))

BOX_F = [([0, 1, 2, 3], [0, 0, -1]), ([4, 5, 6, 7], [0, 0, 1]), ([0, 1, 5, 4], [0, -1, 0]), ([3, 2, 6, 7], [0, 1, 0]), ([0, 3, 7, 4], [-1, 0, 0]), ([1, 2, 6, 5], [1, 0, 0])]
LIGHT = np.array([-0.45, 0.8, 0.55]); LIGHT = LIGHT / np.linalg.norm(LIGHT)
def box_pts(cx, cz, w, h, y0=0.0):
    a = w / 2
    return np.array([[cx - a, y0, cz - a], [cx + a, y0, cz - a], [cx + a, y0 + h, cz - a], [cx - a, y0 + h, cz - a],
                     [cx - a, y0, cz + a], [cx + a, y0, cz + a], [cx + a, y0 + h, cz + a], [cx - a, y0 + h, cz + a]], float)

def draw_box(img, cam, P, sheen, tint=1.0, alpha=1.0, edge=1.0):
    S, Z = cam.proj(P); c = P.mean(0); faces = []
    for idx, n in BOX_F:
        n = np.array(n, float); fc = P[idx].mean(0)
        if n @ (cam.p - fc) <= 0: continue
        faces.append(((fc - cam.p) @ cam.fw, idx, n))
    for _, idx, n in sorted(faces, key=lambda q: -q[0]):
        gold_face(img, S[idx], min(0.92, max(0.0, n @ LIGHT) * 0.9 + 0.08 * (n[1] > 0)), sheen + 0.2 * (n[0] + n[2]), tint, alpha)
        if edge > 0:
            d = ImageDraw.Draw(img); q = [tuple(S[i]) for i in idx] + [tuple(S[idx[0]])]
            d.line(q, fill=(255, 240, 190, int(150 * edge * alpha)), width=2)
    return S

def ground(img, cam, t):
    sky = np.linspace(0, 1, H)[:, None]; base = (np.array([14, 10, 4]) * (1 - sky) + np.array([30, 22, 8]) * sky)[..., None]
    arr = np.broadcast_to(base.reshape(H, 1, 3), (H, W, 3)).astype(np.uint8)
    img.alpha_composite(Image.fromarray(arr).convert("RGBA"))
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    for g in range(-120, 121, 6):
        for P0, P1 in (([g, 0, -120], [g, 0, 120]), ([-120, 0, g], [120, 0, g])):
            seg = np.linspace(P0, P1, 40); S, Z = cam.proj(seg)
            for i in range(39):
                if Z[i] < 1 or Z[i + 1] < 1: continue
                a = int(60 * max(0, 1 - Z[i] / 170)); d.line([tuple(S[i]), tuple(S[i + 1])], fill=(255, 200, 90, a), width=1)
    img.alpha_composite(lay)

def shadow(img, cam, cx, cz, w, h):
    P = np.array([[cx - w / 2 + 3, 0, cz - w / 2 + 6], [cx + w / 2 + 3, 0, cz - w / 2 + 6], [cx + w / 2 + 8, 0, cz + w / 2 + 14], [cx - w / 2 + 8, 0, cz + w / 2 + 14]], float)
    S, _ = cam.proj(P); lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ImageDraw.Draw(lay).polygon([tuple(p) for p in S], fill=(0, 0, 0, 150))
    img.alpha_composite(lay.filter(ImageFilter.GaussianBlur(22)))

def bloom(img, k=0.55):
    a = np.asarray(img.convert("RGB")).astype(np.float32); m = np.clip((a.mean(2) - 170) / 85, 0, 1)[..., None] * a
    b = Image.fromarray(m.astype(np.uint8)).filter(ImageFilter.GaussianBlur(26)); out = np.clip(a + np.asarray(b).astype(np.float32) * k, 0, 255)
    img.paste(Image.fromarray(out.astype(np.uint8)).convert("RGBA"))

def billboard(img, cam, kind, x, z, a=1.0, col=(150, 170, 200)):
    """flat scale figures facing the camera: person 1.75 m, bus 11 x 4.4 m, India Gate ~42 m"""
    base = np.array([x, 0, z], float); r = cam.r; up = np.array([0, 1, 0.0])
    def P(u, v): return base + r * u + up * v
    def poly(pts): S, Z = cam.proj(np.array([P(u, v) for u, v in pts])); return [tuple(p) for p in S]
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay); c = col + (int(230 * a),)
    if kind == "person":
        d.polygon(poly([(-0.22, 0), (-0.08, 0), (-0.05, 0.8), (0.05, 0.8), (0.08, 0), (0.22, 0), (0.2, 0.85), (0.26, 1.45), (-0.26, 1.45), (-0.2, 0.85)]), fill=c)
        S, Z = cam.proj(np.array([P(0, 1.6)])); rr = cam.f * 0.13 / Z[0]; d.ellipse([S[0][0] - rr, S[0][1] - rr, S[0][0] + rr, S[0][1] + rr], fill=c)
    elif kind == "bus":
        d.polygon(poly([(-5.5, 0.4), (5.5, 0.4), (5.5, 4.4), (-5.5, 4.4)]), fill=c)
        for row in (1.4, 3.1):
            for i in range(6): d.polygon(poly([(-5 + i * 1.75, row), (-4.0 + i * 1.75, row), (-4.0 + i * 1.75, row + 0.9), (-5 + i * 1.75, row + 0.9)]), fill=(40, 50, 70, int(230 * a)))
        for wx in (-3.5, 3.5):
            S, Z = cam.proj(np.array([P(wx, 0.5)])); rr = cam.f * 0.5 / Z[0]; d.ellipse([S[0][0] - rr, S[0][1] - rr, S[0][0] + rr, S[0][1] + rr], fill=(20, 20, 25, int(255 * a)))
    elif kind == "gate":
        d.polygon(poly([(-15, 0), (15, 0), (15, 33), (-15, 33)]), fill=c)
        d.polygon(poly([(-12, 33), (12, 33), (12, 37), (-12, 37)]), fill=c)
        d.polygon(poly([(-8, 37), (8, 37), (7, 42), (-7, 42)]), fill=c)
        arch = [(-4.75, 0)] + [(-4.75 * math.cos(q), 20 + 4.75 * math.sin(q)) for q in np.linspace(0, math.pi, 20)][::-1] + [(4.75, 0)]
        arch = [(-4.75, 0), (-4.75, 20)] + [(4.75 * math.cos(q), 20 + 4.75 * math.sin(q)) for q in np.linspace(math.pi, 0, 20)] + [(4.75, 0)]
        d.polygon(poly(arch), fill=(0, 0, 0, 0))
        ImageDraw.Draw(lay).polygon(poly(arch), fill=(18, 14, 8, int(240 * a)))
    img.alpha_composite(lay)

def label3d(img, cam, P, text, col=WHITE, a=1.0, size=40, anchor="mm"):
    S, Z = cam.proj(np.array([P])); text_a(img, (S[0][0], S[0][1]), text, F("anton", size), col, a, anchor, shadow=8)

def _cam(t, D, yaw0=-35, yaw1=-15, dist=78, pitch=14, ty=None):
    k = ease_io(clamp(t / max(D, 1)))
    return Cam(yaw0 + (yaw1 - yaw0) * k, pitch, dist, [0, ty if ty is not None else GSIDE * 0.45, 0])

def sc_gc_hook(img, sc, t, D, tg, k):
    cam = _cam(t, D, -40, -22, 58, 16); ground(img, cam, t)
    h = GSIDE * ease(clamp((t + 0.6) / 3.2))
    shadow(img, cam, 0, 0, GSIDE, h)
    draw_box(img, cam, box_pts(0, 0, GSIDE, max(0.3, h)), 0.2 + 0.08 * t)
    rng = np.random.default_rng(7); lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    for j in range(60):
        px, pz = rng.uniform(-14, 14, 2); py = (rng.uniform(0, 30) + t * rng.uniform(2, 6)) % 34
        S, Z = cam.proj(np.array([[px, py, pz]])); rr = max(1, 60 / Z[0]); d.ellipse([S[0][0] - rr, S[0][1] - rr, S[0][0] + rr, S[0][1] + rr], fill=(255, 220, 120, 150))
    img.alpha_composite(lay); bloom(img)
    text_a(img, (W / 2, 250), sc["top"], fit_font("anton", 96, sc["top"], W - 100), WHITE, 1.0, "mm", shadow=14)
    text_a(img, (W / 2, 360), sc["top2"], fit_font("anton", 84, sc["top2"], W - 120), T["accent"], 1.0, "mm", shadow=12)
    chrome(img, tg)

def sc_gc_size(img, sc, t, D, tg, k):
    cam = _cam(t, D, -25, 5, 92, 10, 17); cam.f = 1350; ground(img, cam, t)
    ga = sc.get("gate_at", 6.0)
    if t > ga: billboard(img, cam, "gate", -22, -60, ease(clamp((t - ga) / 0.6)), (120, 110, 95))
    shadow(img, cam, 0, 0, GSIDE, GSIDE); S = draw_box(img, cam, box_pts(0, 0, GSIDE, GSIDE), 0.3 + 0.05 * t)
    pa = sc.get("people_at", 2.0)
    if t > pa:
        b = ease(clamp((t - pa) / 0.5)); billboard(img, cam, "person", 15.5, 9, b, (190, 210, 240)); billboard(img, cam, "bus", 22, -4, b, (200, 60, 50))
        label3d(img, cam, [15.5, 2.6, 9], "1.75 M", WHITE, b, 26); label3d(img, cam, [22, 6.0, -4], "BUS", WHITE, b, 26)
    if t > ga: label3d(img, cam, [-22, 45, -60], "INDIA GATE · 42 M", WHITE, ease(clamp((t - ga) / 0.6)), 32)
    da = sc.get("dim_at", 3.5)
    if t > da:
        b = ease(clamp((t - da) / 0.5)); P = np.array([[-GSIDE / 2 - 2, 0, GSIDE / 2], [-GSIDE / 2 - 2, GSIDE * b, GSIDE / 2]]); Sd, _ = cam.proj(P)
        ImageDraw.Draw(img).line([tuple(Sd[0]), tuple(Sd[1])], fill=WHITE + (230,), width=4)
        label3d(img, cam, [-GSIDE / 2 - 5, GSIDE / 2, GSIDE / 2], sc["side"], WHITE, b, 60, "rm")
    bloom(img, 0.4)
    title_block(img, t, sc["kicker"], sc["big"], sc["sub"], y=200, t0=0.0, big_size=120)
    chrome(img, tg)

def sc_gc_1950(img, sc, t, D, tg, k):
    cam = _cam(t, D, 15, -10, 66, 12); ground(img, cam, t)
    shadow(img, cam, 0, 0, GSIDE, GSIDE)
    split = ease(clamp((t - 0.5) / 1.2)); hb = GSIDE / 3
    draw_box(img, cam, box_pts(0, 0, GSIDE, hb), 0.3, 1.0 - 0.45 * split)
    draw_box(img, cam, box_pts(0, 0, GSIDE, GSIDE - hb, hb), 0.3 + 0.05 * t)
    if split > 0:
        label3d(img, cam, [GSIDE / 2 + 3, hb / 2, GSIDE / 2], "BEFORE 1950", (230, 200, 150), split, 38, "lm")
        label3d(img, cam, [GSIDE / 2 + 3, hb + (GSIDE - hb) / 2, GSIDE / 2], "AFTER 1950", WHITE, split, 46, "lm")
    bloom(img, 0.4)
    a = ease(clamp((t - 0.3) / 0.4))
    text_a(img, (W / 2, 300), sc["big"], F("anton", 230), T["accent"], a, "mm", shadow=16)
    text_a(img, (W / 2, 450), sc["lbl"], F("anton", 72), WHITE, a, "mm", shadow=10)
    chrome(img, tg)

def sc_gc_grow(img, sc, t, D, tg, k):
    k2 = ease_io(clamp(t / max(D, 1))); cam = Cam(-45 + 12 * k2, 24, 30 - 4 * k2, [-6, GSIDE - 2, 6]); cam.cy = 1000; ground(img, cam, t)
    shadow(img, cam, 0, 0, GSIDE, GSIDE); draw_box(img, cam, box_pts(0, 0, GSIDE, GSIDE), 0.35)
    sa = sc.get("slab_at", 3.0); thick = 0.37; q = ease(clamp((t - sa) / 1.0)) if t > sa else 0
    top = GSIDE + (thick if q >= 1 else 0)
    if t > sa:
        y0 = GSIDE + 9 * (1 - q)
        draw_box(img, cam, box_pts(0, 0, GSIDE, thick, y0), 0.6, 1.2, 0.95, 2.5)
        Sb, _ = cam.proj(np.array([[-GSIDE / 2, y0, GSIDE / 2], [GSIDE / 2, y0, GSIDE / 2], [GSIDE / 2, y0, -GSIDE / 2], [GSIDE / 2, y0 + thick, -GSIDE / 2], [-GSIDE / 2, y0 + thick, GSIDE / 2], [-GSIDE / 2, y0 + thick, -GSIDE / 2]]))
        gl = Image.new("RGBA", img.size, (0, 0, 0, 0)); gd = ImageDraw.Draw(gl); pa = int(255 * (0.55 + 0.45 * np.sin(np.pi * clamp((t - sa) / 2.5))))
        for a_, b_ in ((0, 1), (1, 2), (4, 0), (2, 3)): gd.line([tuple(Sb[a_]), tuple(Sb[b_])], fill=(255, 245, 200, pa), width=7)
        gl = gl.filter(ImageFilter.GaussianBlur(5)); img.alpha_composite(gl)
    S, Z = cam.proj(np.array([[-8, top, 8], [-8, top + 1.75, 8]])); x, y = S[0]; hpx = S[0][1] - S[1][1]; w_ = hpx * 0.3
    dd = ImageDraw.Draw(img); c = (30, 50, 95, 255)
    dd.rounded_rectangle([x - w_ / 2, y - hpx * 0.82, x + w_ / 2, y], int(w_ / 4), fill=c); dd.ellipse([x - w_ * 0.36, y - hpx, x + w_ * 0.36, y - hpx * 0.78], fill=c)
    dd.rounded_rectangle([x + w_ * 0.7, y - hpx * 0.55 - 26, x + w_ * 0.7 + 230, y - hpx * 0.55 + 26], 12, fill=(10, 10, 14, 200))
    text_a(img, (x + w_ * 0.7 + 14, y - hpx * 0.55), "1.75 M PERSON", F("anton", 36), WHITE, 1.0, "lm", shadow=2)
    if q >= 1:
        la = ease(clamp((t - sa - 1.0) / 0.4)); Sx, _ = cam.proj(np.array([[-GSIDE / 2, GSIDE, GSIDE / 2], [-GSIDE / 2, GSIDE + thick, GSIDE / 2]]))
        dd.line([(Sx[0][0] - 30, Sx[0][1]), (Sx[0][0] - 30, Sx[1][1])], fill=WHITE + (int(255 * la),), width=4)
        text_a(img, (Sx[0][0] - 45, (Sx[0][1] + Sx[1][1]) / 2), "37 CM", F("anton", 56), WHITE, la, "rm", shadow=8)
    bloom(img, 0.45)
    a = ease(clamp(t / 0.4))
    text_a(img, (W / 2, 280), sc["big"], F("anton", 200), T["accent"], a, "mm", shadow=16)
    text_a(img, (W / 2, 420), sc["lbl"], F("anton", 66), WHITE, a, "mm", shadow=10)
    text_a(img, (W / 2, 490), sc["sub"], fit_font("mono", 28, sc["sub"], W - 140), (230, 225, 210), a, "mm", shadow=4)
    chrome(img, tg)

def sc_gc_reserve(img, sc, t, D, tg, k):
    cam = Cam(-10 + 25 * ease_io(clamp(t / max(D, 1))), 12, 84, [12, 11, 0]); cam.f = 1300; ground(img, cam, t)
    shadow(img, cam, 0, 0, GSIDE, GSIDE); draw_box(img, cam, box_pts(0, 0, GSIDE, GSIDE), 0.3)
    ra = sc.get("res_at", 1.5); q = ease(clamp((t - ra) / 1.0))
    if q > 0:
        x = 26 + 20 * (1 - q); shadow(img, cam, x, 4, RSIDE, RSIDE); draw_box(img, cam, box_pts(x, 4, RSIDE, RSIDE), 0.5, 0.72, q)
        label3d(img, cam, [x, RSIDE + 3, 4], sc["big"], WHITE, q, 64)
        label3d(img, cam, [0, GSIDE + 3, 0], "22.6 M · ALREADY MINED", (240, 230, 200), q, 36)
    bloom(img, 0.4)
    a = ease(clamp(t / 0.4))
    text_a(img, (W / 2, 280), sc["lbl"], fit_font("anton", 84, sc["lbl"], W - 120), WHITE, a, "mm", shadow=12)
    text_a(img, (W / 2, 370), sc["sub"], fit_font("mono", 26, sc["sub"], W - 120), (230, 225, 210), a, "mm", shadow=4)
    chrome(img, tg)

def sc_gc_end(img, sc, t, D, tg, k):
    cam = Cam(-25 + 8 * t / max(D, 1), 10, 90, [0, 11, 0], cy=1000); ground(img, cam, t)
    shadow(img, cam, 0, 0, GSIDE, GSIDE); draw_box(img, cam, box_pts(0, 0, GSIDE, GSIDE), 0.25 + 0.05 * t); bloom(img, 0.4)
    a = ease(clamp(t / 0.4))
    text_a(img, (W / 2, 260), sc["q"], fit_font("anton", 86, sc["q"], W - 100), WHITE, a, "mm", shadow=14)
    for i, o in enumerate(sc["opts"]):
        b = ease(clamp((t - 0.6 - i * 0.4) / 0.4)); y = 380 + i * 115
        rect_a(img, (180, y, W - 180, y + 95), (10, 8, 4), 0.75 * b, 20, T["accent"], 3)
        text_a(img, (230, y + 48), f"{i + 1}", F("anton", 60), T["accent"], b, "mm")
        text_a(img, (W / 2 + 30, y + 48), o, F("anton", 56), WHITE, b, "mm")
    chrome(img, tg)

R.SCENE_FN.update({"gc_hook": sc_gc_hook, "gc_size": sc_gc_size, "gc_1950": sc_gc_1950, "gc_grow": sc_gc_grow, "gc_reserve": sc_gc_reserve, "gc_end": sc_gc_end})

# ---------------------------------------------------------------- 035 v2: Blender (Cycles) plates + 2D overlays
# plates are rendered by a bpy script at 15 fps into <work>/<sc["b3d"]>/<scene>/NNNN.png with anchors.json
# (full-res pixel coords of named 3D points). Segments: sc["plates"] = [[t_from, "NNNN" | "seq:A-B", fade_s], ...]
_PL = {}
def _plate_img(base, name):
    p = os.path.join(R.WORK, base, f"{name}.png")
    if p not in _PL:
        if len(_PL) > 24: _PL.pop(next(iter(_PL)))
        _PL[p] = Image.open(p).convert("RGBA").resize((W, H), Image.LANCZOS)
    return _PL[p]

def _anch(base):
    key = ("anch", base)
    if key not in _PL: _PL[key] = json.load(open(os.path.join(R.WORK, base, "anchors.json")))
    return _PL[key]

def _seg_frame(base, seg, t):
    t0, src = seg[0], seg[1]
    if not src.startswith("seq:"): return _plate_img(base, src), int(src)
    a, b = [int(x) for x in src[4:].split("-")]; fpos = a + max(0.0, t - t0) * 15
    i = min(int(fpos), b); j = min(i + 1, b); w = fpos - i if j > i else 0.0
    im = _plate_img(base, f"{i:04d}")
    if w > 0.02: im = Image.blend(im, _plate_img(base, f"{j:04d}"), w)
    return im, (i if w < 0.5 else j)

def plate(img, sc, t, D):
    """paste the right plate (with crossfades) + slow 2D push; returns (anchors dict, transform fn)"""
    base = sc["b3d"]; segs = sc["plates"]; idx = max(i for i, s in enumerate(segs) if s[0] <= t or i == 0)
    im, fr = _seg_frame(base, segs[idx], t)
    fade = segs[idx][2] if len(segs[idx]) > 2 else 0.0
    if idx > 0 and fade > 0 and t - segs[idx][0] < fade:
        prev, _ = _seg_frame(base, segs[idx - 1], t); im = Image.blend(prev, im, ease_io((t - segs[idx][0]) / fade))
    z0, z1 = sc.get("push", [1.0, 1.06]); z = z0 + (z1 - z0) * ease_io(clamp(t / max(D, 0.1)))
    cx, cy = W / 2, H * sc.get("push_cy", 0.5)
    if abs(z - 1) > 1e-3:
        cw, ch = W / z, H / z; box_ = (cx - cw * cx / W, cy - ch * cy / H); box_ = (box_[0], box_[1], box_[0] + cw, box_[1] + ch)
        im = im.crop(tuple(int(round(v)) for v in box_)).resize((W, H), Image.BICUBIC)
    img.alpha_composite(im)
    an = _anch(base).get(str(fr), {})
    def tf(p): return ((p[0] - cx) * z + cx, (p[1] - cy) * z + cy)
    return an, tf

def _vline(img, p0, p1, a, col=WHITE, w=4, tick=18):
    if a <= 0: return
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay); c = col + (int(235 * a),)
    x0, y0 = p0; x1, y1 = p0[0] + (p1[0] - p0[0]) * a, p0[1] + (p1[1] - p0[1]) * a
    d.line([(x0, y0), (x1, y1)], fill=c, width=w)
    dx, dy = y1 - y0, -(x1 - x0); n = max(1e-3, (dx * dx + dy * dy) ** 0.5); dx, dy = dx / n * tick, dy / n * tick
    for (x, y) in ((x0, y0), (x1, y1)): d.line([(x - dx, y - dy), (x + dx, y + dy)], fill=c, width=w)
    img.alpha_composite(lay)

def _tag(img, xy, s, size=44, col=WHITE, a=1.0, anchor="mm", bg=(8, 6, 4)):
    if a <= 0 or not (40 < xy[0] < W - 40 and 40 < xy[1] < H - 40): return
    f = F("anton", size); bb = ImageDraw.Draw(img).textbbox(xy, s, font=f, anchor=anchor)
    rect_a(img, (bb[0] - 16, bb[1] - 10, bb[2] + 16, bb[3] + 10), bg, 0.72 * a, 12)
    text_a(img, xy, s, f, col, a, anchor, shadow=4)

def _vignette(img):
    key = "vig"
    if key not in _PL:
        v = Image.new("L", (W, H), 0); d = ImageDraw.Draw(v)
        for i in range(60): d.rectangle([0, 0, W, int(600 * (1 - i / 60))], fill=int(200 * (1 - i / 60) ** 1.6))
        _PL[key] = Image.merge("RGBA", (Image.new("L", (W, H), 0),) * 3 + (v,))
    img.alpha_composite(_PL[key])

def sc_gb_hook(img, sc, t, D, tg, k):
    plate(img, sc, t, D); _vignette(img)
    text_a(img, (W / 2, 250), sc["top"], fit_font("anton", 96, sc["top"], W - 100), WHITE, 1.0, "mm", shadow=14)
    text_a(img, (W / 2, 360), sc["top2"], fit_font("anton", 84, sc["top2"], W - 120), T["accent"], 1.0, "mm", shadow=12)
    chrome(img, tg)

def sc_gb_size(img, sc, t, D, tg, k):
    an, tf = plate(img, sc, t, D); _vignette(img)
    ga = sc.get("gate_at", 8.5); pa = sc.get("people_at", 5.0); da = sc.get("dim_at", 6.0)
    if t < ga:
        if "person" in an and t > pa:
            b = ease(clamp((t - pa) / 0.4)); x, y = tf(an["person"]); _tag(img, (x, y - 60), "1.75 M", 36, WHITE, b)
        if "cube_dim_b" in an and t > da:
            b = ease(clamp((t - da) / 0.6)); p0, p1 = tf(an["cube_dim_b"]), tf(an["cube_dim_t"]); p0 = (p0[0] + 40, p0[1]); p1 = (p1[0] + 40, p1[1])
            _vline(img, p0, p1, b); _tag(img, (p0[0] - 34, (p0[1] + p1[1]) / 2), sc["side"], 64, WHITE, b, "rm")
    else:
        b = ease(clamp((t - ga - 0.25) / 0.6))
        if "gate_dim_b" in an:
            p0, p1 = tf(an["gate_dim_b"]), tf(an["gate_dim_t"]); _vline(img, p0, p1, b, (255, 214, 170))
            x, y = tf(an["gate_top"]); _tag(img, (x, y - 40), "INDIA GATE · 42 M", 40, (255, 225, 190), b)
        if "cube_dim_b" in an:
            p0, p1 = tf(an["cube_dim_b"]), tf(an["cube_dim_t"]); _vline(img, p0, p1, b)
            _tag(img, (p0[0] - 30, (p0[1] + p1[1]) / 2), sc["side"], 48, T["accent"], b, "rm")
    title_block(img, t, sc["kicker"], sc["big"], sc["sub"], y=190, t0=0.0, big_size=120)
    chrome(img, tg)

def sc_gb_pitch(img, sc, t, D, tg, k):
    an, tf = plate(img, sc, t, D); _vignette(img)
    a1 = ease(clamp((t - sc.get("cube_at", 0.4)) / 0.6)); a2 = ease(clamp((t - sc.get("pitch_at", 1.6)) / 0.6))
    if "cube_a" in an:
        p0, p1 = tf(an["cube_bl"]), tf(an["cube_br"]); p0, p1 = (p0[0], p0[1] - 70), (p1[0], p1[1] - 70)
        _vline(img, p0, p1, a1, T["accent"]); _tag(img, ((p0[0] + p1[0]) / 2, p0[1] - 62), "CUBE · " + sc["side"], 50, T["accent"], a1)
    if "pitch_a" in an:
        p0, p1 = tf(an["pitch_a"]), tf(an["pitch_b"]); p0, p1 = (p0[0], p0[1] + 46), (p1[0], p1[1] + 46)
        _vline(img, p0, p1, a2); _tag(img, ((p0[0] + p1[0]) / 2, p0[1] + 58), sc["pitch_lbl"], 46, WHITE, a2)
    a = ease(clamp(t / 0.4))
    text_a(img, (W / 2, 250), sc["big"], F("anton", 150), T["accent"], a, "mm", shadow=16)
    text_a(img, (W / 2, 370), sc["lbl"], fit_font("anton", 66, sc["lbl"], W - 120), WHITE, a, "mm", shadow=10)
    text_a(img, (W / 2, 440), sc["kicker"], F("mono", 26), (230, 225, 210), a, "mm", shadow=4)
    chrome(img, tg)

def sc_gb_1950(img, sc, t, D, tg, k):
    an, tf = plate(img, sc, t, D); _vignette(img)
    s_ = ease(clamp((t - 0.9) / 0.6))
    if "sl" in an and s_ > 0:
        P_ = {k_: tf(an[k_]) for k_ in ("bl", "bm", "br", "sl", "sm", "sr")}
        lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
        d.polygon([P_["sl"], P_["sm"], P_["sr"], P_["br"], P_["bm"], P_["bl"]], fill=(70, 30, 5, int(40 * s_)))
        d.polygon([P_["sl"], P_["sm"], P_["sr"], P_["br"], P_["bm"], P_["bl"]], outline=None)
        gl = Image.new("RGBA", (W, H), (0, 0, 0, 0)); gd = ImageDraw.Draw(gl)
        gd.line([P_["sl"], P_["sm"], P_["sr"]], fill=(255, 205, 120, int(255 * s_)), width=8)
        lay.alpha_composite(gl.filter(ImageFilter.GaussianBlur(6))); ImageDraw.Draw(lay).line([P_["sl"], P_["sm"], P_["sr"]], fill=(255, 240, 200, int(255 * s_)), width=3)
        img.alpha_composite(lay)
        cx_ = (P_["sl"][0] + P_["sm"][0]) / 2; yb = (P_["sl"][1] + P_["bl"][1]) / 2; ys = P_["sl"][1]
        _tag(img, (cx_, yb), "BEFORE 1950 · 1/3", 44, (240, 205, 155), s_)
        _tag(img, (cx_, ys - (P_["sl"][1] - tf(an["after"])[1]) * 0.9), "AFTER 1950 · 2/3", 54, WHITE, s_)
    a = ease(clamp((t - 0.2) / 0.4))
    text_a(img, (W / 2, 290), sc["big"], F("anton", 230), T["accent"], a, "mm", shadow=16)
    text_a(img, (W / 2, 440), sc["lbl"], F("anton", 72), WHITE, a, "mm", shadow=10)
    chrome(img, tg)

def sc_gb_grow(img, sc, t, D, tg, k):
    an, tf = plate(img, sc, t, D); _vignette(img)
    sa = sc.get("slab_at", 6.0)
    if "person_top" in an:
        x, y = tf(an["person_top"]); xf, yf = tf(an["person_feet"])
        d = ImageDraw.Draw(img); d.line([(x, y - 8), (x + 50, y - 70)], fill=WHITE + (220,), width=3)
        _tag(img, (x + 56, y - 76), "1.75 M PERSON", 34, WHITE, 1.0, "lm")
    if t > sa + 1.0 and "slab_b" in an:
        la = ease(clamp((t - sa - 1.0) / 0.4)); p0, p1 = tf(an["slab_b"]), tf(an["slab_t"])
        _vline(img, (p0[0] - 36, p0[1] + 6), (p1[0] - 36, p1[1] - 6), la, T["accent"], 4, 14)
        _tag(img, (p0[0] - 70, (p0[1] + p1[1]) / 2), "37 CM", 56, T["accent"], la, "rm")
    a = ease(clamp(t / 0.4))
    text_a(img, (W / 2, 280), sc["big"], F("anton", 200), T["accent"], a, "mm", shadow=16)
    text_a(img, (W / 2, 420), sc["lbl"], F("anton", 66), WHITE, a, "mm", shadow=10)
    text_a(img, (W / 2, 490), sc["sub"], fit_font("mono", 28, sc["sub"], W - 140), (230, 225, 210), a, "mm", shadow=4)
    chrome(img, tg)

def sc_gb_reserve(img, sc, t, D, tg, k):
    an, tf = plate(img, sc, t, D); _vignette(img)
    ra = sc.get("res_at", 4.0); q = ease(clamp((t - ra - 1.0) / 0.5))
    if "res_top" in an and q > 0:
        x, y = tf(an["res_top"]); _tag(img, (x, y - 30), sc["big"], 64, T["accent"], q)
        x, y = tf(an["big_top"]); _tag(img, (x, y - 30), "22.6 M · ALREADY MINED", 38, WHITE, q)
    a = ease(clamp(t / 0.4))
    text_a(img, (W / 2, 280), sc["lbl"], fit_font("anton", 84, sc["lbl"], W - 120), WHITE, a, "mm", shadow=12)
    text_a(img, (W / 2, 370), sc["sub"], fit_font("mono", 26, sc["sub"], W - 120), (230, 225, 210), a, "mm", shadow=4)
    chrome(img, tg)

def sc_gb_end(img, sc, t, D, tg, k):
    plate(img, sc, t, D); _vignette(img)
    a = ease(clamp(t / 0.4))
    text_a(img, (W / 2, 260), sc["q"], fit_font("anton", 86, sc["q"], W - 100), WHITE, a, "mm", shadow=14)
    for i, o in enumerate(sc["opts"]):
        b = ease(clamp((t - 0.6 - i * 0.4) / 0.4)); y = 380 + i * 115
        rect_a(img, (180, y, W - 180, y + 95), (10, 8, 4), 0.75 * b, 20, T["accent"], 3)
        text_a(img, (230, y + 48), f"{i + 1}", F("anton", 60), T["accent"], b, "mm")
        text_a(img, (W / 2 + 30, y + 48), o, F("anton", 56), WHITE, b, "mm")
    chrome(img, tg)

R.SCENE_FN.update({"gb_hook": sc_gb_hook, "gb_size": sc_gb_size, "gb_pitch": sc_gb_pitch, "gb_1950": sc_gb_1950, "gb_grow": sc_gb_grow,
                   "gb_reserve": sc_gb_reserve, "gb_end": sc_gb_end})


# ---------------------------------------------------------------- reel 036: India's civil defence drills (night map, city lights, blackouts)
# India outline = countries.geojson India-POV polygon (official boundaries). States are shown only as stylised light regions + labels.
MD_BOX = (66.0, 99.5, 5.5, 38.0)          # lon0, lon1, lat0, lat1
MD_Y0 = 470; MD_SX = 0.93
def md_xy(lon, lat):
    lon0, lon1, lat0, lat1 = MD_BOX; s = 1000.0 / ((lon1 - lon0) * MD_SX)
    return (40 + (lon - lon0) * s * MD_SX, MD_Y0 + (lat1 - lat) * s)
MD_CITIES = [("Delhi", 28.61, 77.21, 10), ("Mumbai", 19.08, 72.88, 10), ("Kolkata", 22.57, 88.36, 8), ("Chennai", 13.08, 80.27, 8), ("Bengaluru", 12.97, 77.59, 8),
    ("Hyderabad", 17.39, 78.49, 8), ("Ahmedabad", 23.02, 72.57, 6), ("Pune", 18.52, 73.86, 6), ("Surat", 21.17, 72.83, 5), ("Jaipur", 26.91, 75.79, 5), ("Lucknow", 26.85, 80.95, 5),
    ("Kanpur", 26.45, 80.33, 4), ("Nagpur", 21.15, 79.09, 4), ("Indore", 22.72, 75.86, 4), ("Bhopal", 23.26, 77.41, 3), ("Patna", 25.59, 85.14, 4), ("Vadodara", 22.31, 73.18, 3),
    ("Ludhiana", 30.90, 75.86, 4), ("Amritsar", 31.63, 74.87, 3), ("Jalandhar", 31.33, 75.58, 2), ("Chandigarh", 30.73, 76.78, 3), ("Patiala", 30.34, 76.39, 2), ("Bathinda", 30.21, 74.95, 1.5),
    ("Agra", 27.18, 78.01, 3), ("Varanasi", 25.32, 82.97, 3), ("Prayagraj", 25.44, 81.85, 3), ("Meerut", 28.98, 77.71, 2), ("Ghaziabad", 28.67, 77.45, 3), ("Gorakhpur", 26.76, 83.37, 2),
    ("Bareilly", 28.37, 79.43, 2), ("Gaya", 24.79, 85.0, 1.5), ("Muzaffarpur", 26.12, 85.39, 1.5), ("Bhagalpur", 25.24, 86.97, 1.2), ("Shillong", 25.58, 91.89, 1.5), ("Tura", 25.51, 90.22, 0.8),
    ("Guwahati", 26.14, 91.74, 2.5), ("Bhubaneswar", 20.30, 85.82, 2.5), ("Visakhapatnam", 17.69, 83.22, 3), ("Vijayawada", 16.51, 80.65, 2), ("Coimbatore", 11.02, 76.96, 3),
    ("Kochi", 9.93, 76.27, 3), ("Thiruvananthapuram", 8.52, 76.94, 2), ("Madurai", 9.93, 78.12, 2), ("Mysuru", 12.30, 76.64, 2), ("Mangaluru", 12.91, 74.86, 1.5), ("Goa", 15.49, 73.83, 1.5),
    ("Raipur", 21.25, 81.63, 2.5), ("Ranchi", 23.34, 85.31, 2.5), ("Jamshedpur", 22.80, 86.20, 2), ("Dehradun", 30.32, 78.03, 2), ("Srinagar", 34.08, 74.80, 2.5), ("Jammu", 32.73, 74.86, 2),
    ("Jodhpur", 26.24, 73.02, 2), ("Udaipur", 24.59, 73.71, 1.5), ("Rajkot", 22.30, 70.80, 2.5), ("Nashik", 20.0, 73.79, 2.5), ("Aurangabad", 19.88, 75.34, 2), ("Solapur", 17.66, 75.91, 1.5),
    ("Hubballi", 15.36, 75.12, 1.5), ("Kozhikode", 11.26, 75.78, 2), ("Tiruchirappalli", 10.79, 78.70, 1.5), ("Leh", 34.15, 77.58, 0.4), ("Imphal", 24.82, 93.94, 1), ("Agartala", 23.83, 91.29, 1),
    ("Siliguri", 26.73, 88.40, 1.5), ("Jabalpur", 23.18, 79.99, 2), ("Gwalior", 26.22, 78.18, 2), ("Moradabad", 28.84, 78.77, 2), ("Aligarh", 27.88, 78.08, 1.5), ("Jhansi", 25.45, 78.57, 1.2)]
# stylised drill regions (ellipses in lon/lat): centre, radii, label, label anchor
MD_REG = {"delhi": ((77.2, 28.62), (0.55, 0.42), "DELHI"), "punjab": ((75.4, 30.85), (1.35, 1.05), "PUNJAB"), "meghalaya": ((91.3, 25.55), (1.25, 0.45), "MEGHALAYA"),
          "bihar": ((85.7, 25.8), (2.1, 1.0), "BIHAR"), "up": ((80.4, 27.0), (3.4, 1.6), "UTTAR PRADESH")}
def md_region(lon, lat):
    for k_, ((cx, cy), (rx, ry), _) in MD_REG.items():
        if ((lon - cx) / rx) ** 2 + ((lat - cy) / ry) ** 2 <= 1: return k_
    return "rest"
_MD = {}
def md_layers():
    if _MD: return _MD
    g = json.load(open(os.path.join(R.ASSETS, "countries.geojson")))
    ind = [f for f in g["features"] if f["properties"].get("ISO_A2") == "IN" or f["properties"].get("ADMIN") == "India"][0]["geometry"]
    polys = ind["coordinates"] if ind["type"] == "MultiPolygon" else [ind["coordinates"]]
    base = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(base)
    mask = Image.new("L", (W, H), 0); dm = ImageDraw.Draw(mask)
    for poly in polys:
        pts = [md_xy(x, y) for x, y in poly[0]]
        if len(pts) > 2: d.polygon(pts, fill=(16, 24, 40, 255)); dm.polygon(pts, fill=255)
    edge = Image.new("RGBA", (W, H), (0, 0, 0, 0)); de = ImageDraw.Draw(edge)
    for poly in polys:
        pts = [md_xy(x, y) for x, y in poly[0]]
        if len(pts) > 2: de.line(pts + [pts[0]], fill=(110, 160, 220, 255), width=3)
    glow = edge.filter(ImageFilter.GaussianBlur(10)); base.alpha_composite(glow); base.alpha_composite(edge)
    rng = np.random.default_rng(36); M = np.array(mask) > 0
    pts = []
    for _, la, lo, w in MD_CITIES:
        n = int(60 + w * 80); sg = 0.07 + 0.03 * w
        pts += [(lo + dx, la + dy, 1.0) for dx, dy in rng.normal(0, sg, (n, 2))]
        pts += [(lo, la, 3.0)]
    lo_ = rng.uniform(MD_BOX[0], MD_BOX[1], 9000); la_ = rng.uniform(MD_BOX[2], MD_BOX[3], 9000)
    pts += [(a, b, 0.35) for a, b in zip(lo_, la_)]
    lay = {k_: Image.new("L", (W, H), 0) for k_ in list(MD_REG) + ["rest"]}
    dr = {k_: ImageDraw.Draw(v) for k_, v in lay.items()}
    for lo, la, wt in pts:
        x, y = md_xy(lo, la); xi, yi = int(x), int(y)
        if not (0 <= xi < W and 0 <= yi < H) or not M[yi, xi]: continue
        r = 1.0 if wt < 1 else (1.4 if wt < 2 else 2.6); v = int(255 * min(1.0, 0.30 + 0.35 * wt))
        dr[md_region(lo, la)].ellipse([x - r, y - r, x + r, y + r], fill=v)
    out = {}
    for k_, L in lay.items():
        glowL = L.filter(ImageFilter.GaussianBlur(4)); core = L
        rgba = Image.new("RGBA", (W, H), (255, 186, 96, 0)); rgba.putalpha(Image.eval(glowL, lambda v: min(255, int(v * 2.2))))
        c2 = Image.new("RGBA", (W, H), (255, 236, 190, 0)); c2.putalpha(core); rgba.alpha_composite(c2)
        out[k_] = rgba
    _MD.update(base=base, lights=out)
    return _MD

def md_map(img, t, D, lvl, focus=None, zoom=(1.0, 1.06), dim=0.0):
    """lvl: dict region->light level 0..1 ('rest' too). focus: (lon,lat) for push centre."""
    L = md_layers(); fr = Image.new("RGBA", (W, H), (4, 6, 12, 255))
    vg = Image.new("L", (1, 256)); vg.putdata([int(60 * (1 - abs(i - 128) / 128) ** 2) for i in range(256)])
    fr.alpha_composite(L["base"])
    for k_, im in L["lights"].items():
        a = clamp(lvl.get(k_, lvl.get("rest", 1.0)))
        if a <= 0.01: continue
        if a >= 0.99: fr.alpha_composite(im)
        else:
            im2 = im.copy(); im2.putalpha(Image.eval(im.getchannel("A"), lambda v, a=a: int(v * a))); fr.alpha_composite(im2)
    if dim > 0: fr.alpha_composite(Image.new("RGBA", (W, H), (4, 6, 12, int(255 * dim))))
    z = zoom[0] + (zoom[1] - zoom[0]) * ease_io(clamp(t / max(D, 0.1)))
    cx, cy = md_xy(*focus) if focus else (W / 2, (MD_Y0 + 1530) / 2)
    if abs(z - 1) > 1e-3:
        cw, ch = W / z, H / z; x0 = clamp(cx - cw / 2, 0, W - cw); y0 = clamp(cy - ch / 2, 0, H - ch)
        fr = fr.crop((int(x0), int(y0), int(x0 + cw), int(y0 + ch))).resize((W, H), Image.BICUBIC)
        tf = lambda p: ((p[0] - x0) * z, (p[1] - y0) * z)
    else: tf = lambda p: p
    img.alpha_composite(fr)
    return tf

def md_pin(img, p, label, sub, a, col=AMBER, side="r", pulse=0.0, dy=0):
    if a <= 0: return
    x, y = p; lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    r = 16 + 26 * pulse; d.ellipse([x - r, y - r, x + r, y + r], outline=col + (int(200 * a * (1 - pulse)),), width=4)
    d.ellipse([x - 9, y - 9, x + 9, y + 9], fill=col + (int(255 * a),)); img.alpha_composite(lay)
    f1 = F("anton", 40); f2 = F("mono", 22)
    tx = x + 28 if side == "r" else x - 28; anc = "lm" if side == "r" else "rm"; ly = y + dy
    if dy: ImageDraw.Draw(img).line([(x, y), (tx, ly)], fill=col + (int(200 * a),), width=2)
    bb = ImageDraw.Draw(img).textbbox((tx, ly - 14), label, font=f1, anchor=anc); bb2 = ImageDraw.Draw(img).textbbox((tx, ly + 24), sub, font=f2, anchor=anc)
    rect_a(img, (min(bb[0], bb2[0]) - 12, bb[1] - 8, max(bb[2], bb2[2]) + 12, bb2[3] + 8), (6, 8, 14), 0.8 * a, 10)
    text_a(img, (tx, ly - 14), label, f1, WHITE, a, anc); text_a(img, (tx, ly + 24), sub, f2, col, a, anc)

def _md_top(img, a, l1, l2, c1=AMBER, s1=74, s2=104):
    text_a(img, (W / 2, 250), l1, fit_font("anton", s1, l1, W - 120), c1, a, "mm", shadow=12)
    text_a(img, (W / 2, 360), l2, fit_font("anton", s2, l2, W - 100), WHITE, a, "mm", shadow=14)

def sc_md_hook(img, sc, t, D, tg, k):
    off = sc.get("off_at", 3.0); q = ease(clamp((t - off) / 0.8))
    tf = md_map(img, t, D, {"punjab": 1 - 0.92 * q}, focus=(78.5, 27.0), zoom=(1.08, 1.2))
    md_pin(img, tf(md_xy(75.4, 30.85)), "PUNJAB", "ALL DISTRICTS · 8 PM", ease(clamp((t - 0.3) / 0.4)), AMBER, "r", (tg * 0.8) % 1)
    _md_top(img, 1.0, "TOMORROW · 27 NOV · 8 PM", "SIRENS. THEN DARKNESS.")
    nb = ease(clamp((t - sc.get("but_at", D - 2)) / 0.4))
    if nb > 0: _tag(img, (W / 2, 470), "BUT NOT FOR THE FIRST TIME", 54, AMBER, nb)
    chrome(img, tg)

def sc_md_1971(img, sc, t, D, tg, k):
    md_map(img, t, D, {"rest": 0.55}, zoom=(1.0, 1.04), dim=0.35)
    a = ease(clamp(t / 0.35)); y_ = ease(clamp((t - 0.6) / 1.4))
    yr = int(1971 + (2025 - 1971) * y_)
    text_a(img, (W / 2, 300), str(yr), F("anton", 210), AMBER if y_ >= 1 else WHITE, a, "mm", shadow=16)
    text_a(img, (W / 2, 440), "FIRST NATIONWIDE DRILL SINCE 1971", fit_font("anton", 60, "FIRST NATIONWIDE DRILL SINCE 1971", W - 120), WHITE, a, "mm", shadow=10)
    text_a(img, (W / 2, 500), "AS REPORTED · 7 MAY 2025 · \"OPERATION ABHYAAS\"", F("mono", 24), (200, 210, 225), a, "mm", shadow=4)
    da = sc.get("d_at", D * 0.6); b = ease(clamp((t - da) / 1.2))
    if t > da:
        text_a(img, (W / 2, 1060), f"{int(244 * b)}", F("anton", 300), WHITE, clamp((t - da) / 0.3), "mm", shadow=18)
        text_a(img, (W / 2, 1230), "CIVIL DEFENCE DISTRICTS", F("anton", 64), AMBER, clamp((t - da) / 0.3), "mm", shadow=10)
    chrome(img, tg)

def sc_md_timeline(img, sc, t, D, tg, k):
    ev = sc["events"]   # [at, region, label, sub, side]
    lvl = {}
    for e in ev:
        q = ease(clamp((t - e[0]) / 0.6)); lvl[e[1]] = 1 - 0.9 * q
    tf = md_map(img, t, D, lvl, zoom=(1.0, 1.04))
    for e in ev:
        a = ease(clamp((t - e[0]) / 0.4))
        (cx, cy), _, _ = MD_REG[e[1]]
        md_pin(img, tf(md_xy(cx, cy)), e[2], e[3], a, AMBER, e[4], ((tg - e[0]) * 0.8) % 1 if t > e[0] else 0, e[5] if len(e) > 5 else 0)
    a = ease(clamp(t / 0.35)); n = sum(1 for e in ev if t > e[0])
    _md_top(img, a, "2026 SO FAR", (f"{n} STATES & UTs · BLACKOUT DRILLS" if n > 1 else "1 STATE/UT · BLACKOUT DRILL") if n else "AND IT DIDN'T STOP")
    text_a(img, (W / 2, 450), "DRILLS FOUND IN NEWS REPORTS · NOT A COMPLETE LIST", F("mono", 22), (190, 200, 215), a, "mm", shadow=4)
    chrome(img, tg)

def sc_md_why(img, sc, t, D, tg, k):
    md_map(img, t, D, {"rest": 0.5}, zoom=(1.04, 1.0), dim=0.45)
    a = ease(clamp(t / 0.35))
    text_a(img, (W / 2, 300), "WHY?", F("anton", 200), AMBER, a, "mm", shadow=16)
    q = "“AS PER THE DIRECTIVES OF THE MINISTRY OF HOME AFFAIRS”"
    b = ease(clamp((t - sc.get("mha_at", 1.0)) / 0.5))
    rect_a(img, (80, 470, W - 80, 640), (8, 10, 18), 0.85 * b, 22, AMBER, 3)
    text_a(img, (W / 2, 530), q, fit_font("anton", 46, q, W - 220), WHITE, b, "mm")
    text_a(img, (W / 2, 595), "STATE GOVERNMENT STATEMENTS · PUNJAB, UP, BIHAR, MEGHALAYA", fit_font("mono", 22, "STATE GOVERNMENT STATEMENTS · PUNJAB, UP, BIHAR, MEGHALAYA", W - 220), (190, 200, 215), b, "mm")
    text_a(img, (W / 2, 760), "TO TEST", F("anton", 56), (200, 210, 225), ease(clamp((t - sc.get("chips_at", [2, 3, 4])[0] + 0.3) / 0.4)), "mm")
    for i, (lbl, at) in enumerate(zip(["AIR RAID SIRENS", "BLACKOUT", "RESCUE TEAMS"], sc.get("chips_at", [2, 3, 4]))):
        c = ease(clamp((t - at) / 0.4)); y = 860 + i * 150
        rect_a(img, (190, y, W - 190, y + 120), (10, 12, 20), 0.85 * c, 60, AMBER, 3)
        text_a(img, (W / 2, y + 60), lbl, F("anton", 64), WHITE, c, "mm")
    chrome(img, tg)

def _wave(img, box, kind, t, a, col):
    x0, y0, x1, y1 = box; d = ImageDraw.Draw(img); pts = []
    for i in range(200):
        u = i / 199; x = x0 + u * (x1 - x0)
        if kind == "warn": v = 0.5 + 0.38 * math.sin(2 * math.pi * (u * 2.2 - t * 0.5))
        else: v = 0.2 + 0.01 * math.sin(u * 40 + t * 6)
        pts.append((x, y0 + v * (y1 - y0)))
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); dl = ImageDraw.Draw(lay); dl.line(pts, fill=col + (int(255 * a),), width=8)
    img.alpha_composite(lay.filter(ImageFilter.GaussianBlur(6))); ImageDraw.Draw(img).line(pts, fill=(255, 255, 255, int(255 * a)), width=3)

def sc_md_siren(img, sc, t, D, tg, k):
    md_map(img, t, D, {"rest": 0.4}, zoom=(1.0, 1.0), dim=0.55)
    a = ease(clamp(t / 0.35)); _md_top(img, a, "IF YOU HEAR A SIREN", "KNOW THE TWO SIGNALS", AMBER, 64, 92)
    for j, (at, kind, ttl, sub, col) in enumerate([(sc.get("w_at", 1.2), "warn", "AIR RAID WARNING", "RISING & FALLING · 2 MIN", (255, 120, 80)),
                                                    (sc.get("c_at", 5.0), "clear", "ALL CLEAR", "STEADY HIGH TONE · 2 MIN", (120, 225, 150))]):
        b = ease(clamp((t - at) / 0.45)); y = 520 + j * 470
        if b <= 0: continue
        rect_a(img, (70, y, W - 70, y + 410), (8, 10, 18), 0.88 * b, 28, col, 3)
        text_a(img, (110, y + 60), ttl, F("anton", 66), col, b, "lm"); text_a(img, (110, y + 125), sub, F("mono", 28), WHITE, b, "lm")
        text_a(img, (W - 110, y + 60), "PITCH", F("mono", 22), (170, 180, 200), b * 0.8, "rm")
        _wave(img, (110, y + 180, W - 110, y + 380), kind, t, b, col)
    text_a(img, (W / 2, 1490), "AS ANNOUNCED BY PUNJAB GOVT FOR 27 NOV DRILL", F("mono", 22), (180, 190, 205), a, "mm", shadow=4)
    chrome(img, tg)

def sc_md_outro(img, sc, t, D, tg, k):
    md_map(img, t, D, {"rest": 1.0}, zoom=(1.06, 1.0), dim=0.15)
    a = ease(clamp(t / 0.35))
    _md_top(img, a, "YOUR CITY?", "HAD A DRILL? COMMENT ↓", AMBER, 90, 84)
    st = sc.get("card_at", max(1.2, D - 4.0)); a2 = clamp((t - st) / 0.35); p = back((t - st) / 0.5)
    rect_a(img, (60, 1290, W - 60, 1530), (14, 10, 22), a2 * 0.95, 30, AMBER, 3)
    big = R.LOGO.resize((140, 140), Image.LANCZOS); paste_a(img, big, (95, 1340), a2)
    text_a(img, (265, 1350), "UNKNOWN UNCOVERED", F("unb", 40, 800), WHITE, a2)
    rect_a(img, (265, 1420, 265 + int(330 * clamp(p, 0, 1.15)), 1496), (230, 30, 40), a2, 38)
    text_a(img, (290, 1458), "SUBSCRIBE", F("disp", 36, "Black"), WHITE, clamp((t - st - 0.25) / 0.2), "lm")
    rect_a(img, (615, 1420, 615 + int(330 * clamp(back((t - st - 0.3) / 0.5), 0, 1.15)), 1496), None, clamp((t - st - 0.3) / 0.3), 38, WHITE, 3)
    text_a(img, (645, 1458), "FOLLOW", F("disp", 36, "Black"), WHITE, clamp((t - st - 0.5) / 0.2), "lm")
    chrome(img, tg)

R.SCENE_FN.update({"md_hook": sc_md_hook, "md_1971": sc_md_1971, "md_timeline": sc_md_timeline, "md_why": sc_md_why, "md_siren": sc_md_siren, "md_outro": sc_md_outro})


# ---------------------------------------------------------------- reel 036 v2: tilted "camera" night map (perspective warp, depth blur, bloom, light beams)
MC = 2400                                   # map canvas (square) covering MD_BOX
def mc_xy(lon, lat):
    lon0, lon1, lat0, lat1 = MD_BOX; s = MC / max((lon1 - lon0) * MD_SX, (lat1 - lat0))
    ox = (MC - (lon1 - lon0) * MD_SX * s) / 2; oy = (MC - (lat1 - lat0) * s) / 2
    return (ox + (lon - lon0) * MD_SX * s, oy + (lat1 - lat) * s)
_M2 = {}
def m2_layers():
    if _M2: return _M2
    g = json.load(open(os.path.join(R.ASSETS, "countries.geojson")))
    ind = [f for f in g["features"] if f["properties"].get("ISO_A2") == "IN" or f["properties"].get("ADMIN") == "India"][0]["geometry"]
    polys = ind["coordinates"] if ind["type"] == "MultiPolygon" else [ind["coordinates"]]
    base = Image.new("RGBA", (MC, MC), (5, 8, 14, 255)); d = ImageDraw.Draw(base)
    for gl in range(-180, 181, 2):          # faint graticule on the "table"
        x0, _ = mc_xy(gl, 0); d.line([(x0, 0), (x0, MC)], fill=(18, 28, 44, 255), width=2)
        _, y0 = mc_xy(0, gl); d.line([(0, y0), (MC, y0)], fill=(18, 28, 44, 255), width=2)
    mask = Image.new("L", (MC, MC), 0); dm = ImageDraw.Draw(mask)
    P = [[mc_xy(x, y) for x, y in poly[0]] for poly in polys]
    for pts in P:
        if len(pts) > 2: d.polygon([(x, y + 22) for x, y in pts], fill=(10, 16, 28, 255))      # slab side
    for pts in P:
        if len(pts) > 2: d.polygon(pts, fill=(18, 27, 44, 255)); dm.polygon(pts, fill=255)
    tex = (np.random.default_rng(5).normal(0, 1, (MC // 8, MC // 8)) * 6).astype(np.int16)
    tex = Image.fromarray(np.clip(128 + tex, 0, 255).astype(np.uint8)).resize((MC, MC), Image.BICUBIC).filter(ImageFilter.GaussianBlur(3))
    shade = Image.new("RGBA", (MC, MC), (40, 60, 90, 0)); shade.putalpha(ImageChops.multiply(Image.eval(tex, lambda v: max(0, v - 118) * 6), mask))
    base.alpha_composite(shade)
    edge = Image.new("RGBA", (MC, MC), (0, 0, 0, 0)); de = ImageDraw.Draw(edge)
    for pts in P:
        if len(pts) > 2: de.line(pts + [pts[0]], fill=(120, 175, 235, 255), width=5)
    base.alpha_composite(edge.filter(ImageFilter.GaussianBlur(14))); base.alpha_composite(edge)
    rng = np.random.default_rng(36); M = np.array(mask) > 0; pts = []
    for _, la, lo, w in MD_CITIES:
        n = int(140 + w * 160); sg = 0.05 + 0.025 * w
        rr = np.abs(rng.normal(0, sg, n)) ** 1.3 * 2.2; th = rng.uniform(0, 2 * np.pi, n)
        pts += [(lo + r * np.cos(a), la + r * np.sin(a), 1.0 + w / 10 * (1 - min(1, r / (3 * sg)))) for r, a in zip(rr, th)]
        pts += [(lo, la, 3.0)]
    for _ in range(140):                    # highway-like strings between nearby cities
        a, b = rng.choice(len(MD_CITIES), 2, replace=False); A, B = MD_CITIES[a], MD_CITIES[b]
        if (A[1] - B[1]) ** 2 + (A[2] - B[2]) ** 2 > 30: continue
        for u in rng.uniform(0, 1, 60): pts.append((A[2] + (B[2] - A[2]) * u + rng.normal(0, 0.04), A[1] + (B[1] - A[1]) * u + rng.normal(0, 0.04), 0.5))
    lo_ = rng.uniform(MD_BOX[0], MD_BOX[1], 26000); la_ = rng.uniform(MD_BOX[2], MD_BOX[3], 26000)
    pts += [(a, b, 0.25) for a, b in zip(lo_, la_)]
    lay = {k_: Image.new("L", (MC, MC), 0) for k_ in list(MD_REG) + ["rest"]}; dr = {k_: ImageDraw.Draw(v) for k_, v in lay.items()}
    for lo, la, wt in pts:
        x, y = mc_xy(lo, la); xi, yi = int(x), int(y)
        if not (0 <= xi < MC and 0 <= yi < MC) or not M[yi, xi]: continue
        r = 1.3 if wt < 0.6 else (1.9 if wt < 1.5 else 3.2); v = int(255 * min(1.0, 0.25 + 0.3 * wt))
        dr[md_region(lo, la)].ellipse([x - r, y - r, x + r, y + r], fill=v)
    out = {}
    for k_, L in lay.items():
        glowL = L.filter(ImageFilter.GaussianBlur(5))
        rgba = Image.new("RGBA", (MC, MC), (255, 170, 80, 0)); rgba.putalpha(Image.eval(glowL, lambda v: min(255, int(v * 2.0))))
        c2 = Image.new("RGBA", (MC, MC), (255, 238, 200, 0)); c2.putalpha(L); rgba.alpha_composite(c2); out[k_] = rgba
    _M2.update(base=base, lights=out); return _M2

def _homog(src, dst):
    A = []; bvec = []
    for (x, y), (u, v) in zip(src, dst):
        A.append([x, y, 1, 0, 0, 0, -u * x, -u * y]); bvec.append(u)
        A.append([0, 0, 0, x, y, 1, -v * x, -v * y]); bvec.append(v)
    h = np.linalg.solve(np.array(A, float), np.array(bvec, float)); return np.append(h, 1).reshape(3, 3)

def m2_cam(focus, dist, tilt):
    """pinhole camera over the flat map: looks at map point `focus` (lon,lat) from pitch phi (90 deg = top-down),
    `dist` = canvas px spanning the screen width at the focus. Returns the canvas->screen homography."""
    fx, fy = mc_xy(*focus); phi = math.radians(90 - 52 * tilt); d = 3000.0; f = W * d / dist
    C = np.array([0, -d * math.cos(phi), d * math.sin(phi)]); fwd = -C / np.linalg.norm(C)
    right = np.array([1.0, 0, 0]); up = np.cross(right, fwd); up = up / np.linalg.norm(up)
    def pj(x, y):
        v = np.array([x - fx, fy - y, 0.0]) - C; zc = v @ fwd
        return (540 + f * (v @ right) / zc, 1060 - f * (v @ up) / zc)
    src = [(fx - 600, fy - 600), (fx + 600, fy - 600), (fx + 600, fy + 600), (fx - 600, fy + 600)]
    return _homog(src, [pj(*p_) for p_ in src])

def m2_frame(img, t, D, lvl, cam0, cam1, dim=0.0, dof=1.0):
    """render the tilted map; cam = (focus(lon,lat), dist, tilt) eased from cam0 to cam1 across the scene. returns proj(lon,lat)->screen."""
    L = m2_layers(); k = ease_io(clamp(t / max(D, 0.1)))
    f = (cam0[0][0] + (cam1[0][0] - cam0[0][0]) * k, cam0[0][1] + (cam1[0][1] - cam0[0][1]) * k)
    Hm = m2_cam(f, cam0[1] + (cam1[1] - cam0[1]) * k, cam0[2] + (cam1[2] - cam0[2]) * k)
    key = tuple(round(clamp(lvl.get(r_, lvl.get("rest", 1.0))), 2) for r_ in list(MD_REG) + ["rest"])
    can = _M2.get(("can", key))
    if can is None:
        can = L["base"].copy()
        for r_, a in zip(list(MD_REG) + ["rest"], key):
            if a <= 0.01: continue
            im = L["lights"][r_]
            if a < 0.99: im = im.copy(); im.putalpha(Image.eval(im.getchannel("A"), lambda v, a=a: int(v * a)))
            can.alpha_composite(im)
        if len([x for x in _M2 if isinstance(x, tuple)]) > 6:
            for x in [x for x in _M2 if isinstance(x, tuple)][:3]: _M2.pop(x)
        _M2[("can", key)] = can
    Hi = np.linalg.inv(Hm); Hi = Hi / Hi[2, 2]
    fr = can.transform((W, H), Image.PERSPECTIVE, tuple(Hi.flatten()[:8]), Image.BILINEAR, fillcolor=(5, 8, 14, 255))
    # depth of field: blur the far (upper) part
    if dof > 0:
        bl = fr.filter(ImageFilter.GaussianBlur(5 * dof)); m = Image.linear_gradient("L").resize((W, H)).transpose(Image.FLIP_TOP_BOTTOM)
        m = Image.eval(m, lambda v: int(clamp((v - 110) / 120.0) * 255)); fr = Image.composite(bl, fr, m)
    bloom = fr.resize((W // 4, H // 4)).filter(ImageFilter.GaussianBlur(10)).resize((W, H), Image.BILINEAR)
    fr = ImageChops.add(fr.convert("RGB"), Image.eval(bloom.convert("RGB"), lambda v: int(v * 0.45))).convert("RGBA")
    if dim > 0: fr.alpha_composite(Image.new("RGBA", (W, H), (4, 6, 12, int(255 * dim))))
    sky = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ds = ImageDraw.Draw(sky)
    for i in range(0, 520, 4): ds.rectangle([0, i, W, i + 4], fill=(3, 5, 10, int(255 * (1 - i / 520) ** 1.4)))
    fr.alpha_composite(sky); img.alpha_composite(fr)
    def proj(lon, lat):
        x, y = mc_xy(lon, lat); v = Hm @ np.array([x, y, 1.0]); return (v[0] / v[2], v[1] / v[2])
    return proj

def m2_beam(img, p, label, sub, a, col=AMBER, h=150, side=0):
    if a <= 0: return
    x, y = p; top = y - h * ease(a)
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    for i in range(6): d.line([(x, y), (x, top)], fill=col + (int(40 * a),), width=14 - 2 * i)
    d.line([(x, y), (x, top)], fill=(255, 240, 210, int(230 * a)), width=3)
    d.ellipse([x - 10, y - 5, x + 10, y + 5], fill=col + (int(255 * a),)); img.alpha_composite(lay.filter(ImageFilter.GaussianBlur(1)))
    f1 = F("anton", 42); f2 = F("mono", 22); tx = x + side
    bb = ImageDraw.Draw(img).textbbox((tx, top - 46), label, font=f1, anchor="mm"); bb2 = ImageDraw.Draw(img).textbbox((tx, top - 14), sub, font=f2, anchor="mm")
    rect_a(img, (min(bb[0], bb2[0]) - 14, bb[1] - 8, max(bb[2], bb2[2]) + 14, bb2[3] + 10), (6, 8, 14), 0.82 * a, 10, col, 2)
    text_a(img, (tx, top - 46), label, f1, WHITE, a, "mm"); text_a(img, (tx, top - 14), sub, f2, col, a, "mm")

def _hd(img, a, l1, l2, c1=AMBER, s1=70, s2=110, y=230):
    text_a(img, (W / 2, y), l1, fit_font("anton", s1, l1, W - 120), c1, a, "mm", shadow=12)
    text_a(img, (W / 2, y + 112), l2, fit_font("anton", s2, l2, W - 90), WHITE, a, "mm", shadow=16)

CAM_IN = ((79.5, 22.5), 1900, 0.55)
def sc_m2_hook(img, sc, t, D, tg, k):
    off = sc.get("off_at", 3.0); q = ease(clamp((t - off) / 1.0))
    pr = m2_frame(img, t, D, {"punjab": 1 - 0.95 * q}, ((75.8, 29.0), 1050, 0.75), ((75.5, 30.0), 820, 0.8))
    m2_beam(img, pr(75.4, 30.85), "PUNJAB", "ALL DISTRICTS", ease(clamp((t - 0.2) / 0.5)), AMBER, 170)
    _hd(img, 1.0, "27 NOVEMBER 2026 · 8 PM", "SIRENS. THEN DARKNESS.")
    nb = ease(clamp((t - sc.get("but_at", D - 2)) / 0.4))
    if nb > 0: _tag(img, (W / 2, 520), "THE REAL STORY: 54 YEARS OLD", 56, AMBER, nb)
    chrome(img, tg)

def sc_m2_1971(img, sc, t, D, tg, k):
    m2_frame(img, t, D, {"rest": 0.35}, ((80, 21), 2300, 0.5), ((80, 22), 2100, 0.55), dim=0.25)
    a = ease(clamp(t / 0.3)); g = ease(clamp((t - 0.5) / max(1.0, D - 2.0)))
    text_a(img, (W / 2, 250), "1971", F("anton", 120), (200, 210, 225), a, "mm", shadow=12)
    text_a(img, (W / 2, 330), "↓", F("anton", 60), (200, 210, 225), a, "mm")
    text_a(img, (W / 2, 520), f"{int(round(54 * g))}", F("anton", 330), AMBER, a, "mm", shadow=20)
    text_a(img, (W / 2, 730), "YEARS WITHOUT A DRILL THIS BIG", fit_font("anton", 62, "YEARS WITHOUT A DRILL THIS BIG", W - 120), WHITE, a, "mm", shadow=12)
    text_a(img, (W / 2, 800), "AS REPORTED BY NEWS MEDIA, MAY 2025", F("mono", 24), (190, 200, 215), a, "mm", shadow=4)
    chrome(img, tg)

def sc_m2_2025(img, sc, t, D, tg, k):
    pr = m2_frame(img, t, D, {"rest": 1.0}, ((80, 22), 2100, 0.55), ((80, 22.5), 1900, 0.6))
    a = ease(clamp(t / 0.3)); da = sc.get("d_at", 1.5); b = ease(clamp((t - da) / 1.4))
    cx, cy = pr(80, 22.5)
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    for i in range(4):                       # one-day pulse spreading over the country (abstract, no district positions)
        r = ((t * 260 + i * 230) % 920); al = int(120 * (1 - r / 920) * a)
        d.ellipse([cx - r, cy - r * 0.42, cx + r, cy + r * 0.42], outline=AMBER + (al,), width=4)
    img.alpha_composite(lay)
    _hd(img, a, "7 MAY 2025 · ONE DAY", "NATIONWIDE DRILL", y=230)
    if t > da:
        text_a(img, (W / 2, 560), f"{int(244 * b)}", F("anton", 230), WHITE, clamp((t - da) / 0.3), "mm", shadow=18)
        text_a(img, (W / 2, 710), "CIVIL DEFENCE DISTRICTS", F("anton", 62), AMBER, clamp((t - da) / 0.3), "mm", shadow=10)
    chrome(img, tg)

def sc_m2_timeline(img, sc, t, D, tg, k):
    ev = sc["events"]; lvl = {}
    for e in ev: lvl[e[1]] = 1 - 0.93 * ease(clamp((t - e[0]) / 0.7))
    pr = m2_frame(img, t, D, lvl, ((83, 24.5), 1800, 0.6), ((83, 25), 1650, 0.65))
    for e in ev:
        a = ease(clamp((t - e[0]) / 0.45)); (cx, cy), _, _ = MD_REG[e[1]]
        m2_beam(img, pr(cx, cy), e[2], e[3], a, AMBER, e[4] if len(e) > 4 else 150, e[5] if len(e) > 5 else 0)
    a = ease(clamp(t / 0.3)); n = sum(1 for e in ev if t > e[0])
    _hd(img, a, "AND IT DIDN'T STOP", f"2026: {n} STATES & UTs" if n > 1 else ("2026: 1 STATE/UT" if n else "2026"), y=230)
    text_a(img, (W / 2, 440), "DRILLS FOUND IN NEWS REPORTS · NOT A COMPLETE LIST", F("mono", 22), (190, 200, 215), a, "mm", shadow=4)
    chrome(img, tg)

def sc_m2_why(img, sc, t, D, tg, k):
    m2_frame(img, t, D, {"rest": 0.5}, ((80, 22), 2000, 0.6), ((80, 22), 2200, 0.55), dim=0.5)
    sc2 = dict(sc); sc_md_why_body(img, sc2, t, D); chrome(img, tg)

def sc_md_why_body(img, sc, t, D):
    a = ease(clamp(t / 0.35))
    text_a(img, (W / 2, 290), "WHY?", F("anton", 200), AMBER, a, "mm", shadow=16)
    q = "“AS PER THE DIRECTIVES OF THE MINISTRY OF HOME AFFAIRS”"; b = ease(clamp((t - sc.get("mha_at", 1.0)) / 0.5))
    rect_a(img, (80, 470, W - 80, 640), (8, 10, 18), 0.88 * b, 22, AMBER, 3)
    text_a(img, (W / 2, 530), q, fit_font("anton", 46, q, W - 220), WHITE, b, "mm")
    s2 = "STATE GOVERNMENT STATEMENTS · PUNJAB, UP, BIHAR, MEGHALAYA"
    text_a(img, (W / 2, 595), s2, fit_font("mono", 22, s2, W - 220), (190, 200, 215), b, "mm")
    ch = sc.get("chips_at", [2, 3, 4])
    text_a(img, (W / 2, 760), "TO TEST", F("anton", 56), (200, 210, 225), ease(clamp((t - ch[0] + 0.3) / 0.4)), "mm")
    for i, (lbl, at) in enumerate(zip(["AIR RAID SIRENS", "BLACKOUT", "RESCUE TEAMS"], ch)):
        c = ease(clamp((t - at) / 0.4)); y = 860 + i * 150
        rect_a(img, (190, y, W - 190, y + 120), (10, 12, 20), 0.88 * c, 60, AMBER, 3); text_a(img, (W / 2, y + 60), lbl, F("anton", 64), WHITE, c, "mm")

def sc_m2_siren(img, sc, t, D, tg, k):
    m2_frame(img, t, D, {"rest": 0.4}, ((80, 22), 2200, 0.55), ((80, 22), 2000, 0.6), dim=0.6)
    a = ease(clamp(t / 0.35)); _hd(img, a, "IF YOU HEAR A SIREN", "KNOW THE TWO SIGNALS", AMBER, 64, 92)
    for j, (at, kind, ttl, sub, col) in enumerate([(sc.get("w_at", 1.2), "warn", "AIR RAID WARNING", "RISING & FALLING · 2 MIN", (255, 120, 80)),
                                                    (sc.get("c_at", 5.0), "clear", "ALL CLEAR", "STEADY HIGH TONE · 2 MIN", (120, 225, 150))]):
        b = ease(clamp((t - at) / 0.45)); y = 520 + j * 470
        if b <= 0: continue
        rect_a(img, (70, y, W - 70, y + 410), (8, 10, 18), 0.9 * b, 28, col, 3)
        text_a(img, (110, y + 60), ttl, F("anton", 66), col, b, "lm"); text_a(img, (110, y + 125), sub, F("mono", 28), WHITE, b, "lm")
        _wave(img, (110, y + 180, W - 110, y + 380), kind, t, b, col)
    text_a(img, (W / 2, 1490), "AS ANNOUNCED BY PUNJAB GOVT FOR THE 27 NOV DRILL", F("mono", 22), (180, 190, 205), a, "mm", shadow=4)
    chrome(img, tg)

def sc_m2_outro(img, sc, t, D, tg, k):
    m2_frame(img, t, D, {"rest": 1.0}, ((80, 22), 1900, 0.6), ((80, 21.5), 2400, 0.5), dim=0.1)
    a = ease(clamp(t / 0.3))
    text_a(img, (W / 2, 230), "54 YEARS: NONE THIS BIG", fit_font("anton", 70, "54 YEARS: NONE THIS BIG", W - 120), (200, 210, 225), a, "mm", shadow=12)
    text_a(img, (W / 2, 340), "NOW: AGAIN AND AGAIN", fit_font("anton", 100, "NOW: AGAIN AND AGAIN", W - 100), AMBER, a, "mm", shadow=16)
    qa = ease(clamp((t - sc.get("q_at", 2.5)) / 0.4))
    if qa > 0: _tag(img, (W / 2, 470), "DRILL IN YOUR CITY? COMMENT ↓", 50, WHITE, qa)
    st = sc.get("card_at", max(1.2, D - 3.5)); a2 = clamp((t - st) / 0.35); p = back((t - st) / 0.5)
    rect_a(img, (60, 1290, W - 60, 1530), (14, 10, 22), a2 * 0.95, 30, AMBER, 3)
    big = R.LOGO.resize((140, 140), Image.LANCZOS); paste_a(img, big, (95, 1340), a2)
    text_a(img, (265, 1350), "UNKNOWN UNCOVERED", F("unb", 40, 800), WHITE, a2)
    rect_a(img, (265, 1420, 265 + int(330 * clamp(p, 0, 1.15)), 1496), (230, 30, 40), a2, 38)
    text_a(img, (290, 1458), "SUBSCRIBE", F("disp", 36, "Black"), WHITE, clamp((t - st - 0.25) / 0.2), "lm")
    rect_a(img, (615, 1420, 615 + int(330 * clamp(back((t - st - 0.3) / 0.5), 0, 1.15)), 1496), None, clamp((t - st - 0.3) / 0.3), 38, WHITE, 3)
    text_a(img, (645, 1458), "FOLLOW", F("disp", 36, "Black"), WHITE, clamp((t - st - 0.5) / 0.2), "lm")
    chrome(img, tg)

R.SCENE_FN.update({"m2_hook": sc_m2_hook, "m2_1971": sc_m2_1971, "m2_2025": sc_m2_2025, "m2_timeline": sc_m2_timeline, "m2_why": sc_m2_why,
                   "m2_siren": sc_m2_siren, "m2_outro": sc_m2_outro})


# ---------------------------------------------------------------- reel 036 (BrahMos style): photo-led why + siren scenes
def sc_mdp_why(img, sc, t, D, tg, k):
    sc_bm_twist(img, sc, t, D, tg, k)
    qa = sc.get("q_at", D - 3.0)
    if t > qa:
        b = ease(clamp((t - qa) / 0.45))
        rect_a(img, (90, 1250, W - 90, 1400), (8, 10, 14), 0.82 * b, 24, T["accent"], 4)
        text_a(img, (W / 2, 1325 + 12 * (1 - b)), sc.get("q", ""), fit_font("anton", 70, sc.get("q", ""), W - 240), WHITE, b, "mm")

def sc_mdp_siren(img, sc, t, D, tg, k):
    cine_bg(img, sc, t, D, k, dark=0.62); A = T["accent"]; a = ease(clamp(t / 0.4))
    text_a(img, (W / 2, 280), "IF YOU HEAR A SIREN", F("mono", 34), A, a, "mm", shadow=4)
    for j, (at, kind, ttl, sub, col) in enumerate([(sc.get("w_at", 1.0), "warn", "DANGER WARNING", "RISING & FALLING · 2 MIN", (255, 110, 80)),
                                                    (sc.get("c_at", 4.0), "clear", "ALL CLEAR", "STEADY HIGH TONE · 2 MIN", (120, 225, 150))]):
        b = ease(clamp((t - at) / 0.45)); y = 400 + j * 450
        if b <= 0: continue
        rect_a(img, (90, y, W - 90, y + 400), (6, 8, 12), 0.66 * b, 18); rect_a(img, (90, y, 97, y + 400), col, b)
        text_a(img, (140 + 30 * (1 - b), y + 70), ttl, F("anton", 84), col, b, "lm"); text_a(img, (140, y + 140), sub, F("mono", 28), WHITE, b, "lm")
        _wave(img, (140, y + 190, W - 140, y + 370), kind, t, b, col)
    text_a(img, (W / 2, 1300), "AS ANNOUNCED BY PUNJAB GOVT FOR 27 NOV", F("mono", 24), (210, 210, 205), a, "mm", shadow=4)
    credit(img, sc.get("bg"), a); chrome(img, tg)

R.SCENE_FN.update({"mdp_why": sc_mdp_why, "mdp_siren": sc_mdp_siren})


# ---------------------------------------------------------------- reel 038: India's lines of credit (neighbour arcs on the globe)
def sc_ln_map(img, sc, t, D, tg, k):
    cine_bg(img, sc, t, D, k, dark=0.62); A = T["accent"]
    G = R.GLOBE; c = sc.get("center", [18.0, 84.0]); lat0, lon0 = c[0], c[1] + 3 * ease_io(clamp(t / max(D, 1)))
    codes = ["IN"] + [b[0] for b in sc["items"]]
    g = G.render(lat0, lon0, highlight=codes, hl_alpha=0.85, dim_others=0.0)
    gr = sc.get("gr", 600); s_ = gr / G.R; gs = g.resize((int(g.width * s_), int(g.height * s_)), Image.LANCZOS)
    cx, cy = W / 2, 900; a = clamp((t - 0.1) / 0.5)
    paste_a(img, gs, (cx - gs.width / 2, cy - gs.height / 2), a)
    def P(lo, la):
        p, v = G.project(np.radians([lo]), np.radians([la]), math.radians(lat0), math.radians(lon0))
        return cx + (p[0][0] - G.S / 2) * s_, cy + (p[0][1] - G.S / 2) * s_
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    ix, iy = P(78.0, 21.5); glow_dot(lay, ix, iy, 9, (255, 160, 60), a)
    text_a(img, (W / 2, 280), sc.get("kicker", ""), F("mono", 32), A, ease(clamp(t / 0.4)), "mm", shadow=4)
    ats = sc.get("i_at", [0.8, 1.6, 2.4, 3.2])
    for i, it in enumerate(sc["items"]):
        cc, nm, val, lo, la, side = it; b = clamp((t - ats[i]) / 0.8)
        if b <= 0: continue
        x1, y1 = P(lo, la); mx, my = (ix + x1) / 2, min(iy, y1) - 90
        pts = [((1 - f) ** 2 * ix + 2 * (1 - f) * f * mx + f * f * x1, (1 - f) ** 2 * iy + 2 * (1 - f) * f * my + f * f * y1) for f in np.linspace(0, ease(b), 40)]
        d.line(pts, fill=A + (230,), width=4)
        if b >= 1:
            glow_dot(lay, x1, y1, 8, A); top = i == len(sc["items"]) - 1
            sd = 1 if side == "r" else -1; fl = R.flag(cc, 58)
            tx = x1 + 22 * sd; anc = "lm" if sd > 0 else "rm"
            bw = max(F("anton", 46 if top else 36).getlength(val), F("mono", 24).getlength(nm)) + 90
            bx0 = tx if sd > 0 else tx - bw
            rect_a(img, (bx0 - 8, y1 - 52, bx0 + bw + 8, y1 + 46), (6, 8, 14), 0.78, 12, A if top else None, 3 if top else 0)
            lay.alpha_composite(fl, (int(bx0 + 4), int(y1 - 42)))
            d.text((bx0 + 74, y1 - 18), val, font=F("anton", 46 if top else 36), fill=(A if top else (255, 255, 255)) + (255,), anchor="lm")
            d.text((bx0 + 74, y1 + 24), nm, font=F("mono", 24), fill=(220, 220, 220, 255), anchor="lm")
    img.alpha_composite(lay)
    na = sc.get("note_at", D - 2.0)
    if t > na and sc.get("note"):
        b = ease(clamp((t - na) / 0.5))
        rect_a(img, (110, 1330, W - 110, 1430), (8, 10, 14), 0.8 * b, 18, A, 3)
        text_a(img, (W / 2, 1380), sc["note"], fit_font("anton", 50, sc["note"], W - 280), WHITE, b, "mm")
    credit(img, sc.get("bg"), a); chrome(img, tg)

R.SCENE_FN.update({"ln_map": sc_ln_map})



# ---------------------------------------------------------------- reel 037: space junk + India's space watchmen (animated space scenes)
_SJ = {}
def sj_stars(img, t, seed=7):
    if "stars" not in _SJ:
        r = np.random.default_rng(seed); n = 520
        _SJ["stars"] = np.stack([r.uniform(0, W, n), r.uniform(0, H, n), r.uniform(0.3, 1, n) ** 3, r.uniform(0, 6.28, n)], 1)
        neb = Image.new("RGBA", (W, H), (3, 5, 12, 255)); d = ImageDraw.Draw(neb)
        d.ellipse([-300, 200, 700, 900], fill=(30, 40, 90, 120)); d.ellipse([500, 1100, 1400, 1900], fill=(70, 30, 80, 90))
        _SJ["neb"] = neb.filter(ImageFilter.GaussianBlur(140))
    img.alpha_composite(_SJ["neb"]); d = ImageDraw.Draw(img)
    for x, y, b, ph in _SJ["stars"]:
        tw = 0.6 + 0.4 * math.sin(t * 2 + ph); v = int(110 + 145 * b * tw); r_ = 1 + 1.6 * b
        d.ellipse([x - r_, y - r_, x + r_, y + r_], fill=(v, v, min(255, v + 20), 255))

SJ_COL = {"US": (110, 170, 255), "RU": (255, 110, 90), "CN": (255, 205, 80), "IN": (120, 235, 150), "XX": (190, 190, 200)}
def sj_cloud(n=1600, seed=11):
    key = ("cloud", n)
    if key not in _SJ:
        r = np.random.default_rng(seed)
        share = [("US", 14536), ("RU", 6631), ("CN", 5446), ("XX", 3029), ("IN", 195)]
        tot = sum(v for _, v in share); who = []
        for c, v in share: who += [c] * max(1, round(n * v / tot))
        who = who[:n]; r.shuffle(who)
        rad = np.where(r.random(n) < 0.85, r.uniform(1.06, 1.35, n), r.uniform(1.5, 2.1, n))
        _SJ[key] = dict(who=who, rad=rad, inc=r.uniform(0, math.pi, n), raan=r.uniform(0, 2 * math.pi, n), ph=r.uniform(0, 2 * math.pi, n))
    return _SJ[key]

def sj_draw_cloud(lay, cx, cy, gr, t, frac=1.0, tilt=0.35, spin=0.0, only=None, dim=1.0, n=1600):
    c = sj_cloud(n); d = ImageDraw.Draw(lay); m = int(len(c["who"]) * frac)
    w = 0.55 * c["rad"] ** -1.5
    u = c["ph"][:m] + w[:m] * t
    x = np.cos(u); y = np.sin(u) * np.cos(c["inc"][:m]); z = np.sin(u) * np.sin(c["inc"][:m])
    ca, sa = np.cos(c["raan"][:m] + spin), np.sin(c["raan"][:m] + spin)
    X = x * ca - y * sa; Y = x * sa + y * ca; Z = z
    ct, st = math.cos(tilt), math.sin(tilt)
    Yv = Y * ct - Z * st; Zv = Y * st + Z * ct
    rr = c["rad"][:m]; px = cx + X * rr * gr; py = cy - Zv * rr * gr; depth = Yv
    for j in np.argsort(-depth):
        behind = depth[j] > 0 and (X[j] ** 2 + Zv[j] ** 2) * rr[j] ** 2 < 1.0
        if behind: continue
        cc = c["who"][j]; col = SJ_COL[cc]
        a = dim if (only is None or cc in only) else 0.12
        r_ = 2.2 if cc != "IN" else 3.2
        d.ellipse([px[j] - r_, py[j] - r_, px[j] + r_, py[j] + r_], fill=col + (int(235 * a),))

def sj_globe(img, cx, cy, gr, t, lon_rate=4.0, hl=None, a=1.0):
    G = R.GLOBE; g = G.render(15.0, 70.0 + lon_rate * t, highlight=hl, hl_alpha=0.8, dim_others=0.0)
    s_ = gr / G.R; gs = g.resize((int(g.width * s_), int(g.height * s_)), Image.LANCZOS)
    glow = Image.new("RGBA", (int(gr * 2.8), int(gr * 2.8)), (0, 0, 0, 0)); c_ = gr * 1.4
    ImageDraw.Draw(glow).ellipse([c_ - gr * 1.06, c_ - gr * 1.06, c_ + gr * 1.06, c_ + gr * 1.06], fill=(80, 150, 255, int(110 * a)))
    img.alpha_composite(glow.filter(ImageFilter.GaussianBlur(gr * 0.08)), (int(cx - c_), int(cy - c_)))
    paste_a(img, gs, (cx - gs.width / 2, cy - gs.height / 2), a)

def sc_sj_hook(img, sc, t, D, tg, k):
    sj_stars(img, t); gr = 300; cx, cy = W / 2, 930
    sj_globe(img, cx, cy, gr, t)
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); sj_draw_cloud(lay, cx, cy, gr, t + 3, frac=min(1, 0.7 + t / 4), spin=0.05 * t)
    img.alpha_composite(lay)
    g = 0.62 + 0.38 * ease(clamp(t / 2.0)); n = int(round(sc.get("n", 30000) * g))
    text_a(img, (W / 2, 300), f"{n:,}{sc.get('plus', '+')}", F("anton", 190), WHITE, 1.0, "mm", shadow=16)
    text_a(img, (W / 2, 430), sc.get("lbl", ""), fit_font("anton", 62, sc.get("lbl", ""), W - 140), (150, 200, 255), 1.0, "mm", shadow=8)
    qa = sc.get("q_at", 5.0)
    if t > qa:
        b = ease(clamp((t - qa) / 0.4)); s_ = 1.25 - 0.25 * b
        text_a(img, (W / 2, 1330), sc.get("q", ""), F("anton", int(120 * s_)), T["accent"], b, "mm", shadow=14)
    text_a(img, (W / 2, 1430), sc.get("src", ""), F("mono", 24), (190, 200, 215), 0.85, "mm", shadow=4)
    chrome(img, tg)

def sc_sj_rank(img, sc, t, D, tg, k):
    sj_stars(img, t); gr = 190; cx, cy = W / 2, 560
    items = sc["items"]; ats = sc["i_at"]; shown = [it[0] for it, a_ in zip(items, ats) if t > a_]
    sj_globe(img, cx, cy, gr, t, a=1.0)
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); sj_draw_cloud(lay, cx, cy, gr, t + 3, spin=0.05 * t, only=set(shown[-1:]) if shown else set(["none"]))
    img.alpha_composite(lay)
    text_a(img, (W / 2, 250), sc.get("kicker", ""), F("mono", 30), (190, 210, 235), 0.95, "mm", shadow=4)
    mx = max(v for _, _, v in items); y0 = 820
    for i, (cc, name, v) in enumerate(items):
        y = y0 + i * 140; at_ = ats[i]; col = SJ_COL[cc]
        rect_a(img, (80, y - 58, W - 80, y + 58), (8, 12, 22), 0.75, 16)
        if t <= at_:
            text_a(img, (120, y), "?", F("anton", 76), (120, 130, 150), 1.0, "lm")
            text_a(img, (190, y), "? ? ?", F("anton", 56), (90, 100, 120), 1.0, "lm"); continue
        b = ease(clamp((t - at_) / 0.6)); fl = R.flag(cc, 84); paste_a(img, fl, (110, y - fl.height / 2), b)
        text_a(img, (215, y - 22), name, F("anton", 46), WHITE, b, "lm")
        bw = (W - 520) * (v / mx) * b
        rect_a(img, (215, y + 14, 215 + max(bw, 6), y + 36), col, b, 8)
        text_a(img, (W - 110, y - 8), f"{int(v * b):,}", F("anton", 70), col, b, "rm", shadow=6)
        if cc == "IN" and t > at_ + 0.8:
            text_a(img, (215 + max(bw, 6) + 20, y + 25), sc.get("in_note", ""), F("mono", 26), col, clamp((t - at_ - 0.8) / 0.4), "lm")
    na = sc.get("note_at", 99)
    if t > na: text_a(img, (W / 2, y0 + len(items) * 140 - 30), sc.get("note", ""), fit_font("disp", 40, sc.get("note", ""), W - 160, "Bold"), (210, 215, 225), clamp((t - na) / 0.4), "mm")
    text_a(img, (W / 2, 1410), sc.get("src", ""), F("mono", 22), (170, 180, 200), 0.8, "mm")
    chrome(img, tg)

def _sj_sat(d, x, y, s=1.0, ang=0.0, a=1.0, col=(230, 235, 245)):
    ca, sa = math.cos(ang), math.sin(ang)
    def P(u, v): return (x + (u * ca - v * sa) * s, y + (u * sa + v * ca) * s)
    body = [P(-16, -12), P(16, -12), P(16, 12), P(-16, 12)]
    for sx in (-1, 1):
        pan = [P(sx * 22, -9), P(sx * 66, -9), P(sx * 66, 9), P(sx * 22, 9)]
        d.polygon(pan, fill=(60, 110, 210, int(255 * a)), outline=(170, 200, 255, int(255 * a)))
        d.line([P(sx * 16, 0), P(sx * 22, 0)], fill=col + (int(255 * a),), width=3)
    d.polygon(body, fill=(200, 170, 90, int(255 * a)), outline=col + (int(255 * a),))

def sc_sj_dodge(img, sc, t, D, tg, k):
    sj_stars(img, t)
    # big Earth limb at the bottom
    G = R.GLOBE; gr = 900; cx, cy = W / 2, 2150
    g = G.render(10.0, 78.0 + 2 * t, highlight=["IN"], hl_alpha=0.6, dim_others=0.0); s_ = gr / G.R
    gs = g.resize((int(g.width * s_), int(g.height * s_)), Image.BILINEAR); img.alpha_composite(gs, (int(cx - gs.width / 2), int(cy - gs.height / 2)))
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    l1, l2 = gr + 220, gr + 340
    for rr, a_ in ((l1, 90), (l2, 60)):
        for m in range(0, 70, 2):
            a0 = 236 + m * 1.0; d.arc([cx - rr, cy - rr, cx + rr, cy + rr], a0, a0 + 1.0, fill=(150, 190, 255, a_), width=3)
    ma = sc.get("move_at", 6.0); ex = max(0.0, D - 0.5)
    # satellite moves left->right along lane; lane changes at ma
    f = clamp(t / ex); ang = math.radians(252 + 36 * f)
    lane = l1 + (l2 - l1) * ease_io(clamp((t - ma) / 1.4))
    sx, sy = cx + lane * math.cos(ang), cy + lane * math.sin(ang)
    # debris on lane 1 coming the other way
    tx_ = ma + 0.9; tgt = 252 + 36 * clamp(tx_ / ex); dg = tgt + 12 * (tx_ - t)
    da = math.radians(dg) if 238 < dg < 300 else None
    if da is not None:
        dx_, dy_ = cx + l1 * math.cos(da), cy + l1 * math.sin(da)
        for q in range(14): d.ellipse([dx_ + q * 7 - 3, dy_ - q * 1.5 - 3, dx_ + q * 7 + 3, dy_ - q * 1.5 + 3], fill=(255, 120, 80, int(160 * (1 - q / 14))))
        glow_dot(lay, dx_, dy_, 7, (255, 110, 70))
        if t < ma + 0.3:
            text_a(lay, (dx_, dy_ - 46), sc.get("deb_lbl", "DEBRIS"), F("mono", 26), (255, 140, 100), 1.0, "mm")
    if ma - 0.2 < t < ma + 1.3:
        for q in range(6): d.ellipse([sx - 8 - q * 2, sy + 22 + q * 10, sx + 8 + q * 2, sy + 40 + q * 10], fill=(255, 170, 60, int(200 * (1 - q / 6))))
    _sj_sat(d, sx, sy, 1.2, ang + math.pi / 2)
    if t < ma + 0.3: text_a(lay, (sx, sy - 70), "ISRO SATELLITE", F("mono", 26), (190, 220, 255), 1.0, "mm")
    if t > ma + 1.4:
        b = clamp((t - ma - 1.4) / 0.4); text_a(lay, (sx, sy - 74), "SAFE ✓".replace(" ✓", ""), F("anton", 46), (130, 240, 150), b, "mm")
    img.alpha_composite(lay)
    # alert counter + manoeuvre tally on top
    g_ = ease(clamp((t - 0.3) / 2.6)); n = int(round(150000 * g_))
    text_a(img, (W / 2, 290), f"{n:,}+", F("anton", 150), WHITE, 1.0, "mm", shadow=14)
    text_a(img, (W / 2, 395), sc.get("alert_lbl", ""), fit_font("anton", 52, sc.get("alert_lbl", ""), W - 140), (255, 150, 110), 1.0, "mm", shadow=6)
    ta = sc.get("tally_at", 4.0)
    if t > ta:
        b = ease(clamp((t - ta) / 0.5)); m = int(round(18 * clamp((t - ta) / 1.6)))
        rect_a(img, (110, 470, W - 110, 640), (6, 10, 20), 0.7 * b, 18)
        text_a(img, (150, 515), f"ONLY {m}", F("anton", 62), (130, 240, 150), b, "lm")
        text_a(img, (150, 590), sc.get("tally_lbl", ""), fit_font("disp", 36, sc.get("tally_lbl", ""), W - 320, "Bold"), WHITE, b, "lm")
        dd = ImageDraw.Draw(img)
        for j in range(m): dd.rounded_rectangle([W - 140 - (17 - j) * 22 - 10, 500, W - 140 - (17 - j) * 22, 540], 3, fill=(130, 240, 150, int(255 * b)))
    la = sc.get("lane_at", 99)
    if t > la:
        b = ease(clamp((t - la) / 0.5))
        rect_a(img, (110, 1330, W - 110, 1420), (6, 10, 20), 0.65 * b, 16)
        text_a(img, (W / 2, 1375), sc.get("lane", ""), fit_font("anton", 54, sc.get("lane", ""), W - 280), T["accent"], b, "mm")
    text_a(img, (W / 2, 668), sc.get("src", ""), F("mono", 22), (210, 215, 225), 0.85, "mm", shadow=4)
    chrome(img, tg)

def sc_sj_scan(img, sc, t, D, tg, k):
    sj_stars(img, t)
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    sx, sy = W / 2 + 60 * math.sin(t * 0.4), 640
    sw = math.radians(90 + 32 * math.sin(t * 0.9)); spread = math.radians(17); L = 1000
    cone = [(sx, sy), (sx + L * math.cos(sw - spread), sy + L * math.sin(sw - spread)), (sx + L * math.cos(sw + spread), sy + L * math.sin(sw + spread))]
    d.polygon(cone, fill=(120, 235, 150, 38)); d.line([cone[0], cone[1]], fill=(120, 235, 150, 110), width=2); d.line([cone[0], cone[2]], fill=(120, 235, 150, 110), width=2)
    r = np.random.default_rng(5); pts = np.stack([r.uniform(80, W - 80, 70), r.uniform(760, 1560, 70), r.uniform(0, 6.28, 70), r.uniform(0.6, 1.6, 70)], 1)
    hits = 0
    for x0, y0, ph, sp in pts:
        x = (x0 + 26 * sp * t) % (W - 160) + 80; y = y0 + 10 * math.sin(t + ph)
        a_ = math.atan2(y - sy, x - sx); inside = abs((a_ - sw + math.pi) % (2 * math.pi) - math.pi) < spread
        r_ = 2.5 + 2.5 * sp; d.ellipse([x - r_, y - r_, x + r_, y + r_], fill=(220, 220, 230, 230))
        if inside and t > 0.6:
            hits += 1; d.rectangle([x - 18, y - 18, x + 18, y + 18], outline=(120, 235, 150, 255), width=3)
            if hits <= 3: d.text((x + 24, y - 12), "5 cm", font=F("mono", 24), fill=(120, 235, 150, 255))
    _sj_sat(d, sx, sy, 1.6, 0.0)
    img.alpha_composite(lay)
    title_block(img, t, sc.get("kicker", ""), sc.get("big", ""), sc.get("sub", ""), y=200, t0=0.1, big_size=110)
    ca = sc.get("c_at", [99, 99]); y = 1250
    for i, (big, lbl) in enumerate(sc.get("cards", [])):
        if t > ca[i]:
            b = ease(clamp((t - ca[i]) / 0.4)); yy = 1170 + i * 140
            rect_a(img, (90, yy - 62, W - 90, yy + 62), (6, 10, 20), 0.75 * b, 16); rect_a(img, (90, yy - 62, 97, yy + 62), (120, 235, 150), b)
            text_a(img, (130, yy), big, fit_font("anton", 66, big, 210), (120, 235, 150), b, "lm")
            text_a(img, (360, yy), lbl, fit_font("disp", 44, lbl, W - 480, "Bold"), WHITE, b, "lm")
    text_a(img, (W / 2, 1420), sc.get("src", ""), F("mono", 22), (190, 200, 215), 0.85, "mm")
    chrome(img, tg)

def sc_sj_startups(img, sc, t, D, tg, k):
    sj_stars(img, t)
    g = ease(clamp((t - sc.get("count_at", 0.8)) / 3.0)); n = 1 + int(round(439 * g))
    text_a(img, (W / 2, 250), sc.get("kicker", ""), F("mono", 30), (190, 210, 235), 0.95, "mm", shadow=4)
    yr = 2014 + int(round(12 * g))
    text_a(img, (W / 2, 440), str(n), F("anton", 240), (120, 235, 150), 1.0, "mm", shadow=16)
    text_a(img, (W / 2, 590), sc.get("lbl", ""), fit_font("anton", 60, sc.get("lbl", ""), W - 140), WHITE, 1.0, "mm", shadow=8)
    text_a(img, (W / 2, 670), str(yr), F("mono", 40), (190, 210, 235), 1.0, "mm")
    d = ImageDraw.Draw(img); cols = 26
    for j in range(n):
        x = 115 + (j % cols) * 34; y = 750 + (j // cols) * 34
        d.ellipse([x - 11, y - 11, x + 11, y + 11], fill=(120, 235, 150, 225) if j else (255, 205, 80, 255))
    ia = sc.get("inv_at", 99)
    if t > ia:
        b = ease(clamp((t - ia) / 0.5))
        rect_a(img, (90, 1415 - 70, W - 90, 1415 + 70), (6, 10, 20), 0.8 * b, 16)
        text_a(img, (W / 2, 1415), sc.get("inv", ""), fit_font("anton", 54, sc.get("inv", ""), W - 240), T["accent"], b, "mm")
    text_a(img, (W / 2, 310), sc.get("src", ""), F("mono", 22), (190, 200, 215), 0.85, "mm")
    chrome(img, tg)

def sc_sj_outro(img, sc, t, D, tg, k):
    sj_stars(img, t); gr = 230; cx, cy = W / 2, 760
    sj_globe(img, cx, cy, gr, t, hl=["IN"])
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); sj_draw_cloud(lay, cx, cy, gr, t + 3, spin=0.05 * t, dim=0.5, n=900); img.alpha_composite(lay)
    _outro(img, sc, t, D, tg, k)

R.SCENE_FN.update({"sj_hook": sc_sj_hook, "sj_rank": sc_sj_rank, "sj_dodge": sc_sj_dodge, "sj_scan": sc_sj_scan, "sj_startups": sc_sj_startups, "sj_outro": sc_sj_outro})


# ---------------------------------------------------------------- reel 038: AI race (neural-network look, cyan/violet)
_AI = {}
AI_C1, AI_C2, AI_OR = (80, 220, 255), (170, 110, 255), (255, 160, 60)
def ai_bg(img, t, dim=1.0):
    if "net" not in _AI:
        r = np.random.default_rng(3); n = 60
        P = np.stack([r.uniform(-60, W + 60, n), r.uniform(-60, H + 60, n), r.uniform(0, 6.28, n)], 1)
        E = [(i, j) for i in range(n) for j in range(i + 1, n) if (P[i, 0] - P[j, 0]) ** 2 + (P[i, 1] - P[j, 1]) ** 2 < 290 ** 2]
        base = Image.new("RGBA", (W, H), (5, 6, 18, 255)); d = ImageDraw.Draw(base)
        d.ellipse([-400, -200, 800, 900], fill=(30, 20, 80, 255)); d.ellipse([400, 1000, 1500, 2100], fill=(10, 50, 80, 255))
        _AI["net"] = (P, E, base.filter(ImageFilter.GaussianBlur(220)))
    P, E, base = _AI["net"]; img.alpha_composite(base)
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    Q = [(x + 14 * math.sin(t * 0.5 + ph), y + 14 * math.cos(t * 0.4 + ph)) for x, y, ph in P]
    for k, (i, j) in enumerate(E):
        d.line([Q[i], Q[j]], fill=AI_C1 + (int(45 * dim),), width=2)
        f = (t * 0.6 + k * 0.137) % 1.0
        if k % 3 == 0:
            x = Q[i][0] + (Q[j][0] - Q[i][0]) * f; y = Q[i][1] + (Q[j][1] - Q[i][1]) * f
            d.ellipse([x - 4, y - 4, x + 4, y + 4], fill=AI_C1 + (int(200 * dim),))
    for k, (x, y) in enumerate(Q):
        pu = 0.5 + 0.5 * math.sin(t * 2 + k); r_ = 5 + 3 * pu; c = AI_C2 if k % 2 else AI_C1
        d.ellipse([x - r_ * 2.2, y - r_ * 2.2, x + r_ * 2.2, y + r_ * 2.2], fill=c + (int(40 * dim),))
        d.ellipse([x - r_, y - r_, x + r_, y + r_], fill=c + (int(220 * dim),))
    img.alpha_composite(lay)
    sh = Image.new("RGBA", (W, H), (0, 0, 0, 90)); img.alpha_composite(sh)

def _ai_box(img, box, a, col=AI_C1, fill=(8, 10, 28)):
    rect_a(img, box, fill, 0.82 * a, 22); x0, y0, x1, y1 = box
    d = ImageDraw.Draw(img); d.rounded_rectangle(box, 22, outline=col + (int(200 * a),), width=3)

def sc_ai_hook(img, sc, t, D, tg, k):
    ai_bg(img, t)
    s_ = 1.0 + 0.03 * math.sin(t * 3)
    text_a(img, (W / 2, 520), sc.get("big", ""), F("anton", int(230 * s_)), WHITE, 1.0, "mm", shadow=18)
    text_a(img, (W / 2, 690), sc.get("sub", ""), F("anton", 70), AI_C1, 1.0, "mm", shadow=8)
    # question card always visible from frame 0, pulsing "?"
    _ai_box(img, (170, 840, W - 170, 1100), 1.0, AI_C2)
    q = sc.get("q", ""); text_a(img, (W / 2, 970), q, fit_font("anton", 150, q, W - 420), AI_OR, 0.75 + 0.25 * math.sin(t * 5), "mm", shadow=10)
    fl = R.flag("IN", 110); paste_a(img, fl, (W / 2 - fl.width / 2, 1160), 1.0)
    chrome(img, tg)

def sc_ai_rank(img, sc, t, D, tg, k):
    ai_bg(img, t, 0.7)
    text_a(img, (W / 2, 230), sc.get("kicker", ""), F("mono", 30), (200, 215, 240), 0.95, "mm", shadow=4)
    beh = sc.get("behind", []); ba = sc.get("b_at", [0.5 + 0.6 * i for i in range(len(beh))])
    # top-4 ladder
    top = sc.get("top", []); ta = sc.get("t_at", [99] * len(top)); ra = sc.get("reveal_at", 99)
    for i, (cc, name) in enumerate(top):
        y = 360 + i * 165; isin = cc == "IN"; shown = t > ta[i] and (not isin or t > ra)
        col = AI_OR if isin else AI_C1
        a = 1.0 if t > ta[i] else 0.35
        _ai_box(img, (90, y - 65, W - 90, y + 65), a, col if shown else (90, 100, 130))
        text_a(img, (150, y), f"#{i + 1}", F("anton", 84), col if shown else (120, 130, 160), a, "lm")
        if shown:
            b = ease(clamp((t - (ra if isin else ta[i])) / 0.5)); sz = int(96 * (1.3 - 0.3 * b)) if isin else 96
            fl = R.flag(cc, sz); paste_a(img, fl, (320, y - fl.height / 2), b)
            text_a(img, (470, y), name, F("anton", 76 if not isin else int(84 * (1.2 - 0.2 * b))), WHITE, b, "lm", shadow=6)
        else:
            text_a(img, (330, y), "?", F("anton", 90), (150, 160, 190), a, "lm")
    if t > ra:
        b = ease(clamp((t - ra) / 0.6)); d = ImageDraw.Draw(img); y = 360 + 3 * 165
        d.rounded_rectangle((84 - 8 * b, y - 71 - 8 * b, W - 84 + 8 * b, y + 71 + 8 * b), 26, outline=AI_OR + (int(255 * b),), width=6)
    # "behind India" row
    text_a(img, (W / 2, 1050), sc.get("behind_lbl", "BEHIND INDIA"), F("anton", 54), (200, 210, 230), 1.0 if t > ba[0] else 0.0, "mm")
    n = len(beh); gap = (W - 160) / n
    for i, cc in enumerate(beh):
        if t <= ba[i]: continue
        b = ease(clamp((t - ba[i]) / 0.4)); fl = R.flag(cc, 96); x = 80 + gap * (i + 0.5)
        paste_a(img, fl, (x - fl.width / 2, 1130 + 30 * (1 - b)), b)
        text_a(img, (x, 1130 + fl.height + 34), cc, F("mono", 28), (200, 210, 230), b, "mm")
    chrome(img, tg)

def _ai_person(d, x, y, s, col, a=1.0):
    c = col + (int(255 * a),)
    d.ellipse([x - 20 * s, y - 70 * s, x + 20 * s, y - 30 * s], fill=c)
    d.rounded_rectangle([x - 34 * s, y - 24 * s, x + 34 * s, y + 50 * s], int(22 * s), fill=c)

def sc_ai_users(img, sc, t, D, tg, k):
    ai_bg(img, t, 0.6)
    text_a(img, (W / 2, 230), sc.get("kicker", ""), F("mono", 30), (200, 215, 240), 0.95, "mm", shadow=4)
    d = ImageDraw.Draw(img); ua = sc.get("u_at", 0.5)
    for i in range(5):
        a_ = ease(clamp((t - ua - i * 0.15) / 0.3)); isin = i == 2
        hi = isin and t > ua + 1.0
        col = AI_OR if hi else (150, 170, 210); s = 1.6 if hi else 1.3
        _ai_person(d, 150 + i * 195, 560, s, col, a_)
    if t > ua + 1.0:
        b = ease(clamp((t - ua - 1.0) / 0.4)); fl = R.flag("IN", 70); paste_a(img, fl, (540 - fl.width / 2, 680), b)
    text_a(img, (W / 2, 860), sc.get("big", ""), F("anton", 180), AI_OR, 1.0 if t > ua + 1.0 else 0.0, "mm", shadow=14)
    text_a(img, (W / 2, 980), sc.get("lbl", ""), fit_font("anton", 50, sc.get("lbl", ""), W - 140), WHITE, 1.0 if t > ua + 1.0 else 0.0, "mm", shadow=6)
    ca = sc.get("c_at", 99)
    if t > ca:
        b = ease(clamp((t - ca) / 0.45)); big, lbl = sc["card"]
        _ai_box(img, (110, 1110, W - 110, 1300), b, AI_C1)
        text_a(img, (170, 1205), big, F("anton", 120), AI_C1, b, "lm", shadow=8)
        text_a(img, (380, 1205), lbl, fit_font("anton", 46, lbl, W - 540), WHITE, b, "lm")
    chrome(img, tg)

def sc_ai_money(img, sc, t, D, tg, k):
    ai_bg(img, t, 0.45)
    text_a(img, (W / 2, 230), sc.get("kicker", ""), F("mono", 28), (200, 215, 240), 0.95, "mm", shadow=4)
    d = ImageDraw.Draw(img); ga = sc.get("g_at", 0.6); ha = sc.get("h_at", 99)
    for j in range(100):
        a_ = clamp((t - ga - j * 0.012) / 0.2); x = 150 + (j % 10) * 87; y = 330 + (j // 10) * 70
        isin = j == 99; on = isin and t > ha
        col = AI_OR if on else (70, 90, 130)
        r_ = 27 if not on else 27 + 6 * math.sin(t * 6) ** 2
        d.ellipse([x - r_, y - r_, x + r_, y + r_], fill=col + (int(255 * a_),))
        d.text((x, y), "$", font=F("anton", 34), fill=(255, 255, 255, int(255 * a_ * (1 if on else 0.35))), anchor="mm")
    if t > ha:
        b = ease(clamp((t - ha) / 0.5))
        text_a(img, (W / 2, 1110), sc.get("big", ""), F("anton", int(200 * (1.2 - 0.2 * b))), AI_OR, b, "mm", shadow=14)
        text_a(img, (W / 2, 1240), sc.get("lbl", ""), fit_font("anton", 46, sc.get("lbl", ""), W - 140), WHITE, b, "mm", shadow=6)
    na = sc.get("note_at", 99)
    if t > na:
        b = ease(clamp((t - na) / 0.45)); _ai_box(img, (110, 1320, W - 110, 1420), b, AI_OR)
        text_a(img, (W / 2, 1370), sc.get("note", ""), fit_font("anton", 44, sc.get("note", ""), W - 280), WHITE, b, "mm")
    chrome(img, tg)

def sc_ai_outro(img, sc, t, D, tg, k):
    ai_bg(img, t, 0.6); gr = 230; cx, cy = W / 2, 760
    sj_globe(img, cx, cy, gr, t, hl=["IN"])
    _outro(img, sc, t, D, tg, k)

R.SCENE_FN.update({"ai_hook": sc_ai_hook, "ai_rank": sc_ai_rank, "ai_users": sc_ai_users, "ai_money": sc_ai_money, "ai_outro": sc_ai_outro})


# ---------------------------------------------------------------- reel 039: India-Pakistan missile pre-notification & airspace rules (map scenes)
_MN = {}
MN_KX, MN_KY = 111.32 * math.cos(math.radians(26)), 110.57
def _mn_geo():
    if "geo" not in _MN:
        import json as _j
        from shapely.geometry import shape, box as sbox
        from shapely.affinity import scale as sscale
        g = _j.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "assets", "countries.geojson")))
        polys = {}
        for f in g["features"]:
            a3 = f["properties"]["ADM0_A3"]
            try:
                sh = shape(f["geometry"])
            except Exception:
                continue
            if sh.intersects(sbox(55, 0, 105, 45)): polys[a3] = sh
        IN, PK = polys["IND"], polys["PAK"]
        border = IN.boundary.intersection(PK.buffer(0.06)).intersection(sbox(60, 20, 80, 32.6))
        km = lambda gg: sscale(gg, MN_KX, MN_KY, origin=(0, 0))
        INk, PKk, Bk = km(IN), km(PK), km(border)
        bands = {}
        for d in (10, 40, 75):
            bands[("IN", d)] = INk.intersection(Bk.buffer(d)); bands[("PK", d)] = PKk.intersection(Bk.buffer(d))
        _MN["geo"] = (polys, border, bands)
    return _MN["geo"]

def mn_view(clon, clat, span):
    k = W / span
    def P(lon, lat): return (W / 2 + (lon - clon) * k * math.cos(math.radians(26)) / math.cos(math.radians(26)) , H / 2 - (lat - clat) * k)
    return P, k

def _mn_draw_geom(d, geom, P, fill=None, outline=None, width=2, km=False):
    gs = getattr(geom, "geoms", [geom])
    for g in gs:
        if g.is_empty: continue
        if g.geom_type == "Polygon":
            rings = [g.exterior] + list(g.interiors)
            for ri, r in enumerate(rings):
                pts = [P(x / MN_KX, y / MN_KY) if km else P(x, y) for x, y in r.coords]
                if len(pts) > 2:
                    if ri == 0: d.polygon(pts, fill=fill, outline=outline)
                    else: d.polygon(pts, fill=(0, 0, 0, 0) if fill else None)
                    if outline and width > 1: d.line(pts + [pts[0]], fill=outline, width=width)
        elif g.geom_type in ("LineString", "LinearRing"):
            pts = [P(x / MN_KX, y / MN_KY) if km else P(x, y) for x, y in g.coords]
            if len(pts) > 1: d.line(pts, fill=outline, width=width)
        elif hasattr(g, "geoms"): _mn_draw_geom(d, g, P, fill, outline, width, km)

def mn_map(img, view, cache_key, dim=0.0):
    key = ("map", cache_key)
    if key not in _MN:
        polys, border, bands = _mn_geo(); P, k = view
        lay = Image.new("RGBA", (W, H), (7, 11, 14, 255)); d = ImageDraw.Draw(lay)
        for i in range(0, W, 60): d.line([(i, 0), (i, H)], fill=(20, 32, 36, 255), width=1)
        for j in range(0, H, 60): d.line([(0, j), (W, j)], fill=(20, 32, 36, 255), width=1)
        for a3, g in polys.items():
            if a3 in ("IND", "PAK"): continue
            _mn_draw_geom(d, g, P, fill=(22, 30, 34, 255), outline=(45, 60, 66, 255), width=2)
        _mn_draw_geom(d, polys["PAK"], P, fill=(44, 40, 38, 255), outline=(120, 110, 100, 255), width=3)
        _mn_draw_geom(d, polys["IND"], P, fill=(18, 62, 60, 255), outline=(110, 210, 150, 255), width=4)
        _MN[key] = lay
    img.alpha_composite(_MN[key])
    if dim: img.alpha_composite(Image.new("RGBA", (W, H), (0, 0, 0, int(255 * dim))))

def _mn_label(img, xy, txt, col, a=1.0, size=34, anc="mm"):
    text_a(img, xy, txt, F("anton", size), col, a, anc, shadow=6)

def _mn_cards(img, t, cards, ats, y0=1060, step=150):
    for i, (big, lbl, tone) in enumerate(cards):
        if t <= ats[i]: continue
        b = ease(clamp((t - ats[i]) / 0.4)); y = y0 + i * step; col = T.get(tone, T["accent"]) if isinstance(T, dict) else T["accent"]
        rect_a(img, (90, y - 62, W - 90, y + 62), (8, 12, 14), 0.86 * b, 18); rect_a(img, (90, y - 62, 98, y + 62), col, b)
        text_a(img, (130, y), big, fit_font("anton", 66, big, 380), col, b, "lm", shadow=4)
        text_a(img, (540, y), lbl, fit_font("anton", 40, lbl, W - 650), WHITE, b, "lm")

def sc_mn_hook(img, sc, t, D, tg, k):
    V = mn_view(78.5, 24.5, 34.0); P, kk = V; mn_map(img, V, "wide")
    d = ImageDraw.Draw(img)
    _mn_label(img, P(79.0, 22.5), "INDIA", (130, 230, 170), 0.9, 54); _mn_label(img, P(69.0, 29.2), "PAKISTAN", (200, 190, 175), 0.9, 44)
    # missile from Odisha coast arcing into the Bay of Bengal
    L0 = P(87.07, 20.76); L1 = P(91.5, 15.0); f = clamp((t - 0.2) / 2.6)
    pts = [(L0[0] + (L1[0] - L0[0]) * u, L0[1] + (L1[1] - L0[1]) * u - 260 * math.sin(math.pi * u)) for u in [j / 40 * f for j in range(41)]]
    if len(pts) > 1: d.line(pts, fill=(255, 190, 80, 255), width=6)
    if 0 < f < 1: glow_dot(img, pts[-1][0], pts[-1][1], 12, (255, 220, 120))
    # notice "envelope" flies Delhi -> Islamabad, repeating
    A_ = P(77.2, 28.6); B_ = P(73.05, 33.7); u = (t * 0.45) % 1.0
    ex, ey = A_[0] + (B_[0] - A_[0]) * ease_io(u), A_[1] + (B_[1] - A_[1]) * ease_io(u) - 60 * math.sin(math.pi * u)
    d.line([A_, B_], fill=(240, 170, 50, 120), width=3)
    rect_a(img, (ex - 34, ey - 22, ex + 34, ey + 22), (250, 240, 220), 1.0, 4)
    d.line([(ex - 34, ey - 22), (ex, ey + 4), (ex + 34, ey - 22)], fill=(150, 60, 50, 255), width=3)
    glow_dot(img, A_[0], A_[1], 8, (130, 230, 170)); glow_dot(img, B_[0], B_[1], 8, (232, 64, 70))
    _mn_label(img, (A_[0] + 70, A_[1] + 10), "NEW DELHI", (200, 230, 210), 0.9, 30); _mn_label(img, (B_[0] + 40, B_[1] - 30), "ISLAMABAD", (230, 200, 190), 0.9, 30)
    rect_a(img, (60, 230, W - 60, 560), (5, 8, 10), 0.72, 24)
    text_a(img, (W / 2, 320), sc.get("top", ""), fit_font("anton", 74, sc.get("top", ""), W - 180), WHITE, 1.0, "mm", shadow=8)
    q = sc.get("q", ""); s_ = 1.0 + 0.04 * math.sin(t * 4)
    text_a(img, (W / 2, 460), q, fit_font("anton", int(110 * s_), q, W - 160), T["accent"], 1.0, "mm", shadow=10)
    chrome(img, tg)

def sc_mn_rules(img, sc, t, D, tg, k):
    V = mn_view(78.5, 24.5, 34.0); mn_map(img, V, "wide", dim=0.45)
    text_a(img, (W / 2, 250), sc.get("kicker", ""), fit_font("mono", 32, sc.get("kicker", ""), W - 120), (230, 220, 200), 1.0, "mm", shadow=6)
    # document card
    b = ease(clamp(t / 0.5)); rect_a(img, (250, 330, W - 250, 860), (240, 236, 226), 0.96 * b, 10)
    d = ImageDraw.Draw(img)
    text_a(img, (W / 2, 400), "AGREEMENT", F("anton", 50), (40, 40, 40), b, "mm"); text_a(img, (W / 2, 455), "PRE-NOTIFICATION OF FLIGHT", F("anton", 32), (60, 60, 60), b, "mm")
    text_a(img, (W / 2, 495), "TESTING OF BALLISTIC MISSILES", F("anton", 32), (60, 60, 60), b, "mm")
    for j in range(6): rect_a(img, (300, 560 + j * 40, W - 300 - (j % 3) * 60, 572 + j * 40), (150, 150, 150), 0.8 * b, 3)
    if t > 1.2:
        sb = ease(clamp((t - 1.2) / 0.3)); st = Image.new("RGBA", (360, 110), (0, 0, 0, 0)); sd = ImageDraw.Draw(st)
        sd.rounded_rectangle([4, 4, 356, 106], 12, outline=(200, 40, 40, 255), width=7); sd.text((180, 56), "CONFIDENTIAL", font=F("anton", 52), fill=(200, 40, 40, 255), anchor="mm")
        st = st.rotate(-12, expand=True, resample=Image.BICUBIC); paste_a(img, st, (W / 2 - st.width / 2, 700 - st.height / 2), sb)
    _mn_cards(img, t, sc.get("cards", []), sc.get("c_at", [99] * 3), y0=1000, step=145)
    text_a(img, (W / 2, 1460), sc.get("src", ""), F("mono", 22), (200, 200, 200), 0.85, "mm")
    chrome(img, tg)

def sc_mn_zones(img, sc, t, D, tg, k):
    zf = ease_io(clamp(t / 1.6)); span = 34.0 + (13.0 - 34.0) * zf; clon = 78.5 + (72.2 - 78.5) * zf; clat = 24.5 + (27.6 - 24.5) * zf
    V = mn_view(clon, clat, span); P, kk = V
    key = "zones" if zf >= 1 else None
    if key: mn_map(img, V, key)
    else:
        _MN.pop(("map", "tmp"), None); mn_map(img, V, "tmp")
    polys, border, bands = _mn_geo()
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    a75 = clamp((t - sc.get("z75_at", 99)) / 0.6); a40 = clamp((t - sc.get("z40_at", 99)) / 0.6)
    if a75: _mn_draw_geom(d, bands[("IN", 75)], P, fill=(240, 170, 50, int(110 * a75)), km=True); _mn_draw_geom(d, bands[("PK", 75)], P, fill=(240, 170, 50, int(55 * a75)), km=True)
    if a40: _mn_draw_geom(d, bands[("IN", 40)], P, fill=(232, 64, 70, int(170 * a40)), km=True); _mn_draw_geom(d, bands[("PK", 40)], P, fill=(232, 64, 70, int(85 * a40)), km=True)
    _mn_draw_geom(d, border, P, outline=(255, 255, 255, 255), width=4)
    img.alpha_composite(lay)
    text_a(img, (W / 2, 250), sc.get("kicker", ""), fit_font("mono", 32, sc.get("kicker", ""), W - 120), (230, 220, 200), 1.0, "mm", shadow=6)
    if zf > 0.9:
        _mn_label(img, P(76.2, 26.0), "INDIA", (130, 230, 170), 1.0, 60); _mn_label(img, P(68.6, 28.6), "PAKISTAN", (210, 200, 185), 1.0, 46)
        _mn_label(img, P(71.6, 30.9), "INTERNATIONAL BORDER", WHITE, 0.9, 30)
    yb = 1170
    if a40:
        rect_a(img, (80, yb - 60, W - 80, yb + 60), (8, 12, 14), 0.85 * a40, 16); rect_a(img, (110, yb - 25, 160, yb + 25), (232, 64, 70), a40, 6)
        text_a(img, (190, yb), "40 KM · NO LAUNCH SITE", F("anton", 52), WHITE, a40, "lm")
    if a75:
        y2 = yb + 135; rect_a(img, (80, y2 - 60, W - 80, y2 + 60), (8, 12, 14), 0.85 * a75, 16); rect_a(img, (110, y2 - 25, 160, y2 + 25), (240, 170, 50), a75, 6)
        text_a(img, (190, y2), "75 KM · NO IMPACT AREA", F("anton", 52), WHITE, a75, "lm")
    text_a(img, (W / 2, 1610), sc.get("src", ""), F("mono", 22), (200, 200, 200), 0.85, "mm")
    chrome(img, tg)

def _mn_jet(d, x, y, ang, s=1.0, col=(235, 240, 245)):
    ca, sa = math.cos(ang), math.sin(ang)
    def Q(u, v): return (x + (u * ca - v * sa) * s, y + (u * sa + v * ca) * s)
    shape_ = [(34, 0), (6, -6), (-4, -30), (-12, -30), (-8, -6), (-24, -4), (-30, -14), (-34, -14), (-30, 0), (-34, 14), (-30, 14), (-24, 4), (-8, 6), (-12, 30), (-4, 30), (6, 6)]
    d.polygon([Q(u, v) for u, v in shape_], fill=col + (255,))

def sc_mn_air(img, sc, t, D, tg, k):
    V = mn_view(72.2, 27.6, 13.0); P, kk = V; mn_map(img, V, "zones")
    polys, border, bands = _mn_geo()
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    a10 = clamp((t - sc.get("z10_at", 99)) / 0.6)
    if a10:
        _mn_draw_geom(d, bands[("IN", 10)], P, fill=(80, 180, 255, int(170 * a10)), km=True); _mn_draw_geom(d, bands[("PK", 10)], P, fill=(80, 180, 255, int(120 * a10)), km=True)
    _mn_draw_geom(d, border, P, outline=(255, 255, 255, 255), width=4)
    # jets approach the line and turn back (loop)
    for j, (lon, lat, dirn) in enumerate([(75.6, 27.2, -1), (68.8, 26.4, 1)]):
        u = ((t + j * 1.7) % 3.4) / 3.4
        bx, by = P(lon, lat); tx = bx + dirn * 330
        if u < 0.55: x = bx + (tx - bx) * (u / 0.55); y = by; ang = math.pi if dirn < 0 else 0
        else:
            v = (u - 0.55) / 0.45; ang0 = math.pi if dirn < 0 else 0
            x = tx - dirn * 80 * math.sin(v * math.pi); y = by - 80 * (1 - math.cos(v * math.pi)); ang = ang0 + dirn * (-v * math.pi)
        _mn_jet(d, x, y, ang, 1.3, (230, 240, 250) if dirn < 0 else (215, 205, 190))
    img.alpha_composite(lay)
    text_a(img, (W / 2, 250), sc.get("kicker", ""), fit_font("mono", 32, sc.get("kicker", ""), W - 120), (230, 220, 200), 1.0, "mm", shadow=6)
    for nm, lon, lat in (("AMRITSAR", 74.87, 31.63), ("SURATGARH", 73.9, 29.32)):
        x, y = P(lon, lat); glow_dot(img, x, y, 7, (240, 170, 50)); _mn_label(img, (x + 18, y - 26), nm + " · 5 KM", (240, 200, 120), 0.95, 26, "lm")
    if a10:
        yb = 1180; rect_a(img, (80, yb - 62, W - 80, yb + 62), (8, 12, 14), 0.85 * a10, 16); rect_a(img, (110, yb - 25, 160, yb + 25), (80, 180, 255), a10, 6)
        text_a(img, (190, yb), "10 KM · NO COMBAT JETS", F("anton", 54), WHITE, a10, "lm")
        text_a(img, (W / 2, yb + 100), "5 KM near Jammu, Pathankot, Amritsar, Suratgarh", fit_font("disp", 34, "5 KM near Jammu, Pathankot, Amritsar, Suratgarh", W - 160, "Bold"), (220, 220, 220), a10, "mm")
    text_a(img, (W / 2, 1610), sc.get("src", ""), F("mono", 22), (200, 200, 200), 0.85, "mm")
    chrome(img, tg)

def sc_mn_twist(img, sc, t, D, tg, k):
    V = mn_view(78.5, 24.5, 34.0); mn_map(img, V, "wide", dim=0.55)
    text_a(img, (W / 2, 260), sc.get("kicker", ""), F("anton", 84), T["accent"], 1.0, "mm", shadow=10)
    qa = sc.get("q_at", 1.0)
    if t > qa:
        b = ease(clamp((t - qa) / 0.5))
        rect_a(img, (80, 420, W - 80, 760), (240, 236, 226), 0.96 * b, 14)
        text_a(img, (W / 2, 560), sc.get("quote", ""), fit_font("disp", 64, sc.get("quote", ""), W - 240, "Bold"), (25, 25, 25), b, "mm")
        text_a(img, (W / 2, 690), sc.get("who", ""), F("mono", 28), (90, 90, 90), b, "mm")
    ca = sc.get("claim_at", 99)
    if t > ca:
        b = ease(clamp((t - ca) / 0.5)); rect_a(img, (80, 850, W - 80, 1010), (8, 12, 14), 0.88 * b, 16); rect_a(img, (80, 850, 88, 1010), (232, 64, 70), b)
        cl = sc.get("claim", ""); words = cl.split(); half = len(words) // 2
        text_a(img, (W / 2, 900), " ".join(words[:half]), fit_font("anton", 40, " ".join(words[:half]), W - 220), WHITE, b, "mm")
        text_a(img, (W / 2, 960), " ".join(words[half:]), fit_font("anton", 40, " ".join(words[half:]), W - 220), WHITE, b, "mm")
    chrome(img, tg)

def sc_mn_outro(img, sc, t, D, tg, k):
    V = mn_view(78.5, 24.5, 34.0); mn_map(img, V, "wide", dim=0.35)
    _outro(img, sc, t, D, tg, k)

R.SCENE_FN.update({"mn_hook": sc_mn_hook, "mn_rules": sc_mn_rules, "mn_zones": sc_mn_zones, "mn_air": sc_mn_air, "mn_twist": sc_mn_twist, "mn_outro": sc_mn_outro})

# ---------------------------------------------------------------- reel 041b: India-China, first shots in 45 years (7 Sep 2020)
def _lf_flash(img, t, at, dur=0.35):
    if at is None or not (at <= t < at + dur): return
    f = 1 - (t - at) / dur
    img.alpha_composite(Image.new("RGBA", (W, H), (255, 236, 200, int(200 * f ** 2))))

def _lf_crack(img, cx, cy, a, seed=7):
    if a <= 0: return
    rng = np.random.default_rng(seed); d = ImageDraw.Draw(img)
    for j in range(9):
        ang = j * 2 * math.pi / 9 + rng.uniform(-0.25, 0.25); x, y = cx, cy; L = 0
        pts = [(x, y)]
        while L < 300 * a:
            st = rng.uniform(30, 70); ang += rng.uniform(-0.35, 0.35)
            x += math.cos(ang) * st; y += math.sin(ang) * st; L += st; pts.append((x, y))
        d.line(pts, fill=(255, 255, 255, int(150 * a)), width=3)

def sc_lf_hook(img, sc, t, D, tg, k):
    cine_bg(img, sc, t, D, k, dark=0.55); A = T["accent"]; R_ = T["alert"]
    ca = sc.get("crack_at", 4.0); qa = sc.get("q_at", 7.0)
    shake = (8 * math.sin(t * 90) * max(0, 1 - (t - ca) / 0.5)) if ca <= t < ca + 0.5 else 0
    text_a(img, (W / 2 + shake, 330), sc.get("top", "45 YEARS"), F("anton", 210), A, 1.0, "mm", shadow=16)
    text_a(img, (W / 2, 490), sc.get("top2", ""), fit_font("anton", 70, sc.get("top2", ""), W - 120), WHITE, 1.0, "mm", shadow=10)
    # year counter 1975 -> 2020 (never starts at 0)
    g = ease_io(clamp(t / max(ca - 0.4, 0.5))); yr = int(round(1975 + 45 * g))
    rect_a(img, (150, 610, W - 150, 900), (6, 8, 12), 0.62, 22)
    text_a(img, (W / 2, 720), str(yr), F("anton", 190), WHITE if t < ca else R_, 1.0, "mm", shadow=12)
    lbl = sc.get("silent", "SHOTS REPORTED: 0") if t < ca else sc.get("loud", "SHOTS FIRED")
    text_a(img, (W / 2, 850), lbl, F("mono", 36), (200, 200, 195) if t < ca else R_, 1.0, "mm")
    # silence bar
    rect_a(img, (150, 930, W - 150, 946), (255, 255, 255), 0.18, 8)
    rect_a(img, (150, 930, 150 + (W - 300) * g, 946), A if t < ca else R_, 0.95, 8)
    if t >= ca:
        b = ease(clamp((t - ca) / 0.3))
        _lf_crack(img, W / 2, 1110, b)
        text_a(img, (W / 2 + shake, 1110), sc.get("date", "7 SEP 2020"), F("anton", int(150 * (1.3 - 0.3 * b))), R_, b, "mm", shadow=14)
    if t >= qa:
        c = ease(clamp((t - qa) / 0.4)); s_ = 1.0 + 0.035 * math.sin(t * 5)
        rect_a(img, (170, 1250, W - 170, 1390), (40, 8, 6), 0.85 * c, 22, R_, 4)
        text_a(img, (W / 2, 1320), sc.get("q", "WHO FIRED?"), F("anton", int(92 * s_)), WHITE, c, "mm")
    _lf_flash(img, t, ca)
    credit(img, sc.get("bg"), 1.0); chrome(img, tg)

def sc_lf_map(img, sc, t, D, tg, k):
    V = mn_view(sc.get("clon", 83.0), sc.get("clat", 25.5), sc.get("span", 33.0)); P, kk = V
    mn_map(img, V, "lf_india")
    d = ImageDraw.Draw(img); A = T["accent"]; R_ = T["alert"]
    _mn_label(img, P(78.5, 24.0), "INDIA", (130, 230, 170), 0.85, 64)
    rect_a(img, (60, 210, W - 60, 420), (5, 8, 10), 0.78, 22)
    text_a(img, (W / 2, 262), typed(sc.get("kicker", ""), prog(t, 0.1, 0.7)), fit_font("mono", 30, sc.get("kicker", ""), W - 160), A, 0.95, "mm")
    ra = sc.get("rule_at", 1.0); b = ease(clamp((t - ra) / 0.5))
    text_a(img, (W / 2, 350), sc.get("rule", ""), fit_font("anton", 70, sc.get("rule", ""), W - 160), WHITE, b, "mm", shadow=6)
    pts = sc.get("points", [])
    ats = sc.get("p_at", [3.0, 6.0])
    for i, (lon, lat, big, lbl, side) in enumerate(pts):
        if t < ats[i]: continue
        c = ease(clamp((t - ats[i]) / 0.5)); x, y = P(lon, lat); col = R_ if i == 0 else A
        rr = 10 + 26 * (1 - c) + 6 * math.sin(t * 6) ** 2
        d.ellipse([x - rr * 2, y - rr * 2, x + rr * 2, y + rr * 2], outline=col + (int(200 * c),), width=4)
        glow_dot(img, x, y, 11, col, c)
        dx = 40 if side > 0 else -40; anc = "lm" if side > 0 else "rm"
        text_a(img, (x + dx, y - 34), big, F("anton", 62), col, c, anc, shadow=8)
        text_a(img, (x + dx, y + 26), lbl, F("anton", 34), WHITE, c, anc, shadow=6)
    if len(pts) > 1 and t > ats[1]:
        c = clamp((t - ats[1]) / 1.0); x0, y0 = P(pts[0][0], pts[0][1]); x1, y1 = P(pts[1][0], pts[1][1])
        mx, my = (x0 + x1) / 2, min(y0, y1) - 220
        arc = [((1 - f) ** 2 * x0 + 2 * (1 - f) * f * mx + f * f * x1, (1 - f) ** 2 * y0 + 2 * (1 - f) * f * my + f * f * y1) for f in np.linspace(0, ease(c), 50)]
        for j in range(0, len(arc) - 1, 2): d.line([arc[j], arc[j + 1]], fill=(255, 255, 255, 220), width=4)
        if c >= 1:
            text_a(img, (mx, my + 60), sc.get("gap", "45 YEARS"), F("anton", 70), WHITE, ease(clamp((t - ats[1] - 1.0) / 0.4)), "mm", shadow=10)
    cards = sc.get("cards", [])
    if cards: _mn_cards(img, t, cards, sc.get("c_at", [99] * len(cards)), y0=sc.get("cards_y", 1120), step=150)
    text_a(img, (W / 2, 1420), "Map: India's official boundary (Survey of India view)", F("mono", 20), (170, 180, 175), 0.8, "mm")
    chrome(img, tg)

def sc_lf_versus(img, sc, t, D, tg, k):
    cine_bg(img, sc, t, D, k, dark=0.66); A = T["accent"]; R_ = T["alert"]
    text_a(img, (W / 2, 260), typed(sc.get("kicker", ""), prog(t, 0.1, 0.8)), fit_font("mono", 30, sc.get("kicker", ""), W - 120), A, 0.95, "mm", shadow=4)
    ats = sc.get("s_at", [1.0, 6.0])
    for i, (cc, who, claim, col) in enumerate(sc.get("sides", [])):
        if t < ats[i]: continue
        b = ease(clamp((t - ats[i]) / 0.5)); y0 = 360 + i * 470; dx = (-1 if i == 0 else 1) * 140 * (1 - b)
        cl = (255, 160, 60) if col == "saffron" else R_
        rect_a(img, (80 + dx, y0, W - 80 + dx, y0 + 380), (6, 8, 12), 0.74 * b, 22)
        rect_a(img, (80 + dx, y0, W - 80 + dx, y0 + 10), cl, b, 6)
        fl = R.flag(cc, 70); paste_a(img, fl, (120 + dx, y0 + 50), b)
        text_a(img, (240 + dx, y0 + 85), who, fit_font("mono", 30, who, W - 360), cl, b, "lm")
        text_a(img, (120 + dx, y0 + 170), "CLAIM:", F("mono", 26), (200, 200, 195), b, "lm")
        lines = claim.split("|")
        for j, ln in enumerate(lines):
            text_a(img, (120 + dx, y0 + 235 + j * 72), ln, fit_font("anton", 62, ln, W - 260), WHITE, b, "lm", shadow=4)
    if len(sc.get("sides", [])) > 1 and t > ats[1]:
        c = ease(clamp((t - ats[1] - 0.3) / 0.4))
        glow_dot(img, W / 2, 790, 30, R_, c); text_a(img, (W / 2, 790), "VS", F("anton", 60), WHITE, c, "mm", shadow=6)
    na = sc.get("note_at")
    if na is not None and t > na:
        c = ease(clamp((t - na) / 0.4))
        text_a(img, (W / 2, 1300), sc.get("note", ""), fit_font("disp", 44, sc.get("note", ""), W - 140, "Bold"), GOOD, c, "mm", shadow=8)
    credit(img, sc.get("bg"), 1.0); chrome(img, tg)

def _lf_bullet(sz, col, a):
    im = Image.new("RGBA", (sz, sz * 2), (0, 0, 0, 0)); d = ImageDraw.Draw(im); w = sz * 0.5; x0 = (sz - w) / 2
    d.rectangle([x0, sz * 0.75, x0 + w, sz * 1.9], fill=(200, 150, 60, int(255 * a)))
    d.pieslice([x0, sz * 0.15, x0 + w, sz * 1.35], 180, 360, fill=col + (int(255 * a),))
    d.rectangle([x0, sz * 0.74, x0 + w, sz * 0.9], fill=col + (int(255 * a),))
    return im

def sc_lf_rounds(img, sc, t, D, tg, k):
    cine_bg(img, sc, t, D, k, dark=0.7); A = T["accent"]; R_ = T["alert"]
    text_a(img, (W / 2, 260), typed(sc.get("kicker", ""), prog(t, 0.1, 0.8)), fit_font("mono", 30, sc.get("kicker", ""), W - 120), A, 0.95, "mm", shadow=4)
    fa = sc.get("fill_at", 1.5); fd = sc.get("fill_dur", 3.5)
    n = int(200 * ease(clamp((t - fa) / fd)))
    cols, sz = 20, 34; x0 = (W - cols * 44) / 2 + 5; y0 = 340
    for j in range(200):
        x = x0 + (j % cols) * 44; y = y0 + (j // cols) * 56
        if j < n:
            col = (240, 200, 90) if j < 100 else (255, 140, 60)
            a = 1.0 if j < 100 else 0.55 + 0.45 * abs(math.sin(t * 3 + j))
        else: col, a = (90, 90, 90), 0.25
        img.alpha_composite(_lf_bullet(sz, col, a), (int(x), int(y)))
    if t > fa:
        b = ease(clamp((t - fa) / 0.5))
        rect_a(img, (150, 940, W - 150, 1130), (6, 8, 12), 0.8 * b, 22)
        text_a(img, (W / 2, 1010), sc.get("big", "100–200"), F("anton", 120), WHITE, b, "mm", shadow=10)
        text_a(img, (W / 2, 1092), sc.get("lbl", "ROUNDS"), fit_font("anton", 44, sc.get("lbl", ""), W - 360), A, b, "mm")
    sa = sc.get("stamp_at", 6.0)
    if t > sa:
        c = ease(clamp((t - sa) / 0.3)); st = Image.new("RGBA", (760, 170), (0, 0, 0, 0)); sd = ImageDraw.Draw(st)
        sd.rounded_rectangle([5, 5, 755, 165], 16, outline=R_ + (255,), width=8, fill=(30, 6, 6, 200))
        sd.text((380, 60), sc.get("stamp", "REPORTED"), font=F("anton", 64), fill=R_ + (255,), anchor="mm")
        sd.text((380, 125), sc.get("stamp2", "NOT OFFICIALLY CONFIRMED"), font=F("anton", 40), fill=(255, 255, 255, 255), anchor="mm")
        st = st.rotate(-8, expand=True, resample=Image.BICUBIC); s_ = 1.25 - 0.25 * c
        st = st.resize((int(st.width * s_), int(st.height * s_)), Image.LANCZOS)
        paste_a(img, st, (W / 2 - st.width / 2, 1250 - st.height / 2), c)
    text_a(img, (W / 2, 1425), sc.get("src", ""), F("mono", 22), (200, 200, 200), 0.85, "mm")
    credit(img, sc.get("bg"), 1.0); chrome(img, tg)

def sc_lf_timeline(img, sc, t, D, tg, k):
    cine_bg(img, sc, t, D, k, dark=0.68); A = T["accent"]; R_ = T["alert"]
    text_a(img, (W / 2, 260), typed(sc.get("kicker", ""), prog(t, 0.1, 0.8)), fit_font("mono", 30, sc.get("kicker", ""), W - 120), A, 0.95, "mm", shadow=4)
    ev = sc.get("events", []); ats = sc.get("e_at", [0.5 + 3 * i for i in range(len(ev))])
    x = 190; ytop, step = 400, 250
    last = max([i for i in range(len(ev)) if t >= ats[i]] + [-1])
    if last >= 0:
        yl = ytop + step * last * 1.0 + step * 0 
        g = ease(clamp((t - ats[last]) / 0.6)); yend = ytop + step * (last - 1 + g) if last > 0 else ytop
        rect_a(img, (x - 4, ytop, x + 4, yend), A, 0.9, 4)
    for i, (date, what, sub, kind) in enumerate(ev):
        if t < ats[i]: continue
        b = ease(clamp((t - ats[i]) / 0.5)); y = ytop + step * i
        col = R_ if kind == "bad" else (GOOD if kind == "good" else A)
        glow_dot(img, x, y, 13, col, b)
        text_a(img, (x + 60 + 40 * (1 - b), y - 50), date, F("mono", 32), col, b, "lm")
        text_a(img, (x + 60 + 40 * (1 - b), y + 10), what, fit_font("anton", 66, what, W - x - 120), WHITE, b, "lm", shadow=6)
        text_a(img, (x + 60 + 40 * (1 - b), y + 70), sub, fit_font("disp", 34, sub, W - x - 120, "Bold"), (210, 210, 205), b, "lm")
    credit(img, sc.get("bg"), 1.0); chrome(img, tg)

R.SCENE_FN.update({"lf_hook": sc_lf_hook, "lf_map": sc_lf_map, "lf_versus": sc_lf_versus, "lf_rounds": sc_lf_rounds, "lf_timeline": sc_lf_timeline})


# ---------------------------------------------------------------- reel 043: railway electrification (rl_*)
_RL = {}
def _rl_deu():
    if "deu" not in _RL:
        import json as _j
        from shapely.geometry import shape
        g = _j.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "assets", "countries.geojson")))
        for f in g["features"]:
            if f["properties"]["ADM0_A3"] == "DEU": _RL["deu"] = shape(f["geometry"])
        # illustrative network: random city graph inside Germany
        from shapely.geometry import Point, LineString
        rng = np.random.default_rng(3); G = _RL["deu"]; minx, miny, maxx, maxy = G.bounds; pts = []
        while len(pts) < 34:
            x, y = rng.uniform(minx, maxx), rng.uniform(miny, maxy)
            if G.contains(Point(x, y)): pts.append((x, y))
        segs = []
        for i, a in enumerate(pts):
            ds = sorted(((math.hypot(a[0] - b[0], a[1] - b[1]), j) for j, b in enumerate(pts) if j != i))[:3]
            for _, j in ds:
                if i < j: segs.append((a, pts[j]))
        segs.sort(key=lambda sg: (sg[0][1] + sg[1][1]) / 2, reverse=True)
        _RL["segs"] = segs; _RL["pts"] = pts
    return _RL["deu"], _RL["segs"], _RL["pts"]

def _rl_spark(img, x, y, r, col, a=1.0):
    glow_dot(img, x, y, r, col, a)
    glow_dot(img, x, y, r * 0.45, (255, 255, 255), a)

def _rl_track(img, t, a=1.0, speed=1.0):
    """perspective track with catenary and a travelling current pulse"""
    d = ImageDraw.Draw(img); A = T["accent"]; vx, vy = W / 2, 900
    for side in (-1, 1):
        d.line([(W / 2 + side * 470, H), (vx + side * 14, vy)], fill=(190, 195, 205, int(230 * a)), width=10)
    for j in range(26):
        f = ((j + t * 2.2 * speed) % 26) / 26; z = f ** 2.2; y = vy + (H - vy) * z; hw = 14 + 456 * z
        d.line([(W / 2 - hw * 1.12, y), (W / 2 + hw * 1.12, y)], fill=(110, 90, 70, int(220 * a * min(1, z * 4))), width=max(2, int(16 * z)))
    wy = lambda z: vy - 40 - 640 * z
    for j in range(8):
        f = ((j + t * 0.62 * speed) % 8) / 8; z = f ** 2.2; x = W / 2 + 560 * z; y0 = vy + (H - vy) * z
        d.line([(x, y0), (x, wy(z) - 40 * z)], fill=(150, 160, 175, int(210 * a)), width=max(2, int(14 * z)))
        d.line([(x, wy(z)), (W / 2 + 40 * z, wy(z))], fill=(150, 160, 175, int(210 * a)), width=max(2, int(8 * z)))
    d.line([(W / 2 + 40, wy(1.0)), (W / 2, wy(0.0))], fill=A + (int(255 * a),), width=6)
    for k in range(3):
        z = ((t * 0.7 * speed + k / 3) % 1.0) ** 2
        _rl_spark(img, W / 2 + 40 * z, wy(z), 10 + 26 * z, A, a)

def sc_rl_hook(img, sc, t, D, tg, k):
    cine_bg(img, sc, t, D, k, dark=0.62); A = T["accent"]; A2 = T["accent2"]
    _rl_track(img, t, 0.95, 1.2)
    rect_a(img, (0, 0, W, 760), (2, 6, 14), 0.45, 0)
    text_a(img, (W / 2, 250), sc.get("top", "6 YEARS"), F("anton", 150), A2, 1.0, "mm", shadow=16)
    g = ease_io(clamp(t / sc.get("count_dur", 3.5))); v = int(33000 * (0.62 + 0.38 * g))
    text_a(img, (W / 2, 440), f"{v:,} KM", F("anton", 190), WHITE, 1.0, "mm", shadow=16)
    text_a(img, (W / 2, 580), sc.get("sub", "OF RAIL LINES ELECTRIFIED"), fit_font("anton", 64, sc.get("sub", ""), W - 140), A, 1.0, "mm", shadow=10)
    qa = sc.get("q_at", 99)
    for i, q in enumerate(sc.get("qs", ["WHICH COUNTRY?", "WORLD RANK?"])):
        if t < qa + i * 0.6: continue
        c = ease(clamp((t - qa - i * 0.6) / 0.4)); y = 1130 + i * 150; s_ = 1 + 0.03 * math.sin(t * 5 + i)
        rect_a(img, (190, y - 62, W - 190, y + 62), (6, 10, 20), 0.85 * c, 26, A, 4)
        text_a(img, (W / 2, y), q, F("anton", int(78 * s_)), WHITE, c, "mm")
    credit(img, sc.get("bg"), 1.0); chrome(img, tg)

def sc_rl_germany(img, sc, t, D, tg, k):
    cine_bg(img, sc, t, D, k, dark=0.78); A = T["accent"]; A2 = T["accent2"]; d = ImageDraw.Draw(img)
    G, segs, pts = _rl_deu(); minx, miny, maxx, maxy = G.bounds
    sc_ = 600 / (maxy - miny); cx0 = W / 2 - (minx + maxx) / 2 * sc_ * 0.64; cy0 = 470
    P = lambda lon, lat: (cx0 + lon * sc_ * 0.64, cy0 + (maxy - lat) * sc_)
    ga = ease(clamp((t - sc.get("de_at", 0.3)) / 0.6))
    for poly in getattr(G, "geoms", [G]):
        xy = [P(*c) for c in poly.exterior.coords]
        if len(xy) > 2:
            d.polygon(xy, fill=(18, 30, 48, int(220 * ga)))
            d.line(xy + [xy[0]], fill=(200, 215, 235, int(255 * ga)), width=4)
    if ga > 0.5:
        text_a(img, (W / 2, 400), sc.get("de", "GERMANY"), F("anton", 70), WHITE, ga, "mm", shadow=8)
    na = sc.get("net_at", 1.5); g = clamp((t - na) / sc.get("net_dur", 5.0)); n = int(len(segs) * g)
    for i, (a_, b_) in enumerate(segs[:n + 1]):
        f = 1.0 if i < n else (len(segs) * g - n)
        x0, y0 = P(*a_); x1, y1 = P(*b_)
        d.line([(x0, y0), (x0 + (x1 - x0) * f, y0 + (y1 - y0) * f)], fill=A + (255,), width=5)
    for p_ in pts:
        if g > 0: glow_dot(img, *P(*p_), 5, A, min(1, g * 2))
    if 0 < g < 1:
        a_, b_ = segs[min(n, len(segs) - 1)]; x0, y0 = P(*a_); x1, y1 = P(*b_); f = len(segs) * g - n
        _rl_spark(img, x0 + (x1 - x0) * f, y0 + (y1 - y0) * f, 16, A)
    text_a(img, (W / 2, 1105), "Network lines: illustrative", F("mono", 20), (170, 180, 190), 0.8 * ga, "mm")
    ia = sc.get("in_at", 99)
    if t > ia:
        c = ease(clamp((t - ia) / 0.5))
        rect_a(img, (70, 1150, W - 70, 1420), (4, 8, 16), 0.86 * c, 24, A, 3)
        fl = R.flag("IN", 96); paste_a(img, fl, (110, 1190), c)
        text_a(img, (240, 1222), sc.get("k1", "INDIA · 2019–2025"), F("mono", 34), A2, c, "lm")
        text_a(img, (W / 2, 1310), sc.get("k2", "~33,000 KM ELECTRIFIED"), fit_font("anton", 76, sc.get("k2", ""), W - 180), WHITE, c, "mm", shadow=6)
        text_a(img, (W / 2, 1385), sc.get("k3", "≈ GERMANY'S ENTIRE RAIL NETWORK (PIB)"), fit_font("anton", 40, sc.get("k3", ""), W - 180), A, c, "mm")
    text_a(img, (W / 2, 260), typed(sc.get("kicker", ""), prog(t, 0.1, 0.8)), fit_font("mono", 30, sc.get("kicker", ""), W - 120), A, 0.95, "mm", shadow=4)
    credit(img, sc.get("bg"), 1.0); chrome(img, tg)

def sc_rl_pace(img, sc, t, D, tg, k):
    cine_bg(img, sc, t, D, k, dark=0.74); A = T["accent"]; A2 = T["accent2"]; R_ = T["alert"]; d = ImageDraw.Draw(img)
    text_a(img, (W / 2, 260), typed(sc.get("kicker", ""), prog(t, 0.1, 0.8)), fit_font("mono", 30, sc.get("kicker", ""), W - 120), A, 0.95, "mm", shadow=4)
    rows = sc.get("rows", [])
    for i, (lbl, val, unit, at, col) in enumerate(rows):
        if t < at: continue
        c = ease(clamp((t - at) / 0.5)); y = 470 + i * 400; cl = (150, 160, 175) if col == "dim" else A
        rect_a(img, (70, y - 90, W - 70, y + 250), (4, 8, 16), 0.8 * c, 24)
        text_a(img, (110, y - 40), lbl, F("mono", 34), cl, c, "lm")
        text_a(img, (110, y + 55), val, F("anton", 120), WHITE, c, "lm", shadow=8)
        text_a(img, (130 + F("anton", 120).getlength(val), y + 75), unit, F("anton", 46), cl, c, "lm")
        # wire grows each simulated "day"
        rate = float(sc.get("rates", [1.42, 15])[i]); x0, x1 = 110, W - 110; yy = y + 180
        d.line([(x0, yy), (x1, yy)], fill=(80, 90, 105, int(255 * c)), width=6)
        prog_ = ((t - at) * rate / 15 * 0.45) % 1.0 if rate < 15 else min(1.0, (t - at) * 0.45)
        xe = x0 + (x1 - x0) * prog_
        d.line([(x0, yy), (xe, yy)], fill=cl + (int(255 * c),), width=8)
        _rl_spark(img, xe, yy, 14 if i else 9, cl, c)
    sa = sc.get("stamp_at", 99)
    if t > sa:
        c = ease(clamp((t - sa) / 0.3)); st = Image.new("RGBA", (520, 170), (0, 0, 0, 0)); sd = ImageDraw.Draw(st)
        sd.rounded_rectangle([5, 5, 515, 165], 20, outline=A2 + (255,), width=8, fill=(30, 22, 4, 220))
        sd.text((260, 85), sc.get("stamp", "10× FASTER"), font=F("anton", 92), fill=A2 + (255,), anchor="mm")
        st = st.rotate(-7, expand=True, resample=Image.BICUBIC); s_ = 1.3 - 0.3 * c
        st = st.resize((int(st.width * s_), int(st.height * s_)), Image.LANCZOS)
        paste_a(img, st, (W / 2 - st.width / 2, 1290 - st.height / 2), c)
    credit(img, sc.get("bg"), 1.0); chrome(img, tg)

def _rl_battery(img, x, y, w, h, frac, col, a=1.0, t=0.0):
    rect_a(img, (x, y, x + w, y + h), (10, 14, 22), 0.9 * a, 12, (200, 210, 225), 3)
    rect_a(img, (x + w, y + h * 0.3, x + w + 12, y + h * 0.7), (200, 210, 225), a, 3)
    if frac > 0:
        rect_a(img, (x + 6, y + 6, x + 6 + (w - 12) * frac, y + h - 6), col, a, 8)
        sx = x + 6 + (w - 12) * frac * ((t * 0.8) % 1.0)
        rect_a(img, (sx - 14, y + 6, sx + 14, y + h - 6), (255, 255, 255), 0.25 * a, 6)

def sc_rl_rank(img, sc, t, D, tg, k):
    cine_bg(img, sc, t, D, k, dark=0.8); A = T["accent"]; A2 = T["accent2"]; R_ = T["alert"]
    text_a(img, (W / 2, 250), typed(sc.get("kicker", ""), prog(t, 0.1, 0.8)), fit_font("mono", 30, sc.get("kicker", ""), W - 120), A, 0.95, "mm", shadow=4)
    items = sorted(sc["items"], key=lambda it: -it[2]); ats = sc.get("r_at", {})
    y0, step = 340, 175
    for r_, (cc, name, pct) in enumerate(items):
        y = y0 + r_ * step; at = ats.get(cc, 99); shown = t >= at; c = ease(clamp((t - at) / 0.5)) if shown else 0
        hl = cc == "IN"
        rect_a(img, (50, y, W - 50, y + step - 22), (6, 10, 18) if not hl else (6, 22, 30), 0.8, 20, (A2 if hl and shown else None), 3 if hl and shown else 0)
        text_a(img, (110, y + 76), f"#{r_ + 1}", F("anton", 64), A2 if hl else A, 1.0, "mm")
        if shown:
            fl = R.flag(cc, 92); paste_a(img, fl, (170, y + 40), c)
            text_a(img, (290, y + 50), name, fit_font("anton", 52, name, 360), WHITE, c, "lm")
            if hl: text_a(img, (290, y + 105), "BROAD GAUGE · MAR 2026", F("mono", 24), A2, c, "lm")
            frac = pct / 100 * ease(clamp((t - at) / 1.2))
            _rl_battery(img, 600, y + 38, 280, 80, frac, A2 if hl else (A if pct >= 80 else (255, 170, 70) if pct >= 50 else R_), c, t)
            txt = (f"{pct:g}%" if frac >= pct / 100 - 1e-6 else f"{frac * 100:.0f}%")
            text_a(img, (740, y + 78), txt, F("anton", 50), WHITE, c, "mm", shadow=6)
        else:
            rect_a(img, (170, y + 40, 262, y + 102), (40, 46, 58), 0.9, 6)
            text_a(img, (216, y + 71), "?", F("anton", 52), (200, 205, 215), 1.0, "mm")
            text_a(img, (290, y + 76), "? ? ?", F("anton", 52), (120, 128, 140), 1.0, "lm")
            _rl_battery(img, 600, y + 38, 280, 80, 0, A, 0.6, t)
    text_a(img, (W / 2, 1420), sc.get("src", "Ministry of Railways via PIB / ThePrint, Dec 2025 · India: PIB, Mar 2026"), F("mono", 21), (190, 195, 205), 0.85, "mm")
    credit(img, sc.get("bg"), 1.0); chrome(img, tg)

def sc_rl_twist(img, sc, t, D, tg, k):
    cine_bg(img, sc, t, D, k, dark=0.76); A = T["accent"]; A2 = T["accent2"]
    text_a(img, (W / 2, 250), typed(sc.get("kicker", ""), prog(t, 0.1, 0.8)), fit_font("mono", 30, sc.get("kicker", ""), W - 120), A, 0.95, "mm", shadow=4)
    rows = sc.get("rows", []); mx = max(r[1] for r in rows)
    for i, (lbl, val, sub, at) in enumerate(rows):
        if t < at: continue
        c = ease(clamp((t - at) / 0.5)); g = ease_io(clamp((t - at) / 1.6)); y = 420 + i * 430; col = (170, 178, 190) if i == 0 else A2
        rect_a(img, (70, y - 70, W - 70, y + 300), (4, 8, 16), 0.82 * c, 24)
        text_a(img, (110, y - 15), lbl, F("mono", 34), col, c, "lm")
        text_a(img, (110, y + 85), f"{int(val * (0.62 + 0.38 * g)):,} KM", F("anton", 110), WHITE, c, "lm", shadow=8)
        text_a(img, (110, y + 165), sub, fit_font("anton", 44, sub, W - 240), col, c, "lm")
        bw = (W - 220) * (val / mx) * g
        rect_a(img, (110, y + 215, 110 + bw, y + 255), col, c, 10)
        _rl_spark(img, 110 + bw, y + 235, 14, col, c)
    sa = sc.get("stamp_at", 99)
    if t > sa:
        c = ease(clamp((t - sa) / 0.4))
        text_a(img, (W / 2, 1330), sc.get("stamp", "MORE THAN DOUBLE, IN ONE-FIFTH THE TIME"), fit_font("anton", 58, sc.get("stamp", ""), W - 120), A, c, "mm", shadow=8)
    credit(img, sc.get("bg"), 1.0); chrome(img, tg)

R.SCENE_FN.update({"rl_hook": sc_rl_hook, "rl_germany": sc_rl_germany, "rl_pace": sc_rl_pace, "rl_rank": sc_rl_rank, "rl_twist": sc_rl_twist})


# ---------------------------------------------------------------- reel 044: Korea 1953, Custodian Force India (kp_*)
_KP = {}
def _kp_polys():
    if "polys" not in _KP:
        import json as _j
        from shapely.geometry import shape, box as sbox
        g = _j.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "assets", "countries.geojson")))
        polys = {}
        for f in g["features"]:
            try: sh = shape(f["geometry"])
            except Exception: continue
            if sh.intersects(sbox(55, -12, 150, 55)): polys[f["properties"]["ADM0_A3"]] = sh
        _KP["polys"] = polys
    return _KP["polys"]

def kp_map(img, view, key):
    if ("map", key) not in _KP:
        P, k = view; polys = _kp_polys()
        lay = Image.new("RGBA", (W, H), (8, 16, 28, 255)); d = ImageDraw.Draw(lay)
        for i in range(0, W, 60): d.line([(i, 0), (i, H)], fill=(16, 28, 44, 255), width=1)
        for j in range(0, H, 60): d.line([(0, j), (W, j)], fill=(16, 28, 44, 255), width=1)
        for a3, g in polys.items():
            if a3 in ("IND", "KOR", "PRK"): continue
            _mn_draw_geom(d, g, P, fill=(30, 36, 44, 255), outline=(60, 72, 86, 255), width=2)
        for a3 in ("KOR", "PRK"):
            if a3 in polys: _mn_draw_geom(d, polys[a3], P, fill=(80, 62, 30, 255), outline=(240, 190, 90, 255), width=3)
        _mn_draw_geom(d, polys["IND"], P, fill=(30, 70, 52, 255), outline=(255, 160, 60, 255), width=4)
        _KP[("map", key)] = lay
    img.alpha_composite(_KP[("map", key)])

def _kp_key(sz, col):
    im = Image.new("RGBA", (sz * 2, sz), (0, 0, 0, 0)); d = ImageDraw.Draw(im); r = sz * 0.38
    d.ellipse([sz * 0.05, sz / 2 - r, sz * 0.05 + 2 * r, sz / 2 + r], outline=col + (255,), width=int(sz * 0.12))
    d.rectangle([sz * 0.05 + 2 * r - 4, sz * 0.44, sz * 1.9, sz * 0.56], fill=col + (255,))
    for x in (1.45, 1.7): d.rectangle([sz * x, sz * 0.56, sz * (x + 0.12), sz * 0.78], fill=col + (255,))
    return im

def _kp_person(h, col, a=1.0):
    im = Image.new("RGBA", (int(h * 0.55), h), (0, 0, 0, 0)); d = ImageDraw.Draw(im); w = h * 0.55; c = col + (int(255 * a),)
    d.ellipse([w * 0.3, 0, w * 0.7, h * 0.22], fill=c)
    d.rounded_rectangle([w * 0.12, h * 0.25, w * 0.88, h * 0.72], int(h * 0.08), fill=c)
    d.rectangle([w * 0.22, h * 0.7, w * 0.44, h], fill=c); d.rectangle([w * 0.56, h * 0.7, w * 0.78, h], fill=c)
    return im

def _kp_kicker(img, sc, t, y=260):
    text_a(img, (W / 2, y), typed(sc.get("kicker", ""), prog(t, 0.1, 0.8)), fit_font("mono", 30, sc.get("kicker", ""), W - 120), T["accent"], 0.95, "mm", shadow=4)

def sc_kp_hook(img, sc, t, D, tg, k):
    cine_bg(img, sc, t, D, k, dark=0.6); A = T["accent"]; R_ = T["alert"]
    text_a(img, (W / 2, 300), sc.get("top", "1953"), fit_font("anton", 230, sc.get("top", "1953"), W - 100), A, 1.0, "mm", shadow=18)
    text_a(img, (W / 2, 450), sc.get("sub", "KOREAN WAR · CEASEFIRE"), fit_font("anton", 66, sc.get("sub", ""), W - 140), WHITE, 1.0, "mm", shadow=10)
    sa = sc.get("sides_at", 3.0)
    if t > sa:
        c = ease(clamp((t - sa) / 0.5)); sh = 18 * math.sin(t * 9) * max(0, 1 - (t - sa) / 1.2)
        for i, cc in enumerate(("US", "CN")):
            x = 250 if i == 0 else W - 250; fl = R.flag(cc, 150)
            paste_a(img, fl, (x - fl.width / 2 + (sh if i else -sh), 620), c)
            text_a(img, (x, 790), ("US-LED UN" if i == 0 else "CHINA · N. KOREA"), F("anton", 40), WHITE, c, "mm", shadow=6)
        dd = ImageDraw.Draw(img); cx_, cy_ = W / 2, 690
        for sgn in (-1, 1): dd.line([(cx_ - 45, cy_ - 45 * sgn), (cx_ + 45, cy_ + 45 * sgn)], fill=R_ + (int(255 * c),), width=16)
        text_a(img, (W / 2, 850), sc.get("trust", "ZERO TRUST"), F("anton", 70), R_, c, "mm", shadow=8)
    pa = sc.get("pow_at", 1.5)
    if t > pa:
        g = ease(clamp((t - pa) / 1.5)); n = int(60 * g); rng = np.random.default_rng(5)
        for j in range(60):
            x = 140 + (j % 15) * 56 + rng.uniform(-6, 6); y = 900 + (j // 15) * 70
            paste_a(img, _kp_person(60, (200, 205, 215)), (x, y), (1.0 if j < n else 0.15) * 0.9)
        text_a(img, (W / 2, 1210), sc.get("pows", "THOUSANDS OF POWs REFUSED TO GO HOME"), fit_font("anton", 50, sc.get("pows", ""), W - 140), WHITE, g, "mm", shadow=8)
    qa = sc.get("q_at", 8.0)
    if t > qa:
        c = ease(clamp((t - qa) / 0.4)); s_ = 1 + 0.04 * math.sin(t * 5)
        rect_a(img, (120, 1270, W - 120, 1420), (20, 14, 6), 0.9 * c, 26, A, 4)
        kk = _kp_key(int(90 * s_), A); paste_a(img, kk, (160, 1345 - kk.height / 2), c)
        text_a(img, (W / 2 + 90, 1345), sc.get("q", "WHO GOT THE KEY?"), F("anton", int(80 * s_)), WHITE, c, "mm")
    credit(img, sc.get("bg"), 1.0); chrome(img, tg)

KP_ROUTE = [(82.0, 16.5), (88.0, 11.0), (95.5, 6.5), (100.5, 3.2), (104.3, 1.4), (108.5, 8.0), (114.5, 15.0), (121.0, 21.5), (124.5, 28.5), (125.6, 34.5), (126.6, 37.45)]
def _kp_path(P, f):
    pts = [P(*q) for q in KP_ROUTE]; L = [0.0]
    for a_, b_ in zip(pts, pts[1:]): L.append(L[-1] + math.hypot(b_[0] - a_[0], b_[1] - a_[1]))
    tgt = L[-1] * f; out = [pts[0]]
    for i in range(1, len(pts)):
        if L[i] <= tgt: out.append(pts[i])
        else:
            u = (tgt - L[i - 1]) / max(1e-6, L[i] - L[i - 1]); out.append((pts[i - 1][0] + (pts[i][0] - pts[i - 1][0]) * u, pts[i - 1][1] + (pts[i][1] - pts[i - 1][1]) * u)); break
    return out

def sc_kp_route(img, sc, t, D, tg, k):
    V = mn_view(sc.get("clon", 100.0), sc.get("clat", 22.0), sc.get("span", 72.0)); P, kk = V
    kp_map(img, V, "kp_asia"); d = ImageDraw.Draw(img); A = T["accent"]; A2 = (255, 160, 60)
    _mn_label(img, P(78.5, 22.5), "INDIA", (255, 190, 110), 0.9, 56)
    _mn_label(img, P(127.5, 40.8), "KOREA", (250, 210, 120), 0.9, 48)
    ra = sc.get("route_at", 1.0); f = ease_io(clamp((t - ra) / sc.get("route_dur", 4.0)))
    if f > 0:
        pth = _kp_path(P, f)
        for j in range(len(pth) - 1): d.line([pth[j], pth[j + 1]], fill=A2 + (255,), width=6)
        x, y = pth[-1]; glow_dot(img, x, y, 16, A2, 1.0)
        if f >= 1: glow_dot(img, *P(126.6, 37.45), 22 + 6 * math.sin(t * 6), (255, 220, 120), 1.0)
    text_a(img, (W / 2, 250), sc.get("top", "1953 · INDIA → KOREA"), F("anton", 74), A2, 1.0, "mm", shadow=10)
    cards = sc.get("cards", []); ats = sc.get("c_at", [99] * len(cards))
    for i, (big, small) in enumerate(cards):
        if t < ats[i]: continue
        c = ease(clamp((t - ats[i]) / 0.5)); y = 1110 + i * 160
        rect_a(img, (70 + 60 * (1 - c), y, W - 70, y + 140), (6, 10, 18), 0.88 * c, 22, A2, 3)
        text_a(img, (110 + 60 * (1 - c), y + 50), big, fit_font("anton", 58, big, W - 220), WHITE, c, "lm")
        text_a(img, (110 + 60 * (1 - c), y + 108), small, fit_font("mono", 28, small, W - 220), A2, c, "lm")
    text_a(img, (W / 2, 1440), "Route illustrative · India's official boundary", F("mono", 20), (160, 170, 180), 0.8, "mm")
    chrome(img, tg)

def _kp_tent(w, col):
    im = Image.new("RGBA", (w, int(w * 0.7)), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.polygon([(0, w * 0.7), (w / 2, 0), (w, w * 0.7)], fill=col + (255,)); d.polygon([(w * 0.4, w * 0.7), (w / 2, w * 0.3), (w * 0.6, w * 0.7)], fill=(20, 22, 18, 255))
    return im

def sc_kp_camp(img, sc, t, D, tg, k):
    cine_bg(img, sc, t, D, k, dark=0.72); A = T["accent"]
    _kp_kicker(img, sc, t)
    text_a(img, (W / 2, 370), sc.get("name", "HIND NAGAR"), F("anton", 150), A, ease(clamp(t / 0.4)) if t < 0.4 else 1.0, "mm", shadow=14)
    fa = sc.get("fill_at", 1.0); g = ease_io(clamp((t - fa) / sc.get("fill_dur", 4.0))); n = int(120 * g)
    for j in range(120):
        x = 90 + (j % 12) * 76; y = 520 + (j // 12) * 50 + (j % 2) * 8
        if j < n: paste_a(img, _kp_tent(62, (120, 130, 90) if j % 5 else (150, 160, 110)), (x, y), 0.95)
        else: paste_a(img, _kp_tent(62, (60, 64, 58)), (x, y), 0.25)
    ca = sc.get("count_at", 4.0)
    if t > ca:
        c = ease(clamp((t - ca) / 0.4)); gg = ease_io(clamp((t - ca) / 2.2)); v = int(22959 * (0.62 + 0.38 * gg))
        rect_a(img, (110, 1050, W - 110, 1250), (6, 10, 14), 0.88 * c, 24)
        text_a(img, (W / 2, 1130), f"{v:,}", F("anton", 140), WHITE, c, "mm", shadow=10)
        text_a(img, (W / 2, 1218), sc.get("lbl", "PRISONERS WHO REFUSED TO RETURN"), fit_font("anton", 44, sc.get("lbl", ""), W - 280), A, c, "mm")
    ma = sc.get("mix_at", 99)
    if t > ma:
        c = ease(clamp((t - ma) / 0.5))
        for i, (cc, lb) in enumerate((("CN", "CHINESE"), ("KP", "NORTH KOREAN"))):
            x = 170 + i * 420; fl = R.flag(cc, 70); paste_a(img, fl, (x, 1290), c)
            text_a(img, (x + 120, 1325), lb, F("anton", 46), WHITE, c, "lm")
        text_a(img, (W / 2, 1420), "MOSTLY", F("mono", 26), (200, 200, 190), c, "mm")
    credit(img, sc.get("bg"), 1.0); chrome(img, tg)

def sc_kp_screen(img, sc, t, D, tg, k):
    cine_bg(img, sc, t, D, k, dark=0.8); A = T["accent"]; R_ = T["alert"]
    _kp_kicker(img, sc, t)
    ra = sc.get("rule_at", 0.6); c = ease(clamp((t - ra) / 0.35))
    st = Image.new("RGBA", (760, 190), (0, 0, 0, 0)); sd = ImageDraw.Draw(st)
    sd.rounded_rectangle([5, 5, 755, 185], 20, outline=A + (255,), width=8, fill=(26, 20, 8, 230))
    sd.text((380, 70), sc.get("rule", "RULE: NO FORCE"), font=F("anton", 86), fill=A + (255,), anchor="mm")
    sd.text((380, 148), sc.get("rule2", "ON ANY PRISONER"), font=F("anton", 44), fill=(255, 255, 255, 255), anchor="mm")
    st = st.rotate(-4, expand=True, resample=Image.BICUBIC); s_ = 1.25 - 0.25 * c
    st = st.resize((int(st.width * s_), int(st.height * s_)), Image.LANCZOS); paste_a(img, st, (W / 2 - st.width / 2, 430 - st.height / 2), c)
    # spotlight room
    wa = sc.get("walk_at", 4.0); g = ease_io(clamp((t - wa) / 2.5))
    spot = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ImageDraw.Draw(spot).ellipse([W / 2 - 330, 860, W / 2 + 330, 1330], fill=(255, 230, 170, int(90 * clamp((t - wa + 0.5) / 0.6))))
    img.alpha_composite(spot.filter(ImageFilter.GaussianBlur(40)))
    for j in range(6):
        paste_a(img, _kp_person(150, (110, 115, 125)), (40 + j * 60, 1010 + (j % 2) * 10), 0.55)
    px = 400 + (W / 2 - 40 - 400) * g
    paste_a(img, _kp_person(220, (225, 228, 235)), (px - 60, 950), 1.0 if t > wa else 0.0)
    ga = sc.get("guard_at", 6.0)
    if t > ga:
        c2 = ease(clamp((t - ga) / 0.4)); paste_a(img, _kp_person(240, (255, 160, 60)), (W - 280, 930), c2)
        fl = R.flag("IN", 60); paste_a(img, fl, (W - 260, 880), c2)
        text_a(img, (W - 205, 1220), "INDIAN GUARD", F("anton", 36), (255, 180, 90), c2, "mm")
    qa = sc.get("q_at", 8.0)
    if t > qa:
        c3 = ease(clamp((t - qa) / 0.4))
        rect_a(img, (180, 720, W - 180, 860), (250, 250, 245), 0.95 * c3, 30)
        ImageDraw.Draw(img).polygon([(W / 2 - 20, 860), (W / 2 + 30, 860), (W / 2 - 10, 905)], fill=(250, 250, 245, int(240 * c3)))
        text_a(img, (W / 2, 790), sc.get("q", "WHERE DO YOU WANT TO GO?"), fit_font("anton", 56, sc.get("q", ""), W - 420), (20, 20, 24), c3, "mm")
    text_a(img, (W / 2, 1400), sc.get("src", "Each prisoner was interviewed alone (UNC / NNRC records)"), F("mono", 22), (190, 195, 200), 0.85, "mm")
    credit(img, sc.get("bg"), 1.0); chrome(img, tg)

def sc_kp_quote(img, sc, t, D, tg, k):
    cine_bg(img, sc, t, D, k, dark=0.78); A = T["accent"]; R_ = T["alert"]
    _kp_kicker(img, sc, t)
    da = sc.get("doc_at", 1.0); c = ease(clamp((t - da) / 0.6))
    paper = Image.new("RGBA", (900, 620), (232, 224, 200, 255)); pd = ImageDraw.Draw(paper)
    for y in range(60, 620, 44): pd.line([(40, y), (860, y)], fill=(210, 200, 175, 255), width=2)
    pd.text((40, 30), sc.get("doc", "TELEGRAM · 15 JAN 1954"), font=F("mono", 30), fill=(90, 70, 50, 255))
    q = sc.get("quote", "“THEY ARE OUR PRISONERS,|NOT YOURS.”").split("|")
    shown = typed("\n".join(q), prog(t, da + 0.6, da + 3.0)).split("\n")
    for j, ln in enumerate(shown): pd.text((450, 230 + j * 110), ln, font=fit_font("anton", 84, max(q, key=len), 820), fill=(30, 26, 22, 255), anchor="mm")
    pd.text((450, 500), sc.get("who", "— Chou En-lai to Nehru (as reported by Gen. Thimayya)"), font=F("mono", 24), fill=(90, 70, 50, 255), anchor="mm")
    paper = paper.rotate(2.5 * (1 - c) - 1.5, expand=True, resample=Image.BICUBIC)
    paste_a(img, paper, (W / 2 - paper.width / 2, 360 + 80 * (1 - c)), c)
    sa = sc.get("stamp_at", 99)
    if t > sa:
        c2 = ease(clamp((t - sa) / 0.3)); st = Image.new("RGBA", (800, 230), (0, 0, 0, 0)); sd = ImageDraw.Draw(st)
        sd.rounded_rectangle([5, 5, 795, 225], 20, outline=(60, 200, 120, 255), width=9, fill=(6, 30, 18, 225))
        sd.text((400, 80), sc.get("s1", "23 JAN 1954"), font=F("anton", 90), fill=(90, 230, 150, 255), anchor="mm")
        sd.text((400, 172), sc.get("s2", "~22,000 FREED FROM POW STATUS"), font=F("anton", 50), fill=(255, 255, 255, 255), anchor="mm")
        st = st.rotate(-6, expand=True, resample=Image.BICUBIC); s_ = 1.3 - 0.3 * c2
        st = st.resize((int(st.width * s_), int(st.height * s_)), Image.LANCZOS); paste_a(img, st, (W / 2 - st.width / 2, 1180 - st.height / 2), c2)
    text_a(img, (W / 2, 1420), sc.get("src", "Source: US State Dept, FRUS 1952–54 · UN doc A/2642"), F("mono", 22), (190, 195, 200), 0.85, "mm")
    credit(img, sc.get("bg"), 1.0); chrome(img, tg)

def sc_kp_ship(img, sc, t, D, tg, k):
    A = T["accent"]; fr = sc.get("frames")
    if fr:
        import glob as _g
        if "ship" not in _KP: _KP["ship"] = sorted(_g.glob(os.path.join(fr, "*.jpg")))
        fs = _KP["ship"]; i = min(len(fs) - 1, int(t * 30)); img.alpha_composite(Image.open(fs[i]).convert("RGBA"))
    else: cine_bg(img, sc, t, D, k, dark=0.6)
    rect_a(img, (0, 0, W, 330), (0, 0, 0), 0.25, 0)
    na = sc.get("n_at", 1.0)
    if t > na:
        c = ease(clamp((t - na) / 0.4)); g = ease_io(clamp((t - na) / 1.6)); v = int(round(88 * (0.62 + 0.38 * g)))
        text_a(img, (W / 2, 250), f"{v}", F("anton", 230), WHITE, c, "mm", shadow=18)
        text_a(img, (W / 2, 400), sc.get("lbl", "PRISONERS CHOSE NEITHER SIDE"), fit_font("anton", 56, sc.get("lbl", ""), W - 140), (255, 215, 120), c, "mm", shadow=10)
    ia = sc.get("india_at", 99)
    if t > ia:
        c = ease(clamp((t - ia) / 0.4)); fl = R.flag("IN", 70)
        rect_a(img, (220, 450, W - 220, 545), (6, 10, 18), 0.8 * c, 24, (255, 160, 60), 3)
        paste_a(img, fl, (250, 462), c); text_a(img, (W / 2 + 50, 497), sc.get("india", "SAILED WITH THE INDIAN FORCE"), fit_font("anton", 44, sc.get("india", ""), W - 600), WHITE, c, "mm")
    sp = sc.get("split", []); ats = sc.get("s_at", [99] * len(sp))
    for i, (cc, nn, lb) in enumerate(sp):
        if t < ats[i]: continue
        c = ease(clamp((t - ats[i]) / 0.4)); y = 1140 + i * 100
        rect_a(img, (150, y, W - 150, y + 86), (6, 10, 18), 0.85 * c, 20)
        fl = R.flag(cc, 60); paste_a(img, fl, (180, y + 13), c)
        text_a(img, (300, y + 43), nn, F("anton", 64), (255, 215, 120), c, "lm")
        text_a(img, (430, y + 43), lb, F("anton", 46), WHITE, c, "lm")
    text_a(img, (W / 2, 1440), sc.get("src", "Source: IDSA · NNRC records · 3D: illustrative"), F("mono", 20), (220, 220, 225), 0.85, "mm")
    chrome(img, tg)

R.SCENE_FN.update({"kp_hook": sc_kp_hook, "kp_route": sc_kp_route, "kp_camp": sc_kp_camp, "kp_screen": sc_kp_screen, "kp_quote": sc_kp_quote, "kp_ship": sc_kp_ship})

def sc_kp_sides(img, sc, t, D, tg, k):
    V = mn_view(127.6, 35.9, 14.0); P, kk = V
    key = ("map", "kp_korea")
    if key not in _KP:
        polys = _kp_polys(); lay = Image.new("RGBA", (W, H), (8, 16, 28, 255)); d0 = ImageDraw.Draw(lay)
        for i in range(0, W, 60): d0.line([(i, 0), (i, H)], fill=(16, 28, 44, 255), width=1)
        for j in range(0, H, 60): d0.line([(0, j), (W, j)], fill=(16, 28, 44, 255), width=1)
        for a3, g in polys.items():
            if a3 in ("KOR", "PRK"): continue
            _mn_draw_geom(d0, g, P, fill=(30, 36, 44, 255), outline=(60, 72, 86, 255), width=2)
        _mn_draw_geom(d0, polys["PRK"], P, fill=(96, 34, 34, 255), outline=(255, 120, 110, 255), width=4)
        _mn_draw_geom(d0, polys["KOR"], P, fill=(28, 52, 104, 255), outline=(120, 170, 255, 255), width=4)
        _KP[key] = lay
    img.alpha_composite(_KP[key]); d = ImageDraw.Draw(img); A = T["accent"]; R_ = (255, 110, 100); B_ = (120, 170, 255)
    text_a(img, (W / 2, 250), sc.get("top", "KOREAN WAR · 1950–1953"), F("anton", 72), A, 1.0, "mm", shadow=10)
    for cc, nm, lon, lat, col in (("KP", "NORTH KOREA", 126.6, 40.2, R_), ("KR", "SOUTH KOREA", 128.0, 36.3, B_)):
        x, y = P(lon, lat); fl = R.flag(cc, 64); paste_a(img, fl, (x - fl.width / 2, y - 70), 1.0)
        text_a(img, (x, y + 20), nm, F("anton", 46), col, 1.0, "mm", shadow=8)
    ia = sc.get("inv_at", 2.0)
    if t > ia and not sc.get("arrow", True):
        c = ease(clamp((t - ia) / 0.4)) * (1 - ease(clamp((t - sc.get("pow_at", 99)) / 0.3)))
        rect_a(img, (150, 380, W - 150, 480), (40, 8, 6), 0.88 * c, 22, (255, 80, 70), 3)
        text_a(img, (W / 2, 430), sc.get("inv", ""), fit_font("anton", 50, sc.get("inv", ""), W - 360), WHITE, c, "mm")
    elif t > ia:
        g = ease_io(clamp((t - ia) / 1.2)); x0, y0 = P(126.4, 39.3); x1, y1 = P(127.2, 36.9)
        xe, ye = x0 + (x1 - x0) * g, y0 + (y1 - y0) * g
        d.line([(x0, y0), (xe, ye)], fill=(255, 60, 50, 255), width=26)
        ang = math.atan2(ye - y0, xe - x0); hl = 60
        d.polygon([(xe + math.cos(ang) * 30, ye + math.sin(ang) * 30), (xe + math.cos(ang + 2.4) * hl, ye + math.sin(ang + 2.4) * hl), (xe + math.cos(ang - 2.4) * hl, ye + math.sin(ang - 2.4) * hl)], fill=(255, 60, 50, 255))
        c = ease(clamp((t - ia) / 0.4)) * (1 - ease(clamp((t - sc.get("pow_at", 99)) / 0.3)))
        rect_a(img, (150, 380, W - 150, 480), (40, 8, 6), 0.88 * c, 22, (255, 80, 70), 3)
        text_a(img, (W / 2, 430), sc.get("inv", "25 JUN 1950 · NORTH INVADES SOUTH"), fit_font("anton", 50, sc.get("inv", ""), W - 360), WHITE, c, "mm")
    for key2, cc, lbl, y, col in (("un_at", "US", "UN COMMAND (US-LED)", 1180, B_), ("cn_at", "CN", "CHINA", 1300, R_)):
        a_ = sc.get(key2, 99)
        if t < a_: continue
        c = ease(clamp((t - a_) / 0.45)); side = sc.get("side_" + key2, "")
        rect_a(img, (90 + 80 * (1 - c), y, W - 90, y + 105), (6, 10, 18), 0.9 * c, 22, col, 3)
        fl = R.flag(cc, 66); paste_a(img, fl, (120 + 80 * (1 - c), y + 20), c)
        text_a(img, (240 + 80 * (1 - c), y + 35), lbl, fit_font("anton", 48, lbl, W - 360), WHITE, c, "lm")
        text_a(img, (240 + 80 * (1 - c), y + 80), side, F("mono", 24), col, c, "lm")
    pa = sc.get("pow_at", 99)
    if t > pa:
        c = ease(clamp((t - pa) / 0.5))
        for j in range(5):
            f_ = ((t - pa) * 0.35 + j / 5) % 1.0
            xa, ya = P(126.2, 39.6); xb, yb = P(127.6, 36.6)
            paste_a(img, _kp_person(46, (255, 150, 140)), (xa + (xb - xa) * f_ - 60, ya + (yb - ya) * f_), c * 0.9)
            paste_a(img, _kp_person(46, (160, 200, 255)), (xb + (xa - xb) * f_ + 40, yb + (ya - yb) * f_), c * 0.9)
        rect_a(img, (150, 380, W - 150, 480), (6, 10, 18), 0.88 * c, 22, A, 3)
        text_a(img, (W / 2, 430), sc.get("pows", "PRISONERS ON BOTH SIDES"), F("anton", 54), WHITE, c, "mm")
    text_a(img, (W / 2, 1440), "Sources: Britannica · US National Park Service", F("mono", 20), (160, 170, 180), 0.8, "mm")
    chrome(img, tg)

R.SCENE_FN.update({"kp_sides": sc_kp_sides})

def sc_kp_open(img, sc, t, D, tg, k):
    cine_bg(img, sc, t, D, k, dark=0.62); A = T["accent"]
    text_a(img, (W / 2, 300), "1953", F("anton", 240), A, 1.0, "mm", shadow=18)
    text_a(img, (W / 2, 455), sc.get("sub", "INDIA · INDEPENDENT FOR JUST 6 YEARS"), fit_font("anton", 62, sc.get("sub", ""), W - 140), WHITE, 1.0, "mm", shadow=10)
    fa = sc.get("flag_at", 1.0)
    if t > fa:
        c = ease(clamp((t - fa) / 0.5)); s_ = 1 + 0.03 * math.sin(t * 3)
        fl = R.flag("IN", int(260 * s_)); paste_a(img, fl, (W / 2 - fl.width / 2, 700 - fl.height / 2), c)
        text_a(img, (W / 2, 880), "1947 → 1953", F("anton", 70), (255, 200, 120), c, "mm", shadow=8)
    for key, txt, y in (("trust_at", sc.get("t1", "THE WORLD TRUSTED INDIA"), 1080), ("job_at", sc.get("t2", "WITH A HUGE RESPONSIBILITY"), 1220)):
        a_ = sc.get(key, 99)
        if t < a_: continue
        c = ease(clamp((t - a_) / 0.4))
        rect_a(img, (110 + 60 * (1 - c), y - 60, W - 110, y + 60), (20, 14, 6), 0.88 * c, 24, A, 3)
        text_a(img, (W / 2 + 30 * (1 - c), y), txt, fit_font("anton", 62, txt, W - 280), WHITE, c, "mm")
    credit(img, sc.get("bg"), 1.0); chrome(img, tg)

R.SCENE_FN.update({"kp_open": sc_kp_open})



# ---------------------------------------------------------------- reel 045: Congo 1961, IAF Canberras (cg_*)
_CG = {}
def _cg_polys():
    if "polys" not in _CG:
        import json as _j
        from shapely.geometry import shape, box as sbox
        g = _j.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "assets", "countries.geojson")))
        polys = {}
        for f in g["features"]:
            try: sh = shape(f["geometry"])
            except Exception: continue
            if sh.intersects(sbox(-25, -40, 110, 50)): polys[f["properties"]["ADM0_A3"]] = sh
        _CG["polys"] = polys
    return _CG["polys"]

def cg_map(img, view, key):
    if ("map", key) not in _CG:
        P, k = view; polys = _cg_polys()
        lay = Image.new("RGBA", (W, H), (10, 14, 12, 255)); d = ImageDraw.Draw(lay)
        for i in range(0, W, 60): d.line([(i, 0), (i, H)], fill=(18, 26, 22, 255), width=1)
        for j in range(0, H, 60): d.line([(0, j), (W, j)], fill=(18, 26, 22, 255), width=1)
        for a3, g in polys.items():
            if a3 in ("IND", "COD"): continue
            _mn_draw_geom(d, g, P, fill=(34, 38, 34, 255), outline=(66, 74, 66, 255), width=2)
        if "COD" in polys: _mn_draw_geom(d, polys["COD"], P, fill=(70, 60, 28, 255), outline=(240, 200, 90, 255), width=4)
        _mn_draw_geom(d, polys["IND"], P, fill=(30, 70, 52, 255), outline=(255, 160, 60, 255), width=4)
        _CG[("map", key)] = lay
    img.alpha_composite(_CG[("map", key)])

def _cg_plane(kind, size, col):
    key = ("pl", kind, size, col)
    if key in _CG: return _CG[key]
    S4 = size * 4; im = Image.new("RGBA", (S4, S4), (0, 0, 0, 0)); d = ImageDraw.Draw(im); c = col + (255,)
    u = S4 / 100.0; P = lambda pts: [(x * u, y * u) for x, y in pts]
    if kind == "canberra":   # nose up
        d.ellipse([46 * u, 4 * u, 54 * u, 20 * u], fill=c)
        d.rectangle([46 * u, 12 * u, 54 * u, 88 * u], fill=c)
        d.polygon(P([(48, 36), (4, 48), (4, 56), (48, 52), (52, 52), (96, 56), (96, 48), (52, 36)]), fill=c)
        for x in (28, 72): d.rounded_rectangle([(x - 4) * u, 34 * u, (x + 4) * u, 60 * u], int(3 * u), fill=c)
        d.polygon(P([(48, 80), (30, 90), (30, 94), (50, 90), (70, 94), (70, 90), (52, 80)]), fill=c)
    else:   # fouga, V-tail
        d.ellipse([45 * u, 6 * u, 55 * u, 24 * u], fill=c)
        d.rectangle([45 * u, 15 * u, 55 * u, 84 * u], fill=c)
        d.polygon(P([(47, 40), (6, 52), (8, 58), (47, 54), (53, 54), (92, 58), (94, 52), (53, 40)]), fill=c)
        d.ellipse([2 * u, 49 * u, 12 * u, 59 * u], fill=c); d.ellipse([88 * u, 49 * u, 98 * u, 59 * u], fill=c)
        d.polygon(P([(48, 78), (30, 92), (33, 95), (50, 84), (67, 95), (70, 92), (52, 78)]), fill=c)
    im = im.resize((size, size), Image.LANCZOS); _CG[key] = im
    return im

def _cg_rot(sprite, ang):
    return sprite.rotate(ang, expand=True, resample=Image.BICUBIC)

def _cg_boom(img, x, y, r, a):
    if a <= 0: return
    g = Image.new("RGBA", (int(r * 4), int(r * 4)), (0, 0, 0, 0)); gd = ImageDraw.Draw(g); c = r * 2
    gd.ellipse([c - r * 1.6, c - r * 1.6, c + r * 1.6, c + r * 1.6], fill=(255, 120, 30, int(90 * a)))
    gd.ellipse([c - r, c - r, c + r, c + r], fill=(255, 170, 60, int(200 * a)))
    gd.ellipse([c - r * 0.5, c - r * 0.5, c + r * 0.5, c + r * 0.5], fill=(255, 240, 200, int(255 * a)))
    img.alpha_composite(g.filter(ImageFilter.GaussianBlur(r * 0.25)), (int(x - c), int(y - c)))

def _cg_kicker(img, sc, t, y=255):
    text_a(img, (W / 2, y), typed(sc.get("kicker", ""), prog(t, 0.1, 0.8)), fit_font("mono", 30, sc.get("kicker", ""), W - 120), T["accent"], 0.95, "mm", shadow=4)

def sc_cg_hook(img, sc, t, D, tg, k):
    cine_bg(img, sc, t, D, k, dark=0.66); A = T["accent"]; R_ = T["alert"]; UN = (90, 170, 255)
    text_a(img, (W / 2, 290), "1961", F("anton", 200), A, 1.0, "mm", shadow=16)
    text_a(img, (W / 2, 430), sc.get("sub", "1 JET vs THE WHOLE UN"), fit_font("anton", 78, sc.get("sub", ""), W - 120), WHITE, 1.0, "mm", shadow=12)
    # jet sweeping across
    x = -200 + (W + 400) * ((t * 0.22) % 1.0); y = 640 + 30 * math.sin(t * 2)
    jt = _cg_rot(_cg_plane("fouga", 230, (235, 235, 240)), -90); paste_a(img, jt, (x - jt.width / 2, y - jt.height / 2), 1.0)
    for j in range(6): rect_a(img, (x - 200 - j * 60, y - 3, x - 130 - j * 60, y + 3), (255, 255, 255), 0.35 - j * 0.05, 3)
    # UN blue helmets, greyed as jet passes
    for j in range(24):
        px = 120 + (j % 12) * 72; py = 840 + (j // 12) * 110
        stop = t > sc.get("stop_at", 2.0)
        col = (110, 115, 125) if stop else UN
        paste_a(img, _kp_person(90, col), (px, py), 0.9)
    if t > sc.get("stop_at", 2.0):
        c = ease(clamp((t - sc.get("stop_at", 2.0)) / 0.4))
        text_a(img, (W / 2, 1100), "UN OPERATIONS: STOPPED", F("anton", 64), R_, c, "mm", shadow=8)
    qa = sc.get("quote_at", 99)
    if t > qa:
        c = ease(clamp((t - qa) / 0.4)) * (1 - ease(clamp((t - sc.get("q_at", 99)) / 0.3)))
        rect_a(img, (70, 1170, W - 70, 1420), (8, 10, 14), 0.9 * c, 22, A, 3)
        text_a(img, (W / 2, 1240), "“ONE PLANE WOULD STOP THE UNITED STATES", fit_font("anton", 46, "“ONE PLANE WOULD STOP THE UNITED STATES", W - 200), WHITE, c, "mm")
        text_a(img, (W / 2, 1300), "AND THE WHOLE UNITED NATIONS”", F("anton", 46), WHITE, c, "mm")
        text_a(img, (W / 2, 1375), "— US State Dept official, 1961 (Dorn, JMH 2013)", F("mono", 24), A, c, "mm")
    qa2 = sc.get("q_at", 99)
    if t > qa2:
        c = ease(clamp((t - qa2) / 0.4)); s_ = 1 + 0.04 * math.sin(t * 5)
        rect_a(img, (150, 1230, W - 150, 1370), (40, 8, 6), 0.9 * c, 26, R_, 4)
        text_a(img, (W / 2, 1300), sc.get("q", "WHO WENT TO STOP IT?"), F("anton", int(76 * s_)), WHITE, c, "mm")
    credit(img, sc.get("bg"), 1.0); chrome(img, tg)

def _cg_cards(img, t, cards, ats, y0=1130, step=150, col=None):
    col = col or T["accent"]
    for i, (big, small) in enumerate(cards):
        if t < ats[i]: continue
        c = ease(clamp((t - ats[i]) / 0.5)); y = y0 + i * step
        rect_a(img, (70 + 60 * (1 - c), y, W - 70, y + 132), (6, 8, 10), 0.9 * c, 22, col, 3)
        text_a(img, (110 + 60 * (1 - c), y + 48), big, fit_font("anton", 56, big, W - 220), WHITE, c, "lm")
        text_a(img, (110 + 60 * (1 - c), y + 102), small, fit_font("mono", 26, small, W - 220), col, c, "lm")

def sc_cg_map(img, sc, t, D, tg, k):
    V = mn_view(sc.get("clon", 23.0), sc.get("clat", -11.0), sc.get("span", 46.0)); P, kk = V
    cg_map(img, V, "cg_africa"); A = T["accent"]; R_ = T["alert"]
    _mn_label(img, P(22.5, 0.5), "CONGO", (250, 215, 120), 0.95, 60)
    ka = sc.get("kat_at", 99)
    if t > ka:
        c = ease(clamp((t - ka) / 0.5)); x, y = P(26.0, -10.2)
        rr = 60 + 10 * math.sin(t * 5)
        ImageDraw.Draw(img).ellipse([x - rr, y - rr, x + rr, y + rr], outline=R_ + (int(230 * c),), width=6)
        text_a(img, (x + 80, y + 10), "KATANGA", F("anton", 54), R_, c, "lm", shadow=8)
    ja = sc.get("jet_at", 99)
    if t > ja:
        c = ease(clamp((t - ja) / 0.5)); x0, y0 = P(26.0, -10.2); ang = (t - ja) * 1.6
        jx, jy = x0 + 150 * math.cos(ang), y0 + 110 * math.sin(ang)
        jt = _cg_rot(_cg_plane("fouga", 120, (255, 120, 100)), -math.degrees(ang) - 180); paste_a(img, jt, (jx - jt.width / 2, jy - jt.height / 2), c)
    text_a(img, (W / 2, 250), sc.get("top", "CONGO · 1960–1961"), F("anton", 74), A, 1.0, "mm", shadow=10)
    _cg_cards(img, t, sc.get("cards", []), sc.get("c_at", [99] * 3), y0=1010, step=140)
    chrome(img, tg)

CG_ROUTE = [(78.0, 27.18), (70.07, 22.47), (58.0, 18.0), (45.03, 12.8), (40.0, 5.0), (36.82, -1.29), (26.0, -3.0), (15.31, -4.33)]
def sc_cg_route(img, sc, t, D, tg, k):
    V = mn_view(sc.get("clon", 47.0), sc.get("clat", 1.0), sc.get("span", 74.0)); P, kk = V
    cg_map(img, V, "cg_wide"); d = ImageDraw.Draw(img); A = T["accent"]; O = (255, 160, 60)
    _mn_label(img, P(79.0, 21.0), "INDIA", (255, 190, 110), 0.9, 52)
    _mn_label(img, P(22.5, -1.0), "CONGO", (250, 215, 120), 0.9, 46)
    ra = sc.get("route_at", 1.0); f = ease_io(clamp((t - ra) / sc.get("route_dur", 4.5)))
    pts = [P(*q) for q in CG_ROUTE]; L = [0.0]
    for a_, b_ in zip(pts, pts[1:]): L.append(L[-1] + math.hypot(b_[0] - a_[0], b_[1] - a_[1]))
    tgt = L[-1] * f; path = [pts[0]]; ang = 0
    for i in range(1, len(pts)):
        if L[i] <= tgt: path.append(pts[i])
        else:
            u = (tgt - L[i - 1]) / max(1e-6, L[i] - L[i - 1]); path.append((pts[i - 1][0] + (pts[i][0] - pts[i - 1][0]) * u, pts[i - 1][1] + (pts[i][1] - pts[i - 1][1]) * u))
            ang = math.atan2(pts[i][1] - pts[i - 1][1], pts[i][0] - pts[i - 1][0]); break
    if f > 0:
        for j in range(0, len(path) - 1): d.line([path[j], path[j + 1]], fill=O + (255,), width=6)
        for q, nm in zip(CG_ROUTE, ["AGRA", "JAMNAGAR", "", "ADEN", "", "NAIROBI", "", "LEOPOLDVILLE"]):
            x, y = P(*q)
            if nm and math.hypot(x - pts[0][0], y - pts[0][1]) <= tgt + 2:
                glow_dot(img, x, y, 9, O, 1.0); text_a(img, (x + 16, y - 20), nm, F("mono", 24), WHITE, 0.9, "lm", shadow=4)
        if f < 1:
            x, y = path[-1]; pl = _cg_rot(_cg_plane("canberra", 80, (235, 240, 245)), -math.degrees(ang) - 90)
            paste_a(img, pl, (x - pl.width / 2, y - pl.height / 2), 1.0)
    text_a(img, (W / 2, 250), sc.get("top", "9 OCT 1961 · AGRA → CONGO"), fit_font("anton", 70, sc.get("top", ""), W - 120), O, 1.0, "mm", shadow=10)
    _cg_cards(img, t, sc.get("cards", []), sc.get("c_at", [99] * 3), y0=1150, step=145, col=O)
    text_a(img, (W / 2, 1440), "Route as per Bharat Rakshak · India's official boundary", F("mono", 20), (160, 170, 165), 0.8, "mm")
    chrome(img, tg)

def _cg_airfield():
    if "field" in _CG: return _CG["field"]
    rng = np.random.default_rng(4)
    base = np.zeros((H, W, 3), np.uint8); base[:] = (46, 58, 34)
    noise = rng.integers(-12, 12, (H // 8, W // 8, 1)).astype(np.int16)
    noise = np.kron(noise, np.ones((8, 8, 1), np.int16))
    base = np.clip(base.astype(np.int16) + noise, 0, 255).astype(np.uint8)
    im = Image.fromarray(base).convert("RGBA"); d = ImageDraw.Draw(im)
    d.rectangle([420, 0, 640, H], fill=(70, 72, 74, 255))
    for y in range(40, H, 160): d.rectangle([525, y, 535, y + 80], fill=(220, 220, 210, 255))
    d.rectangle([660, 600, 980, 1150], fill=(88, 90, 92, 255)); d.rectangle([640, 700, 660, 760], fill=(80, 82, 84, 255))
    d.rectangle([860, 1180, 960, 1260], fill=(150, 140, 120, 255)); d.rectangle([880, 1150, 940, 1180], fill=(120, 110, 95, 255))
    _CG["field"] = im
    return im

CG_PARKED = [(720, 680, "canberra"), (860, 700, "canberra"), (740, 880, "fouga"), (880, 900, "canberra"), (760, 1060, "canberra")]

def sc_cg_strike(img, sc, t, D, tg, k):
    img.alpha_composite(_cg_airfield()); A = T["accent"]; R_ = T["alert"]
    sa = sc.get("strike_at", 2.0)
    hit = [False] * len(CG_PARKED)
    for p_ in range(2):
        st = sa + p_ * 2.6; g = (t - st) / 1.6
        for j, (px, py, kind) in enumerate(CG_PARKED):
            th = st + (1 - (py - 100) / (H + 300)) * 1.6
            if t > th + 0.15 and (j % 2 == p_ or p_ == 1): hit[j] = True
    for j, (px, py, kind) in enumerate(CG_PARKED):
        sp = _cg_plane("canberra" if kind == "canberra" else "fouga", 120, (60, 64, 60) if hit[j] else (180, 185, 180))
        paste_a(img, sp, (px - 60, py - 60), 1.0)
    # booms
    for p_ in range(2):
        st = sa + p_ * 2.6
        for j, (px, py, kind) in enumerate(CG_PARKED):
            if not (j % 2 == p_ or p_ == 1): continue
            th = st + (1 - (py - 100) / (H + 300)) * 1.6 + 0.15
            if th < t < th + 1.2: _cg_boom(img, px, py, 50, 1 - (t - th) / 1.2)
        if st < t < st + 1.6 and p_ == 0:
            th = st + (1 - (1220 - 100) / (H + 300)) * 1.6 + 0.15
            if th < t < th + 1.2: _cg_boom(img, 910, 1220, 70, 1 - (t - th) / 1.2)
    # flying canberras with tracers
    for p_ in range(2):
        st = sa + p_ * 2.6; g = (t - st) / 1.6
        if 0 <= g <= 1:
            y = H + 150 - (H + 300) * g
            for dx in (-80, 80):
                x = 800 + dx; pl = _cg_plane("canberra", 190, (230, 235, 240))
                paste_a(img, pl, (x - 95, y - 95), 1.0)
                for j in range(5): rect_a(img, (x - 3, y - 140 - j * 60, x + 3, y - 110 - j * 60), (255, 220, 120), 0.9, 3)
    rect_a(img, (0, 0, W, 330), (0, 0, 0), 0.45, 0)
    text_a(img, (W / 2, 245), sc.get("top", "6 DEC 1961 · KOLWEZI, KATANGA"), fit_font("anton", 68, sc.get("top", ""), W - 120), A, 1.0, "mm", shadow=10)
    _cg_cards(img, t, sc.get("cards", []), sc.get("c_at", [99] * 3), y0=1290, step=145)
    text_a(img, (W / 2, 1440), "Illustration", F("mono", 20), (200, 205, 200), 0.8, "mm")
    chrome(img, tg)

def sc_cg_dummy(img, sc, t, D, tg, k):
    img.alpha_composite(_cg_airfield()); A = T["accent"]; R_ = T["alert"]; G = (90, 230, 150)
    rect_a(img, (0, 0, W, H), (0, 0, 0), 0.35, 0)
    ha = sc.get("hit_at", 1.5); da = sc.get("dummy_at", 5.0); ra = sc.get("real_at", 8.0)
    x, y = W / 2, 820
    sp = _cg_plane("fouga", 420, (200, 200, 205) if t < ha + 0.2 else (70, 72, 70))
    paste_a(img, sp, (x - 210, y - 210), 1.0)
    if t < ha:
        rr = 240 - 60 * clamp(t / ha); d = ImageDraw.Draw(img)
        d.ellipse([x - rr, y - rr, x + rr, y + rr], outline=R_ + (230,), width=6)
        d.line([(x - rr - 40, y), (x + rr + 40, y)], fill=R_ + (230,), width=4); d.line([(x, y - rr - 40), (x, y + rr + 40)], fill=R_ + (230,), width=4)
        text_a(img, (W / 2, 1120), "TARGET: THE FOUGA JET?", F("anton", 60), WHITE, 1.0, "mm", shadow=8)
    if ha < t < ha + 1.4: _cg_boom(img, x, y, 140, 1 - (t - ha) / 1.4)
    if t > ha + 0.6 and t < da:
        text_a(img, (W / 2, 1120), "“DESTROYED”", F("anton", 90), G, ease(clamp((t - ha - 0.6) / 0.4)), "mm", shadow=8)
    if t > da:
        c = ease(clamp((t - da) / 0.3)); st = Image.new("RGBA", (700, 200), (0, 0, 0, 0)); sd = ImageDraw.Draw(st)
        sd.rounded_rectangle([5, 5, 695, 195], 20, outline=R_ + (255,), width=10, fill=(40, 6, 6, 220))
        sd.text((350, 78), "DUMMY!", font=F("anton", 110), fill=R_ + (255,), anchor="mm")
        sd.text((350, 160), "A FAKE DECOY PLANE", font=F("anton", 44), fill=(255, 255, 255, 255), anchor="mm")
        st = st.rotate(-8, expand=True, resample=Image.BICUBIC); s_ = 1.3 - 0.3 * c
        st = st.resize((int(st.width * s_), int(st.height * s_)), Image.LANCZOS); paste_a(img, st, (W / 2 - st.width / 2, 1110 - st.height / 2), c)
    if t > ra:
        g = clamp((t - ra) / 3.0); jx = 140 + 900 * g; jy = 560 - 220 * g
        jt = _cg_rot(_cg_plane("fouga", 150, (255, 225, 120)), -70); paste_a(img, jt, (jx - jt.width / 2, jy - jt.height / 2), 1.0)
        for j in range(6): rect_a(img, (jx - 60 - j * 50, jy + 14 + j * 12, jx - 20 - j * 50, jy + 20 + j * 12), (255, 255, 255), 0.4 - j * 0.06, 3)
        c = ease(clamp((t - ra) / 0.4))
        rect_a(img, (110, 1300, W - 110, 1420), (8, 10, 14), 0.9 * c, 22, (255, 225, 120), 3)
        text_a(img, (W / 2, 1360), sc.get("real", "REAL JET: TOOK OFF MINUTES EARLIER"), fit_font("anton", 52, sc.get("real", ""), W - 280), WHITE, c, "mm")
    rect_a(img, (0, 0, W, 330), (0, 0, 0), 0.45, 0)
    text_a(img, (W / 2, 245), sc.get("top", "THE TWIST"), F("anton", 80), A, 1.0, "mm", shadow=10)
    text_a(img, (W / 2, 1460), "Source: Walter Dorn, Journal of Military History, 2013 · Illustration", F("mono", 20), (200, 205, 200), 0.8, "mm")
    chrome(img, tg)

R.SCENE_FN.update({"cg_hook": sc_cg_hook, "cg_map": sc_cg_map, "cg_route": sc_cg_route, "cg_strike": sc_cg_strike, "cg_dummy": sc_cg_dummy})


# ---------------------------------------------------------------- reel 046: SIPRI Top 100, AI arms companies (sp_*)
SP_IN = (255, 160, 60); SP_US = (110, 170, 255)
def _sp_kicker(img, sc, t, y=255):
    text_a(img, (W / 2, y), typed(sc.get("kicker", ""), prog(t, 0.1, 0.8)), fit_font("mono", 30, sc.get("kicker", ""), W - 120), T["accent"], 0.95, "mm", shadow=4)

def _sp_hud(img, t, a=1.0):
    d = ImageDraw.Draw(img); c = T["accent"] + (int(90 * a),)
    for x0, y0, sx, sy in ((40, 330, 1, 1), (W - 40, 330, -1, 1), (40, 1440, 1, -1), (W - 40, 1440, -1, -1)):
        d.line([(x0, y0), (x0 + 70 * sx, y0)], fill=c, width=4); d.line([(x0, y0), (x0, y0 + 70 * sy)], fill=c, width=4)
    yy = 330 + (t * 260) % 1110; d.line([(40, yy), (W - 40, yy)], fill=T["accent"] + (int(40 * a),), width=2)

def sc_sp_hook(img, sc, t, D, tg, k):
    cine_bg(img, sc, t, D, k, dark=0.7); A = T["accent"]; R_ = T["alert"]; _sp_hud(img, t)
    text_a(img, (W / 2, 290), sc.get("top", "TOP 100 ARMS MAKERS"), fit_font("anton", 100, sc.get("top", ""), W - 100), WHITE, 1.0, "mm", shadow=14)
    text_a(img, (W / 2, 410), sc.get("sub", "2 SURPRISE NEWCOMERS"), F("anton", 76), A, 1.0, "mm", shadow=10)
    tags = sc.get("tags", ["AI", "</>"]); n = len(tags); cw = (W - 160 - (n - 1) * 30) / n
    for i, tag in enumerate(tags):
        x0 = 80 + i * (cw + 30); y0 = 520; pul = 0.5 + 0.5 * math.sin(t * 3 + i)
        rect_a(img, (x0, y0, x0 + cw, y0 + 520), (8, 10, 16), 0.86, 26, A, 3)
        if sc.get("tricolor"):
            for j, cl in enumerate(((255, 153, 51), (245, 245, 245), (19, 136, 8))): rect_a(img, (x0 + 20, y0 + 20 + j * 14, x0 + cw - 20, y0 + 32 + j * 14), cl, 0.95, 4)
        text_a(img, (x0 + cw / 2, y0 + 230), "?", F("anton", 240), (255, 255, 255), 0.55 + 0.45 * pul, "mm", shadow=10)
        tw = F("anton", 50).getlength(tag) + 50
        rect_a(img, (x0 + cw / 2 - tw / 2, y0 + 400, x0 + cw / 2 + tw / 2, y0 + 470), A, 0.9, 16)
        text_a(img, (x0 + cw / 2, y0 + 435), tag, F("anton", 50), (10, 10, 14), 1.0, "mm")
    aa = sc.get("age_at", 99)
    if t > aa:
        c = ease(clamp((t - aa) / 0.4))
        rect_a(img, (110, 1080, W - 110, 1190), (40, 8, 6), 0.9 * c, 22, R_, 3)
        text_a(img, (W / 2, 1135), sc.get("age", "ONE IS ONLY 9 YEARS OLD"), F("anton", 60), WHITE, c, "mm")
    qa = sc.get("q_at", 99)
    if t > qa:
        c = ease(clamp((t - qa) / 0.4)); s_ = 1 + 0.04 * math.sin(t * 5)
        text_a(img, (W / 2, 1300), sc.get("q", "WHO ARE THEY? WHERE IS INDIA?"), fit_font("anton", int(68 * s_), sc.get("q", ""), W - 120), A, c, "mm", shadow=10)
    credit(img, sc.get("bg"), 1.0); chrome(img, tg)

def sc_sp_record(img, sc, t, D, tg, k):
    cine_bg(img, sc, t, D, k, dark=0.72); A = T["accent"]; _sp_hud(img, t); _sp_kicker(img, sc, t)
    g = ease_io(clamp(t / sc.get("count_dur", 3.0))); v = 766 * (0.62 + 0.38 * g)
    text_a(img, (W / 2, 470), f"${v:,.0f}", F("anton", 230), WHITE, 1.0, "mm", shadow=16)
    text_a(img, (W / 2, 620), "BILLION", F("anton", 90), A, 1.0, "mm", shadow=10)
    text_a(img, (W / 2, 720), sc.get("lbl", "ARMS SALES OF THE TOP 100 · 2025"), fit_font("anton", 48, sc.get("lbl", ""), W - 160), (225, 228, 235), 1.0, "mm", shadow=8)
    ba = sc.get("bars_at", 99)
    if t > ba:
        c = ease(clamp((t - ba) / 0.4)); gg = ease_io(clamp((t - ba) / 1.2))
        for i, (yr, val, col) in enumerate((("2024", 679, (150, 155, 165)), ("2025", 766, A))):
            y = 860 + i * 150; bw = (W - 420) * val / 766 * gg
            text_a(img, (110, y + 45), yr, F("anton", 56), WHITE, c, "lm")
            rect_a(img, (260, y, 260 + bw, y + 90), col, c, 14)
            text_a(img, (280 + bw, y + 45), f"${val}B", F("anton", 52), WHITE, c, "lm", shadow=6)
    sa = sc.get("stamp_at", 99)
    if t > sa:
        c = ease(clamp((t - sa) / 0.3)); st = Image.new("RGBA", (600, 170), (0, 0, 0, 0)); sd = ImageDraw.Draw(st)
        sd.rounded_rectangle([5, 5, 595, 165], 20, outline=(255, 90, 80, 255), width=9, fill=(40, 6, 6, 220))
        sd.text((300, 85), "NEW RECORD", font=F("anton", 96), fill=(255, 90, 80, 255), anchor="mm")
        st = st.rotate(-6, expand=True, resample=Image.BICUBIC); s_ = 1.3 - 0.3 * c
        st = st.resize((int(st.width * s_), int(st.height * s_)), Image.LANCZOS); paste_a(img, st, (W / 2 - st.width / 2, 1260 - st.height / 2), c)
    credit(img, sc.get("bg"), 1.0); chrome(img, tg)

def sc_sp_ai(img, sc, t, D, tg, k):
    cine_bg(img, sc, t, D, k, dark=0.75); A = T["accent"]; G = (90, 230, 150); _sp_hud(img, t); _sp_kicker(img, sc, t)
    cards = sc.get("cards", []); ats = sc.get("c_at", [99] * len(cards))
    for i, (name, rank, rev, pct, note) in enumerate(cards):
        if t < ats[i]: continue
        c = ease(clamp((t - ats[i]) / 0.5)); g = ease_io(clamp((t - ats[i] - 0.3) / 1.6)); y0 = 340 + i * 540; dx = 120 * (1 - c) * (-1 if i == 0 else 1)
        rect_a(img, (70 + dx, y0, W - 70 + dx, y0 + 490), (8, 10, 16), 0.88 * c, 26, SP_US, 3)
        fl = R.flag("US", 64); paste_a(img, fl, (110 + dx, y0 + 40), c)
        text_a(img, (210 + dx, y0 + 72), name, F("anton", 76), WHITE, c, "lm")
        text_a(img, (W - 110 + dx, y0 + 72), rank, F("anton", 70), A, c, "rm")
        text_a(img, (110 + dx, y0 + 170), "ARMS REVENUE 2025", F("mono", 28), (190, 195, 205), c, "lm")
        text_a(img, (110 + dx, y0 + 235), rev, F("anton", 74), WHITE, c, "lm")
        text_a(img, (110 + dx, y0 + 330), "GROWTH IN ONE YEAR", F("mono", 28), (190, 195, 205), c, "lm")
        pv = int(pct * g); text_a(img, (110 + dx, y0 + 410), f"+{pv}%", F("anton", 110), G, c, "lm", shadow=8)
        # arrow
        ax = 620 + dx; ay = y0 + 450 - 230 * g
        ImageDraw.Draw(img).line([(620 + dx, y0 + 450), (ax + 260 * g, ay)], fill=G + (int(255 * c),), width=12)
        if note: text_a(img, (W - 110 + dx, y0 + 170), note, F("mono", 26), A, c, "rm")
    credit(img, sc.get("bg"), 1.0); chrome(img, tg)

def sc_sp_ladder(img, sc, t, D, tg, k):
    cine_bg(img, sc, t, D, k, dark=0.8); A = T["accent"]; _sp_hud(img, t); _sp_kicker(img, sc, t)
    rows = sc.get("rows", []); ats = sc.get("r_at", [99] * len(rows))
    for i, row in enumerate(rows):
        rank, name, cc, rev = row[:4]
        y = 340 + i * 205; at = ats[i]
        col = SP_IN if cc == "IN" else SP_US
        if t < at:
            rect_a(img, (70, y, W - 70, y + 180), (20, 22, 28), 0.6, 22); text_a(img, (130, y + 90), f"#{rank}", F("anton", 64), (110, 115, 125), 1.0, "lm"); continue
        c = ease(clamp((t - at) / 0.45)); dx = 140 * (1 - c)
        rect_a(img, (70 + dx, y, W - 70, y + 180), (8, 10, 16), 0.9 * c, 22, col, 4)
        text_a(img, (130 + dx, y + 90), f"#{rank}", F("anton", 70), col, c, "lm")
        fl = R.flag(cc, 70); paste_a(img, fl, (300 + dx, y + 55), c)
        text_a(img, (410 + dx, y + 70), name, fit_font("anton", 60, name, 480), WHITE, c, "lm")
        text_a(img, (410 + dx, y + 135), rev, F("mono", 30), col, c, "lm")
        if len(rows[i]) > 4 and rows[i][4]: text_a(img, (W - 110, y + 135), rows[i][4], F("anton", 38), (90, 230, 150), c, "rm")
        if cc != "IN" and sc.get("ai_tag", True): text_a(img, (W - 110, y + 90), "AI", F("anton", 56), A, c, "rm")
    na = sc.get("note_at", 99)
    if t > na:
        c = ease(clamp((t - na) / 0.4))
        text_a(img, (W / 2, 1420), sc.get("note", "HAL & BEL: STILL AHEAD OF BOTH AI FIRMS"), fit_font("anton", 54, sc.get("note", ""), W - 120), SP_IN, c, "mm", shadow=8)
    credit(img, sc.get("bg"), 1.0); chrome(img, tg)

def sc_sp_race(img, sc, t, D, tg, k):
    cine_bg(img, sc, t, D, k, dark=0.82); A = T["accent"]; _sp_hud(img, t); _sp_kicker(img, sc, t)
    rows = sc.get("rows", []); ra = sc.get("race_at", 0.8); g = ease_io(clamp((t - ra) / 3.0)); mx = max(r[2] for r in rows)
    ca = sc.get("cmp_at", 99); fade = 1 - ease(clamp((t - ca) / 0.4))
    if fade > 0:
        for i, (name, cc, pct) in enumerate(rows):
            y = 380 + i * 170; col = SP_IN if cc == "IN" else SP_US
            fl = R.flag(cc, 56); paste_a(img, fl, (80, y + 10), fade)
            text_a(img, (170, y + 38), name, F("anton", 50), WHITE, fade, "lm")
            bw = (W - 420) * pct / mx * g
            rect_a(img, (90, y + 80, 90 + max(8, bw), y + 130), col, fade, 12)
            text_a(img, (110 + bw, y + 105), (f"{pct * g:.0f}%" if pct >= 10 else f"{pct * g:.1f}%") + " ▲", F("anton", 46), WHITE, fade, "lm", shadow=6)
    if t > ca:
        c = ease(clamp((t - ca) / 0.5)); gg = ease_io(clamp((t - ca) / 1.4))
        text_a(img, (W / 2, 380), "ARMS REVENUE 2025", F("mono", 34), A, c, "mm")
        for i, (cc, lbl, val, col) in enumerate((("IN", "INDIA · 3 FIRMS", 8, SP_IN), ("CN", "CHINA · 8 FIRMS", 98, (255, 90, 80)))):
            x0 = 130 + i * 470; base = 1300; hh = 800 * val / 98 * gg
            rect_a(img, (x0, base - hh, x0 + 340, base), col, c, 16)
            fl = R.flag(cc, 80); paste_a(img, fl, (x0 + 130, base + 20), c)
            text_a(img, (x0 + 170, base - hh - 60), f"${val * gg:.0f}B" if gg < 1 else f"${val}B", F("anton", 84), WHITE, c, "mm", shadow=8)
            text_a(img, (x0 + 170, base + 140), lbl, F("anton", 40), WHITE, c, "mm")
    credit(img, sc.get("bg"), 1.0); chrome(img, tg)

R.SCENE_FN.update({"sp_hook": sc_sp_hook, "sp_record": sc_sp_record, "sp_ai": sc_sp_ai, "sp_ladder": sc_sp_ladder, "sp_race": sc_sp_race})

def sc_sp_bars(img, sc, t, D, tg, k):
    cine_bg(img, sc, t, D, k, dark=0.78); A = T["accent"]; _sp_hud(img, t); _sp_kicker(img, sc, t)
    big = sc.get("big", ""); ba = sc.get("big_at", 0.3)
    if t > ba:
        c = ease(clamp((t - ba) / 0.4))
        text_a(img, (W / 2, 420), big, fit_font("anton", 170, big, W - 120), WHITE, c, "mm", shadow=14)
        text_a(img, (W / 2, 545), sc.get("big_lbl", ""), fit_font("anton", 50, sc.get("big_lbl", ""), W - 160), A, c, "mm", shadow=8)
    bars = sc.get("bars", []); ats = sc.get("b_at", [99] * len(bars)); mx = max(b[1] for b in bars) if bars else 1
    for i, (lbl, val, disp) in enumerate(bars):
        if t < ats[i]: continue
        c = ease(clamp((t - ats[i]) / 0.4)); g = ease_io(clamp((t - ats[i]) / 1.2)); y = 680 + i * 170
        last = i == len(bars) - 1; col = SP_IN if last else (170, 175, 185)
        text_a(img, (90, y + 20), lbl, F("anton", 46), WHITE, c, "lm")
        bw = max(14, (W - 420) * val / mx * g)
        rect_a(img, (90, y + 60, 90 + bw, y + 130), col, c, 14)
        text_a(img, (110 + bw, y + 95), disp, F("anton", 50), WHITE, c, "lm", shadow=6)
    sa = sc.get("stamp_at", 99)
    if t > sa:
        c = ease(clamp((t - sa) / 0.3)); st = Image.new("RGBA", (760, 180), (0, 0, 0, 0)); sd = ImageDraw.Draw(st)
        sd.rounded_rectangle([5, 5, 755, 175], 20, outline=(90, 230, 150, 255), width=9, fill=(6, 30, 18, 225))
        sd.text((380, 90), sc.get("stamp", ""), font=fit_font("anton", 92, sc.get("stamp", ""), 700), fill=(90, 230, 150, 255), anchor="mm")
        st = st.rotate(-5, expand=True, resample=Image.BICUBIC); s_ = 1.3 - 0.3 * c
        st = st.resize((int(st.width * s_), int(st.height * s_)), Image.LANCZOS); paste_a(img, st, (W / 2 - st.width / 2, 1330 - st.height / 2), c)
    text_a(img, (W / 2, 1440), sc.get("src", ""), F("mono", 20), (190, 195, 205), 0.85, "mm")
    credit(img, sc.get("bg"), 1.0); chrome(img, tg)

R.SCENE_FN.update({"sp_bars": sc_sp_bars})


# ---------------------------------------------------------------- reel 047: Pakistan after Op Sindoor (pk_*)
def _pk_pulse_pak(img, V, t, a=1.0):
    P, kk = V; pak = _mn_geo()[0].get("PAK")
    if pak is None: return
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    al = int((70 + 50 * math.sin(t * 3)) * a)
    _mn_draw_geom(d, pak, P, fill=(232, 64, 70, al), outline=(255, 110, 100, int(255 * a)), width=5)
    img.alpha_composite(lay)

def sc_pk_hook(img, sc, t, D, tg, k):
    V = mn_view(72.0, 27.5, 26.0); P, kk = V; mn_map(img, V, "pk_hook")
    _pk_pulse_pak(img, V, t)
    _mn_label(img, P(69.5, 29.0), "PAKISTAN", (255, 160, 150), 1.0, 56); _mn_label(img, P(78.5, 23.5), "INDIA", (130, 230, 170), 0.9, 52)
    cx, cy = P(69.5, 29.0); ang = t * 2.2; d = ImageDraw.Draw(img); R0 = 420
    for j in range(14):
        a2 = ang - j * 0.04; d.line([(cx, cy), (cx + R0 * math.cos(a2), cy + R0 * math.sin(a2))], fill=(255, 120, 100, max(0, 120 - j * 9)), width=4)
    rect_a(img, (60, 220, W - 60, 560), (5, 8, 10), 0.78, 24)
    text_a(img, (W / 2, 300), sc.get("top", "OPERATION SINDOOR + 19 MONTHS"), fit_font("anton", 70, sc.get("top", ""), W - 180), WHITE, 1.0, "mm", shadow=8)
    q = sc.get("q", "WHAT IS PAKISTAN CHANGING?"); s_ = 1.0 + 0.04 * math.sin(t * 4)
    text_a(img, (W / 2, 450), q, fit_font("anton", int(96 * s_), q, W - 160), T["accent"], 1.0, "mm", shadow=10)
    pa = sc.get("price_at", 99)
    if t > pa:
        c = ease(clamp((t - pa) / 0.4))
        rect_a(img, (110, 1240, W - 110, 1390), (40, 8, 6), 0.9 * c, 24, (255, 90, 80), 3)
        text_a(img, (W / 2, 1315), sc.get("price", "AND WHO PAYS THE PRICE?"), fit_font("anton", 66, sc.get("price", ""), W - 280), WHITE, c, "mm")
    chrome(img, tg)

def sc_pk_weak(img, sc, t, D, tg, k):
    V = mn_view(70.0, 30.0, 20.0); P, kk = V; mn_map(img, V, "pk_weak", dim=0.5)
    _pk_pulse_pak(img, V, t, 0.7)
    rect_a(img, (60, 220, W - 60, 420), (5, 8, 10), 0.8, 22)
    text_a(img, (W / 2, 275), typed(sc.get("kicker", ""), prog(t, 0.1, 0.8)), fit_font("mono", 28, sc.get("kicker", ""), W - 160), T["accent"], 0.95, "mm")
    text_a(img, (W / 2, 355), sc.get("title", "GAPS EXPOSED"), F("anton", 76), WHITE, 1.0, "mm", shadow=8)
    items = sc.get("items", []); ats = sc.get("i_at", [99] * len(items))
    for i, lbl in enumerate(items):
        if t < ats[i]: continue
        c = ease(clamp((t - ats[i]) / 0.35)); y = 1010 + i * 140
        rect_a(img, (110 + 60 * (1 - c), y, W - 110, y + 118), (30, 6, 6), 0.9 * c, 22, (255, 90, 80), 3)
        text_a(img, (160 + 60 * (1 - c), y + 59), lbl, fit_font("anton", 60, lbl, W - 460), WHITE, c, "lm")
        st = "WEAK"; text_a(img, (W - 150, y + 59), st, F("anton", 54), (255, 90, 80), c, "rm")
        # crack
        dd = ImageDraw.Draw(img); x0 = W - 330; rng = np.random.default_rng(i + 3); px, py = x0, y + 10; pts = [(px, py)]
        for _ in range(5): px += rng.uniform(-14, 14); py += 20; pts.append((px, py))
        dd.line(pts, fill=(255, 90, 80, int(220 * c)), width=4)
    text_a(img, (W / 2, 1440), sc.get("src", "Source: CLAWS paper, Dec 2026 (via Free Press Journal)"), F("mono", 20), (190, 195, 200), 0.85, "mm")
    chrome(img, tg)

R.SCENE_FN.update({"pk_hook": sc_pk_hook, "pk_weak": sc_pk_weak})

# ---------------------------------------------------------------- reel 048: Ordnance factories -> 7 DPSUs (of_*)
OF_RED = (232, 70, 64); OF_GRN = (90, 230, 150)

def _of_factory(d, x, y, s, col, a=1.0, smoke_t=None, smoke_col=(150, 150, 150)):
    al = int(255 * a)
    # body + sawtooth roof + chimney
    d.rectangle([x - 40 * s, y - 10 * s, x + 40 * s, y + 30 * s], fill=col + (al,))
    for j in range(3):
        x0 = x - 40 * s + j * 26.7 * s
        d.polygon([(x0, y - 10 * s), (x0 + 26.7 * s, y - 10 * s), (x0 + 26.7 * s, y - 30 * s)], fill=col + (al,))
    d.rectangle([x + 22 * s, y - 52 * s, x + 32 * s, y - 10 * s], fill=col + (al,))
    for j in range(2):
        d.rectangle([x - 30 * s + j * 30 * s, y + 6 * s, x - 18 * s + j * 30 * s, y + 18 * s], fill=(10, 12, 16, al))
    if smoke_t is not None:
        for j in range(3):
            ph = (smoke_t * 0.6 + j / 3.0) % 1.0; r = (6 + 10 * ph) * s
            cx = x + 27 * s + 10 * s * ph; cy = y - 58 * s - 40 * s * ph
            d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=smoke_col + (int(al * 0.55 * (1 - ph)),))

def _of_grid(n=41, cols=7, x0=150, y0=720, dx=130, dy=118):
    return [(x0 + (i % cols) * dx, y0 + (i // cols) * dy) for i in range(n)]

def sc_of_hook(img, sc, t, D, tg, k):
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    pul = 0.6 + 0.4 * math.sin(t * 3)
    for i, (x, y) in enumerate(_of_grid()):
        col = tuple(int(c * (0.75 + 0.25 * pul)) for c in OF_RED)
        _of_factory(d, x, y + 6 * math.sin(t * 2 + i), 0.95, col, 0.95, smoke_t=t + i * 0.13, smoke_col=(120, 110, 110))
    img.alpha_composite(lay)
    rect_a(img, (60, 220, W - 60, 600), (5, 8, 10), 0.82, 24)
    text_a(img, (W / 2, 300), sc.get("top", ""), fit_font("anton", 64, sc.get("top", ""), W - 180), (255, 140, 130), 1.0, "mm", shadow=8)
    big = sc.get("big", ""); s_ = 1.0 + 0.03 * math.sin(t * 4)
    text_a(img, (W / 2, 420), big, fit_font("anton", int(120 * s_), big, W - 160), WHITE, 1.0, "mm", shadow=12)
    qa = sc.get("q_at", 99)
    if t > qa:
        c = ease(clamp((t - qa) / 0.4))
        text_a(img, (W / 2, 535), sc.get("q", ""), fit_font("anton", 70, sc.get("q", ""), W - 180), T["accent"], c, "mm", shadow=8)
    chrome(img, tg)

def sc_of_split(img, sc, t, D, tg, k):
    rect_a(img, (60, 220, W - 60, 430), (5, 8, 10), 0.8, 22)
    text_a(img, (W / 2, 275), typed(sc.get("kicker", ""), prog(t, 0.1, 0.8)), fit_font("mono", 28, sc.get("kicker", ""), W - 160), T["accent"], 0.95, "mm")
    text_a(img, (W / 2, 365), sc.get("title", ""), fit_font("anton", 80, sc.get("title", ""), W - 160), WHITE, 1.0, "mm", shadow=8)
    ma = sc.get("m_at", 99); g = ease_io(clamp((t - ma) / 1.6))
    names = sc.get("cos", []); nC = len(names)
    cards = [(W / 2 + (360 if j % 2 else -360) * 0 , 0) for j in range(nC)]
    # card layout: 2 columns
    cpos = []
    for j in range(nC):
        col_ = j % 2 if j < nC - 1 else 0.5; row = j // 2
        cx = W / 2 - 230 + 460 * col_; cy = 640 + row * 175
        cpos.append((cx, cy))
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    for i, (x, y) in enumerate(_of_grid()):
        tx, ty_ = cpos[i % nC]
        px = x + (tx - x) * g; py = y + (ty_ - y) * g; s = 0.95 * (1 - g) + 0.35 * g
        col = tuple(int(a + (b - a) * g) for a, b in zip((190, 120, 110), OF_GRN))
        _of_factory(d, px, py, s, col, 1.0 - 0.9 * clamp((t - ma - 1.4) / 0.4), smoke_t=t + i * 0.13 if g < 0.5 else None)
    img.alpha_composite(lay)
    if t > ma + 1.3:
        for j, nm in enumerate(names):
            c = ease(clamp((t - ma - 1.3 - j * 0.12) / 0.35)); cx, cy = cpos[j]
            rect_a(img, (cx - 210, cy - 70, cx + 210, cy + 70), (6, 30, 18), 0.9 * c, 20, OF_GRN, 3)
            text_a(img, (cx, cy - 18), nm[0], F("anton", 56), WHITE, c, "mm")
            text_a(img, (cx, cy + 34), nm[1], fit_font("mono", 20, nm[1], 390), (190, 230, 205), c, "mm")
    da = sc.get("d_at", 99)
    if t > da:
        c = ease(clamp((t - da) / 0.35))
        rect_a(img, (150, 1310, W - 150, 1420), (40, 26, 4), 0.92 * c, 20, T["accent"], 3)
        text_a(img, (W / 2, 1365), sc.get("date", ""), fit_font("anton", 58, sc.get("date", ""), W - 360), T["accent"], c, "mm")
    text_a(img, (W / 2, 1450), sc.get("src", ""), F("mono", 20), (190, 195, 200), 0.85, "mm")
    chrome(img, tg)

def sc_of_flip(img, sc, t, D, tg, k):
    rect_a(img, (60, 220, W - 60, 420), (5, 8, 10), 0.8, 22)
    text_a(img, (W / 2, 275), typed(sc.get("kicker", ""), prog(t, 0.1, 0.8)), fit_font("mono", 28, sc.get("kicker", ""), W - 160), T["accent"], 0.95, "mm")
    text_a(img, (W / 2, 355), sc.get("title", ""), fit_font("anton", 76, sc.get("title", ""), W - 160), WHITE, 1.0, "mm", shadow=8)
    v0, v1 = sc.get("v0", -2844), sc.get("v1", 3814); fa = sc.get("f_at", 99)
    g = ease_io(clamp((t - fa) / 2.4)) if t > fa else 0.0
    v = v0 + (v1 - v0) * g
    cx, cy, R0 = W / 2, 980, 360
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    for j in range(60):
        a0 = math.pi + j * math.pi / 60; a1 = a0 + math.pi / 60 * 0.8; f = j / 59
        col = tuple(int(a + (b - a) * f) for a, b in zip(OF_RED, OF_GRN))
        d.arc([cx - R0, cy - R0, cx + R0, cy + R0], math.degrees(a0), math.degrees(a1), fill=col + (230,), width=46)
    f = (v - v0) / (v1 - v0); ang = math.pi + f * math.pi + 0.02 * math.sin(t * 9) * (1 - g if t > fa else 1)
    d.line([(cx, cy), (cx + (R0 - 70) * math.cos(ang), cy + (R0 - 70) * math.sin(ang))], fill=(255, 255, 255, 255), width=12)
    d.ellipse([cx - 26, cy - 26, cx + 26, cy + 26], fill=(255, 255, 255, 255))
    img.alpha_composite(lay)
    text_a(img, (cx - R0, cy + 60), sc.get("l0", "FY 2019-20"), F("anton", 40), OF_RED, 1.0, "mm")
    text_a(img, (cx + R0, cy + 60), sc.get("l1", "FY 2025-26"), F("anton", 40), OF_GRN, 1.0, "mm")
    col = OF_RED if v < 0 else OF_GRN; sgn = "−" if v < 0 else "+"
    num = f"{sgn}₹{abs(int(round(v))):,} CR"
    text_a(img, (cx, cy + 180), num, F("anton", 120), col, 1.0, "mm", shadow=12)
    text_a(img, (cx, cy + 275), "LOSS" if v < 0 else "PROFIT", F("anton", 60), col, 1.0, "mm", shadow=6)
    text_a(img, (W / 2, 1450), sc.get("src", ""), F("mono", 20), (190, 195, 200), 0.85, "mm")
    chrome(img, tg)

def sc_of_export(img, sc, t, D, tg, k):
    rect_a(img, (60, 220, W - 60, 420), (5, 8, 10), 0.8, 22)
    text_a(img, (W / 2, 275), typed(sc.get("kicker", ""), prog(t, 0.1, 0.8)), fit_font("mono", 28, sc.get("kicker", ""), W - 160), T["accent"], 0.95, "mm")
    text_a(img, (W / 2, 355), sc.get("title", ""), fit_font("anton", 76, sc.get("title", ""), W - 160), WHITE, 1.0, "mm", shadow=8)
    base = 1215; Hmax = 620; a0 = sc.get("a_at", 0.5); b0 = sc.get("b_at", 99)
    if t > a0:
        c = ease(clamp((t - a0) / 0.4)); x = 300
        rect_a(img, (x - 110, base - 12, x + 110, base), (170, 175, 185), c, 4)
        text_a(img, (x, base - 60), "₹80 CR", F("anton", 64), WHITE, c, "mm", shadow=6)
        text_a(img, (x, base + 45), sc.get("l0", "BEFORE 2021"), F("anton", 36), (190, 195, 205), c, "mm")
    if t > b0:
        c = ease(clamp((t - b0) / 0.3)); g = ease_io(clamp((t - b0) / 2.0)); x = 760; hh = Hmax * g
        rect_a(img, (x - 130, base - hh, x + 130, base), OF_GRN, c, 10)
        val = int(80 + (4500 - 80) * g)
        text_a(img, (x, base - hh - 55), f"₹{val:,}+ CR" if g > 0.99 else f"₹{val:,} CR", F("anton", 64), WHITE, c, "mm", shadow=6)
        text_a(img, (x, base + 45), sc.get("l1", "FY 2025-26"), F("anton", 36), OF_GRN, c, "mm")
    xa = sc.get("x_at", 99)
    if t > xa:
        c = ease(clamp((t - xa) / 0.3)); s_ = 1.4 - 0.4 * c
        text_a(img, (300, 760), sc.get("mult", "56×"), F("anton", int(190 * s_)), T["accent"], c, "mm", shadow=16)
        text_a(img, (300, 880), sc.get("mult_lbl", "TIMES MORE"), F("anton", 44), T["accent"], c, "mm", shadow=6)
    ra = sc.get("r_at", 99)
    if t > ra:
        regs = sc.get("regions", []); xs = 90
        for j, r_ in enumerate(regs):
            c = ease(clamp((t - ra - j * 0.25) / 0.3)); f_ = F("anton", 38); w_ = f_.getlength(r_) + 44
            rect_a(img, (xs, 1325, xs + w_, 1395), (6, 30, 18), 0.9 * c, 18, OF_GRN, 3)
            text_a(img, (xs + w_ / 2, 1360), r_, f_, WHITE, c, "mm"); xs += w_ + 18
    text_a(img, (W / 2, 1450), sc.get("src", ""), F("mono", 20), (190, 195, 200), 0.85, "mm")
    chrome(img, tg)

R.SCENE_FN.update({"of_hook": sc_of_hook, "of_split": sc_of_split, "of_flip": sc_of_flip, "of_export": sc_of_export})

# ---------------------------------------------------------------- reel 049: Fa'az vs Astra (fz_*)
def sc_fz_claim(img, sc, t, D, tg, k):
    rect_a(img, (60, 220, W - 60, 400), (5, 8, 10), 0.8, 22)
    text_a(img, (W / 2, 270), typed(sc.get("kicker", ""), prog(t, 0.1, 0.8)), fit_font("mono", 28, sc.get("kicker", ""), W - 160), T["accent"], 0.95, "mm")
    text_a(img, (W / 2, 345), sc.get("title", ""), fit_font("anton", 72, sc.get("title", ""), W - 160), WHITE, 1.0, "mm", shadow=8)
    cards = sc.get("cards", []); ats = sc.get("c_at", [0.5 + 4 * i for i in range(len(cards))])
    y = 470
    for i, (who, lines, kind) in enumerate(cards):
        hgt = 110 + 62 * len(lines)
        if t >= ats[i]:
            b = ease(clamp((t - ats[i]) / 0.45)); col = (90, 200, 120) if kind == "pk" else (120, 170, 255)
            dx = 60 * (1 - b)
            rect_a(img, (80 + dx, y, W - 80 + dx, y + hgt), (8, 12, 20), 0.9 * b, 22, col, 4)
            text_a(img, (120 + dx, y + 55), who, fit_font("anton", 46, who, W - 260), col, b, "lm")
            for j, ln in enumerate(lines):
                text_a(img, (120 + dx, y + 120 + 62 * j), "• " + ln, fit_font("disp", 40, "• " + ln, W - 260, "Bold"), WHITE, b, "lm")
        y += hgt + 40
    sa = sc.get("stamp_at", 99)
    if t > sa:
        c = ease(clamp((t - sa) / 0.3)); s_ = 1.5 - 0.5 * c
        lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); f = F("anton", int(110 * s_)); st = sc.get("stamp", "UNCONFIRMED")
        ImageDraw.Draw(lay).text((W / 2, 0), "", font=f)
        tw = f.getlength(st); box = Image.new("RGBA", (int(tw + 80), int(150 * s_)), (0, 0, 0, 0)); bd = ImageDraw.Draw(box)
        bd.rounded_rectangle([4, 4, box.width - 4, box.height - 4], 18, outline=(235, 60, 55, int(255 * c)), width=10)
        bd.text((box.width / 2, box.height / 2), st, font=f, fill=(235, 60, 55, int(255 * c)), anchor="mm")
        box = box.rotate(8, expand=True, resample=Image.BICUBIC); img.alpha_composite(box, (int(W / 2 - box.width / 2), int(1230 - box.height / 2)))
    text_a(img, (W / 2, 1440), sc.get("src", ""), fit_font("mono", 20, sc.get("src", ""), W - 120), (190, 195, 200), 0.85, "mm")
    chrome(img, tg)

def sc_fz_gap(img, sc, t, D, tg, k):
    rect_a(img, (60, 220, W - 60, 400), (5, 8, 10), 0.8, 22)
    text_a(img, (W / 2, 270), typed(sc.get("kicker", ""), prog(t, 0.1, 0.8)), fit_font("mono", 28, sc.get("kicker", ""), W - 160), T["accent"], 0.95, "mm")
    text_a(img, (W / 2, 345), sc.get("title", ""), fit_font("anton", 72, sc.get("title", ""), W - 160), WHITE, 1.0, "mm", shadow=8)
    y0, y1 = sc.get("y0", 2000), sc.get("y1", 2027); xL, xR, ay = 110, W - 110, 1060
    X = lambda yr: xL + (yr - y0) / (y1 - y0) * (xR - xL)
    g = ease(clamp(t / 0.8))
    rect_a(img, (xL, ay - 4, xL + (xR - xL) * g, ay + 4), (200, 200, 210), 0.9, 3)
    for yr in range(y0, y1 + 1, 5):
        text_a(img, (X(yr), ay + 45), str(yr), F("mono", 24), (170, 175, 185), g, "mm")
    ia, pa, ga = sc.get("i_at", 99), sc.get("p_at", 99), sc.get("g_at", 99)
    SAF, PKG = (255, 153, 51), (60, 190, 110)
    def pin(yr, col, lab, sub, at, up):
        if t < at: return
        b = ease(clamp((t - at) / 0.45)); x = X(yr)
        glow_dot(img, x, ay, 18, col, b)
        yy = ay - 170 if up else ay + 170
        rect_a(img, (x - 3, min(ay, yy), x + 3, max(ay, yy)), col, b, 2)
        text_a(img, (x, yy - (45 if up else -45)), str(yr), F("anton", 78), col, b, "mm", shadow=8)
        text_a(img, (min(max(x, 230), W - 230), yy - (125 if up else -125)), lab, fit_font("anton", 44, lab, 440), WHITE, b, "mm", shadow=6)
        text_a(img, (min(max(x, 230), W - 230), yy - (170 if up else -175)), sub, fit_font("mono", 22, sub, 440), (200, 205, 210), b, "mm")
    pin(sc.get("i_yr", 2003), SAF, sc.get("i_lab", "INDIA · ASTRA"), sc.get("i_sub", ""), ia, True)
    pin(sc.get("p_yr", 2026), PKG, sc.get("p_lab", "PAKISTAN · FA'AZ"), sc.get("p_sub", ""), pa, False)
    if t > ga:
        c = ease(clamp((t - ga) / 0.4)); xa, xb = X(sc.get("i_yr", 2003)), X(sc.get("p_yr", 2026)); yb = ay - 40
        rect_a(img, (xa, yb - 3, xa + (xb - xa) * c, yb + 3), T["accent"], 1.0, 2)
        s_ = 1.4 - 0.4 * c
        text_a(img, (W / 2, 520), sc.get("gap", "23 YEARS"), F("anton", int(150 * s_)), T["accent"], c, "mm", shadow=14)
        text_a(img, (W / 2, 620), sc.get("gap_lbl", ""), fit_font("anton", 44, sc.get("gap_lbl", ""), W - 200), WHITE, c, "mm", shadow=6)
    text_a(img, (W / 2, 1440), sc.get("src", ""), fit_font("mono", 20, sc.get("src", ""), W - 120), (190, 195, 200), 0.85, "mm")
    chrome(img, tg)

R.SCENE_FN.update({"fz_claim": sc_fz_claim, "fz_gap": sc_fz_gap})

# ---------------------------------------------------------------- reel 050: India's all-female UN police unit, Liberia (lb_*)
UN_BLUE = (90, 170, 255); LB_SAF = (255, 160, 60)

def _lb_person(d, x, y, s, col):
    d.ellipse([x - 9 * s, y - 30 * s, x + 9 * s, y - 12 * s], fill=col)
    d.rounded_rectangle([x - 13 * s, y - 9 * s, x + 13 * s, y + 24 * s], int(8 * s), fill=col)

def _lb_grid(img, n, cols, x0, y0, dx, dy, s, colf, t=1.0):
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    for i in range(n):
        r, c = divmod(i, cols); col = colf(i)
        if col is None: continue
        _lb_person(d, x0 + c * dx, y0 + r * dy, s, col)
    img.alpha_composite(lay)

def _lb_head(img, t, sc, y0=220, y1=420):
    rect_a(img, (60, y0, W - 60, y1), (5, 8, 14), 0.82, 22)
    text_a(img, (W / 2, y0 + 52), typed(sc.get("kicker", ""), prog(t, 0.1, 0.8)), fit_font("mono", 28, sc.get("kicker", ""), W - 160), UN_BLUE, 0.95, "mm")
    text_a(img, (W / 2, y0 + 132), sc.get("title", ""), fit_font("anton", 76, sc.get("title", ""), W - 160), WHITE, 1.0, "mm", shadow=8)

def sc_lb_hook(img, sc, t, D, tg, k):
    if sc.get("bg"): cine_bg(img, sc, t, D, k, dark=sc.get("dark", 0.5)); credit(img, sc["bg"], clamp(t / 0.6))
    else:
        if "lbg" not in _CG:
            yy, xx = np.mgrid[0:H // 4, 0:W // 4]; r = np.sqrt((xx - W / 8) ** 2 + (yy - 250) ** 2) / 300.0
            f = np.clip(1 - r, 0, 1)[..., None]; a = (np.array([6, 14, 30]) + f * np.array([20, 60, 110])).astype(np.uint8)
            _CG["lbg"] = Image.fromarray(np.dstack([a, np.full(a.shape[:2], 255, np.uint8)])).resize((W, H), Image.BILINEAR)
        img.alpha_composite(_CG["lbg"])
        n = 103; cols = 12
        _lb_grid(img, n, cols, 150, 760 + 10 * math.sin(t * 2), 71, 72, 1.15, lambda i: UN_BLUE + (int(255 * clamp((t * 160 - i) / 10 + 0.3)),))
    rect_a(img, (60, 210, W - 60, 620), (5, 8, 14), 0.8, 24)
    text_a(img, (W / 2, 290), sc.get("top", ""), fit_font("anton", 64, sc.get("top", ""), W - 180), UN_BLUE, 1.0, "mm", shadow=8)
    s_ = 1.0 + 0.03 * math.sin(t * 4)
    text_a(img, (W / 2, 420), sc.get("big", ""), fit_font("anton", int(118 * s_), sc.get("big", ""), W - 150), WHITE, 1.0, "mm", shadow=12)
    qa = sc.get("q_at", 99)
    if t > qa:
        c = ease(clamp((t - qa) / 0.4))
        text_a(img, (W / 2, 545), sc.get("q", ""), fit_font("anton", 70, sc.get("q", ""), W - 180), T["accent"], c, "mm", shadow=8)
    chrome(img, tg)

def sc_lb_route(img, sc, t, D, tg, k):
    V = mn_view(sc.get("clon", 33.0), sc.get("clat", 12.0), sc.get("span", 100.0)); P, kk = V
    key = ("lbmap", sc.get("clon", 33.0))
    if key not in _CG:
        polys = _cg_polys(); lay = Image.new("RGBA", (W, H), (6, 12, 22, 255)); d = ImageDraw.Draw(lay)
        for i in range(0, W, 60): d.line([(i, 0), (i, H)], fill=(14, 24, 38, 255), width=1)
        for j in range(0, H, 60): d.line([(0, j), (W, j)], fill=(14, 24, 38, 255), width=1)
        for a3, g in polys.items():
            if a3 in ("IND", "LBR"): continue
            _mn_draw_geom(d, g, P, fill=(24, 34, 48, 255), outline=(52, 70, 92, 255), width=2)
        _mn_draw_geom(d, polys["IND"], P, fill=(70, 48, 20, 255), outline=LB_SAF + (255,), width=4)
        _CG[key] = lay
    img.alpha_composite(_CG[key])
    lbr = _cg_polys().get("LBR")
    la = sc.get("lbr_at", 0.5)
    if lbr is not None and t > la:
        c = ease(clamp((t - la) / 0.5)); lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); dd = ImageDraw.Draw(lay)
        _mn_draw_geom(dd, lbr, P, fill=UN_BLUE + (int((120 + 60 * math.sin(t * 3)) * c),), outline=(170, 215, 255, int(255 * c)), width=4)
        img.alpha_composite(lay)
        x, y = P(-9.4, 6.4); rr = 50 + 12 * math.sin(t * 4)
        ImageDraw.Draw(img).ellipse([x - rr, y - rr, x + rr, y + rr], outline=UN_BLUE + (int(200 * c),), width=5)
        _mn_label(img, (x + 70, y + 20), "LIBERIA", (190, 225, 255), c, 52, "lm")
    ra = sc.get("route_at", 99)
    if t > ra:
        _mn_label(img, P(79.0, 22.0), "INDIA", (255, 200, 130), 1.0, 52)
        f = ease_io(clamp((t - ra) / sc.get("route_dur", 3.0)))
        a_, b_ = P(77.2, 28.6), P(-10.8, 6.3); m_ = ((a_[0] + b_[0]) / 2, min(a_[1], b_[1]) - 330)
        pts = []
        for j in range(61):
            u = j / 60 * f; pts.append(((1 - u) ** 2 * a_[0] + 2 * (1 - u) * u * m_[0] + u * u * b_[0], (1 - u) ** 2 * a_[1] + 2 * (1 - u) * u * m_[1] + u * u * b_[1]))
        d = ImageDraw.Draw(img); d.line(pts, fill=LB_SAF + (255,), width=7)
        glow_dot(img, pts[-1][0], pts[-1][1], 14, WHITE, 1.0); glow_dot(img, a_[0], a_[1], 10, LB_SAF, 1.0)
    text_a(img, (W / 2, 250), sc.get("top", ""), fit_font("anton", 70, sc.get("top", ""), W - 120), WHITE, 1.0, "mm", shadow=10)
    text_a(img, (W / 2, 330), sc.get("sub", ""), fit_font("mono", 28, sc.get("sub", ""), W - 140), UN_BLUE, 0.95, "mm", shadow=6)
    _cg_cards(img, t, sc.get("cards", []), sc.get("c_at", [99] * 3), y0=1130, step=150, col=UN_BLUE)
    text_a(img, (W / 2, 1450), sc.get("src", ""), fit_font("mono", 20, sc.get("src", ""), W - 120), (170, 180, 195), 0.85, "mm")
    chrome(img, tg)

def sc_lb_unit(img, sc, t, D, tg, k):
    if sc.get("bg"): cine_bg(img, sc, t, D, k, dark=sc.get("dark", 0.62)); credit(img, sc["bg"], clamp(t / 0.6))
    _lb_head(img, t, sc)
    nw, nm = sc.get("women", 103), sc.get("men", 22); wa, ma = sc.get("w_at", 0.5), sc.get("m_at", 99)
    def colf(i):
        if i < nw:
            a = clamp((t - wa) * 40 - i * 0.4) if t > wa else 0
            return UN_BLUE + (int(255 * clamp(a)),) if a > 0 else None
        a = clamp((t - ma) * 30 - (i - nw) * 0.6) if t > ma else 0
        return (150, 155, 165, int(255 * clamp(a))) if a > 0 else None
    _lb_grid(img, nw + nm, 13, 115, 545, 70, 60, 1.0, colf)
    if t > wa + 1.0:
        c = ease(clamp((t - wa - 1.0) / 0.4))
        text_a(img, (W / 2 - 230, 1205), f"{int(min(nw, max(1, (t - wa) * 100))):d}", F("anton", 120), UN_BLUE, c, "mm", shadow=8)
        text_a(img, (W / 2 - 230, 1290), "WOMEN · OPERATIONS", F("anton", 36), WHITE, c, "mm")
    if t > ma + 0.6:
        c = ease(clamp((t - ma - 0.6) / 0.4))
        text_a(img, (W / 2 + 250, 1205), str(nm), F("anton", 120), (190, 195, 205), c, "mm", shadow=8)
        text_a(img, (W / 2 + 250, 1290), "MEN · LOGISTICS", F("anton", 36), WHITE, c, "mm")
    ya = sc.get("y_at", 99)
    if t > ya:
        c = ease(clamp((t - ya) / 0.35))
        rect_a(img, (150, 1330, W - 150, 1420), (8, 30, 60), 0.92 * c, 20, UN_BLUE, 3)
        text_a(img, (W / 2, 1375), sc.get("years", ""), fit_font("anton", 54, sc.get("years", ""), W - 360), WHITE, c, "mm")
    text_a(img, (W / 2, 1452), sc.get("src", ""), fit_font("mono", 20, sc.get("src", ""), W - 120), (170, 180, 195), 0.85, "mm")
    chrome(img, tg)

def sc_lb_count(img, sc, t, D, tg, k):
    if sc.get("bg"): cine_bg(img, sc, t, D, k, dark=sc.get("dark", 0.7)); credit(img, sc["bg"], clamp(t / 0.6))
    _lb_head(img, t, sc)
    v0, v1 = sc.get("v0", 6), sc.get("v1", 17); fa = sc.get("f_at", 99)
    g = ease_io(clamp((t - fa) / 2.2)) if t > fa else 0.0; v = v0 + (v1 - v0) * g
    nOn = int(round(v))
    def colf(i):
        if i < v0: return LB_SAF + (255,)
        if i < nOn: return UN_BLUE + (255,)
        return (60, 66, 80, 255)
    _lb_grid(img, 100, 10, 225, 520, 70, 64, 0.95, colf)
    text_a(img, (W / 2, 1210), f"{int(round(v))}%", F("anton", 170), UN_BLUE if g > 0 else LB_SAF, 1.0, "mm", shadow=14)
    lbl = sc.get("l1", "2016") if g > 0.5 else sc.get("l0", "BEFORE 2007")
    text_a(img, (W / 2, 1325), lbl, F("anton", 50), WHITE, 1.0, "mm", shadow=6)
    text_a(img, (W / 2, 1400), sc.get("note", ""), fit_font("mono", 24, sc.get("note", ""), W - 160), (200, 210, 225), 0.9, "mm")
    text_a(img, (W / 2, 1452), sc.get("src", ""), fit_font("mono", 20, sc.get("src", ""), W - 120), (170, 180, 195), 0.85, "mm")
    chrome(img, tg)

R.SCENE_FN.update({"lb_hook": sc_lb_hook, "lb_route": sc_lb_route, "lb_unit": sc_lb_unit, "lb_count": sc_lb_count})

# ---------------------------------------------------------------- reel 051: Pakistan IMF tranche vs debt (im_*)
IM_GRN = (80, 220, 140); IM_RED = (235, 70, 60)

def sc_im_hook(img, sc, t, D, tg, k):
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    for i in range(46):   # falling dollar notes
        ph = ((t * 0.18 + i * 0.137) % 1.0); x = (i * 197) % W + 40 * math.sin(t + i); y = -80 + ph * (H + 160)
        a = int(140 * (1 - abs(ph - 0.5) * 1.6)) if ph < 0.95 else 0
        if a <= 0: continue
        w_, h_ = 110, 52; ang = math.sin(t * 2 + i) * 0.6
        pts = [(-w_ / 2, -h_ / 2), (w_ / 2, -h_ / 2), (w_ / 2, h_ / 2), (-w_ / 2, h_ / 2)]
        pts = [(x + px * math.cos(ang) - py * math.sin(ang), y + px * math.sin(ang) + py * math.cos(ang)) for px, py in pts]
        d.polygon(pts, fill=(60, 150, 90, a), outline=(140, 230, 170, a))
    img.alpha_composite(lay)
    rect_a(img, (60, 230, W - 60, 470), (5, 10, 8), 0.82, 24)
    text_a(img, (W / 2, 300), sc.get("top", ""), fit_font("anton", 58, sc.get("top", ""), W - 180), (170, 230, 190), 1.0, "mm", shadow=8)
    text_a(img, (W / 2, 400), sc.get("sub", ""), fit_font("anton", 66, sc.get("sub", ""), W - 180), WHITE, 1.0, "mm", shadow=8)
    s_ = 1.0 + 0.025 * math.sin(t * 4)
    text_a(img, (W / 2, 800), sc.get("big", "$1.2 BILLION"), fit_font("anton", int(190 * s_), sc.get("big", ""), W - 100), IM_GRN, 1.0, "mm", shadow=18)
    qa = sc.get("q_at", 99)
    if t > qa:
        c = ease(clamp((t - qa) / 0.35)); sc_ = 1.3 - 0.3 * c
        rect_a(img, (110, 1010, W - 110, 1190), (60, 10, 10), 0.92 * c, 28, IM_RED, 5)
        text_a(img, (W / 2, 1100), sc.get("q", ""), fit_font("anton", int(96 * sc_), sc.get("q", ""), W - 280), WHITE, c, "mm", shadow=8)
    text_a(img, (W / 2, 1440), sc.get("src", ""), fit_font("mono", 20, sc.get("src", ""), W - 120), (180, 190, 185), 0.85, "mm")
    chrome(img, tg)

def sc_im_month(img, sc, t, D, tg, k):
    rect_a(img, (60, 220, W - 60, 420), (5, 8, 10), 0.8, 22)
    text_a(img, (W / 2, 275), typed(sc.get("kicker", ""), prog(t, 0.1, 0.8)), fit_font("mono", 28, sc.get("kicker", ""), W - 160), T["accent"], 0.95, "mm")
    text_a(img, (W / 2, 355), sc.get("title", ""), fit_font("anton", 74, sc.get("title", ""), W - 160), WHITE, 1.0, "mm", shadow=8)
    months = ["JUL", "AUG", "SEP", "OCT", "NOV", "DEC", "JAN", "FEB", "MAR", "APR", "MAY", "JUN"]
    ya = sc.get("y_at", 0.5); ia = sc.get("i_at", 99)
    bw, bh, gx, gy, x0, y0 = 220, 150, 25, 25, 115, 520
    for j, m in enumerate(months):
        r, c_ = divmod(j, 4); x = x0 + c_ * (bw + gx); y = y0 + r * (bh + gy)
        a = ease(clamp((t - ya - j * 0.08) / 0.3))
        if a <= 0: continue
        hit_ = j == 0 and t > ia
        col = IM_GRN if hit_ else IM_RED
        rect_a(img, (x, y, x + bw, y + bh), (40, 12, 12) if not hit_ else (10, 50, 25), 0.9 * a, 18, col, 4)
        text_a(img, (x + bw / 2, y + 45), m, F("anton", 40), (230, 230, 230), a, "mm")
        text_a(img, (x + bw / 2, y + 105), "$1.2 B", F("anton", 46), col, a, "mm")
    if t > ya + 1.2:
        c = ease(clamp((t - ya - 1.2) / 0.4))
        text_a(img, (W / 2, 1100), sc.get("total", ""), fit_font("anton", 74, sc.get("total", ""), W - 140), IM_RED, c, "mm", shadow=8)
    if t > ia:
        c = ease(clamp((t - ia) / 0.4)); s_ = 1.3 - 0.3 * c
        rect_a(img, (110, 1175, W - 110, 1300), (10, 50, 25), 0.92 * c, 24, IM_GRN, 4)
        text_a(img, (W / 2, 1238), sc.get("eq", ""), fit_font("anton", int(70 * s_), sc.get("eq", ""), W - 260), WHITE, c, "mm", shadow=6)
        text_a(img, (W / 2, 1345), sc.get("note", ""), fit_font("mono", 24, sc.get("note", ""), W - 160), (210, 215, 220), c, "mm")
    text_a(img, (W / 2, 1440), sc.get("src", ""), fit_font("mono", 20, sc.get("src", ""), W - 120), (180, 190, 185), 0.85, "mm")
    chrome(img, tg)

R.SCENE_FN.update({"im_hook": sc_im_hook, "im_month": sc_im_month})

# ---------------------------------------------------------------- reel 052: Siachen 1984, the London order (sg_*)
SG_ICE = (170, 220, 255); SG_SAF = (255, 160, 60); SG_RED = (235, 70, 60)

def _sg_head(img, t, sc, y0=220, y1=420):
    rect_a(img, (60, y0, W - 60, y1), (4, 10, 18), 0.82, 22)
    text_a(img, (W / 2, y0 + 52), typed(sc.get("kicker", ""), prog(t, 0.1, 0.8)), fit_font("mono", 28, sc.get("kicker", ""), W - 160), SG_ICE, 0.95, "mm")
    text_a(img, (W / 2, y0 + 132), sc.get("title", ""), fit_font("anton", 76, sc.get("title", ""), W - 160), WHITE, 1.0, "mm", shadow=8)

def _sg_snow(img, t, n=70, a=150):
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    for i in range(n):
        ph = (t * (0.05 + (i % 7) * 0.012) + i * 0.173) % 1.0
        x = (i * 151 + 60 * math.sin(t * 0.8 + i)) % W; y = ph * H; r = 2 + (i % 4)
        d.ellipse([x - r, y - r, x + r, y + r], fill=(235, 245, 255, a))
    img.alpha_composite(lay)

def sc_sg_hook(img, sc, t, D, tg, k):
    if sc.get("bg"): cine_bg(img, sc, t, D, k, dark=sc.get("dark", 0.5)); credit(img, sc["bg"], clamp(t / 0.6))
    _sg_snow(img, t)
    rect_a(img, (60, 210, W - 60, 640), (4, 10, 18), 0.78, 24)
    text_a(img, (W / 2, 290), sc.get("top", ""), fit_font("anton", 62, sc.get("top", ""), W - 180), SG_ICE, 1.0, "mm", shadow=8)
    s_ = 1.0 + 0.03 * math.sin(t * 4)
    text_a(img, (W / 2, 420), sc.get("big", ""), fit_font("anton", int(130 * s_), sc.get("big", ""), W - 150), WHITE, 1.0, "mm", shadow=12)
    qa = sc.get("q_at", 99)
    if t > qa:
        c = ease(clamp((t - qa) / 0.4))
        text_a(img, (W / 2, 560), sc.get("q", ""), fit_font("anton", 66, sc.get("q", ""), W - 180), T["accent"], c, "mm", shadow=8)
    chrome(img, tg)

def sc_sg_map(img, sc, t, D, tg, k):
    clon, clat, span = sc.get("clon", 76.5), sc.get("clat", 33.0), sc.get("span", 16.0)
    z = 1.0 + 0.12 * ease_io(clamp(t / max(1.0, D)))
    P, kk = mn_view(clon, clat + 0.8 * (z - 1), span / z)
    polys = _mn_geo()[0]
    lay = Image.new("RGBA", (W, H), (6, 12, 22, 255)); d = ImageDraw.Draw(lay)
    for a3, g in polys.items():
        if a3 == "IND": continue
        col = (40, 32, 36, 255) if a3 in ("PAK", "CHN") else (24, 34, 48, 255)
        _mn_draw_geom(d, g, P, fill=col, outline=(70, 80, 100, 255), width=2)
    _mn_draw_geom(d, polys["IND"], P, fill=(60, 44, 22, 255), outline=SG_SAF + (255,), width=4)
    img.alpha_composite(lay)
    _mn_label(img, P(73.0, 30.6), "PAKISTAN", (200, 170, 170), 1.0, 46)
    _mn_label(img, P(81.5, 35.2), "CHINA", (200, 170, 170), 1.0, 46)
    _mn_label(img, P(77.4, 28.9), "INDIA", (255, 200, 130), 1.0, 52)
    sa = sc.get("s_at", 0.8)
    if t > sa:
        c = ease(clamp((t - sa) / 0.5)); x, y = P(76.95, 35.42)
        for j in range(3):
            rr = 20 + ((t * 40 + j * 30) % 90)
            ImageDraw.Draw(img).ellipse([x - rr, y - rr, x + rr, y + rr], outline=SG_ICE + (int(200 * c * (1 - rr / 110)),), width=4)
        glow_dot(img, x, y, 16, SG_ICE, c)
        rect_a(img, (x - 250, y - 175, x + 250, y - 70), (4, 10, 18), 0.88 * c, 18, SG_ICE, 3)
        text_a(img, (x, y - 140), sc.get("pin", "SIACHEN GLACIER"), F("anton", 46), WHITE, c, "mm")
        text_a(img, (x, y - 95), sc.get("pin_sub", ""), fit_font("mono", 22, sc.get("pin_sub", ""), 470), SG_ICE, c, "mm")
    _sg_snow(img, t, 40, 110)
    text_a(img, (W / 2, 250), sc.get("top", ""), fit_font("anton", 70, sc.get("top", ""), W - 120), WHITE, 1.0, "mm", shadow=10)
    text_a(img, (W / 2, 330), sc.get("sub", ""), fit_font("mono", 26, sc.get("sub", ""), W - 140), SG_ICE, 0.95, "mm", shadow=6)
    _mn_cards(img, t, sc.get("cards", []), sc.get("c_at", [99] * 3), y0=1310, step=150)
    text_a(img, (W / 2, 1450), sc.get("src", ""), fit_font("mono", 20, sc.get("src", ""), W - 120), (170, 180, 195), 0.85, "mm")
    chrome(img, tg)

def sc_sg_order(img, sc, t, D, tg, k):
    if sc.get("bg"): cine_bg(img, sc, t, D, k, dark=sc.get("dark", 0.72)); credit(img, sc["bg"], clamp(t / 0.6))
    _sg_head(img, t, sc)
    # a paper order slip that prints out line by line
    pa = sc.get("p_at", 0.4); g = ease(clamp((t - pa) / 0.6))
    x0, y0, x1 = 150, 480, W - 150; hh = int(620 * g)
    if hh > 10:
        rect_a(img, (x0, y0, x1, y0 + hh), (236, 230, 214), 0.97, 10)
        for yy in range(y0 + 70, y0 + hh, 46): rect_a(img, (x0 + 30, yy, x1 - 30, yy + 2), (200, 190, 170), 0.6, 1)
        lines = sc.get("lines", []); la = sc.get("l_at", [pa + 0.6 + 0.5 * i for i in range(len(lines))])
        text_a(img, (x0 + 40, y0 + 50), sc.get("slip", "ORDER"), F("mono", 30), (60, 50, 40), 1.0, "lm")
        for i, ln in enumerate(lines):
            if t < la[i] or y0 + 120 + 80 * i > y0 + hh - 30: continue
            c = clamp((t - la[i]) / 0.5)
            txt = ln[: max(1, int(len(ln) * c))]
            text_a(img, (x0 + 40, y0 + 130 + 80 * i), txt, fit_font("anton", 46, ln, x1 - x0 - 80), (30, 26, 22), 1.0, "lm")
    for key, col, yy, rot in (("stamp1", SG_RED, 1040, -7), ("stamp2", (30, 140, 80), 1240, 5)):
        at_ = sc.get(key + "_at", 99); stx = sc.get(key, "")
        if not stx or t < at_: continue
        c = ease(clamp((t - at_) / 0.3)); s_ = 1.5 - 0.5 * c; f = F("anton", int(64 * s_))
        tw = f.getlength(stx); box = Image.new("RGBA", (int(tw + 70), int(110 * s_)), (0, 0, 0, 0)); bd = ImageDraw.Draw(box)
        bd.rounded_rectangle([4, 4, box.width - 4, box.height - 4], 16, outline=col + (int(255 * c),), width=8, fill=(255, 255, 255, int(60 * c)))
        bd.text((box.width / 2, box.height / 2), stx, font=f, fill=col + (int(255 * c),), anchor="mm")
        box = box.rotate(rot, expand=True, resample=Image.BICUBIC); img.alpha_composite(box, (int(W / 2 - box.width / 2), int(yy - box.height / 2)))
    text_a(img, (W / 2, 1450), sc.get("src", ""), fit_font("mono", 20, sc.get("src", ""), W - 120), (170, 180, 195), 0.85, "mm")
    chrome(img, tg)

def sc_sg_race(img, sc, t, D, tg, k):
    _sg_snow(img, t, 40, 90)
    _sg_head(img, t, sc)
    def page(cx, day, top, lab, col, at_, cross=False):
        if t < at_: return
        c = ease(clamp((t - at_) / 0.45)); y = 820 - 40 * (1 - c)
        rect_a(img, (cx - 190, y - 230, cx + 190, y + 230), (245, 245, 245), c, 22)
        rect_a(img, (cx - 190, y - 230, cx + 190, y - 140), col, c, 22)
        text_a(img, (cx, y - 185), top, F("anton", 54), WHITE, c, "mm")
        text_a(img, (cx, y + 10), str(day), F("anton", 230), (30, 30, 36), c, "mm")
        text_a(img, (cx, y + 175), lab, fit_font("anton", 38, lab, 350), col, c, "mm")
        if cross and t > sc.get("x_at", 99):
            cc = ease(clamp((t - sc["x_at"]) / 0.3)); dd = ImageDraw.Draw(img)
            dd.line([(cx - 170, y - 210), (cx - 170 + 340 * cc, y - 210 + 420 * cc)], fill=SG_RED + (255,), width=16)
    page(300, 13, "APRIL 1984", sc.get("i_lab", "INDIA MOVES"), (230, 120, 30), sc.get("i_at", 99))
    page(W - 300, 17, "APRIL 1984", sc.get("p_lab", "PAKISTAN'S PLAN"), (60, 120, 80), sc.get("p_at", 99), cross=True)
    ga = sc.get("g_at", 99)
    if t > ga:
        c = ease(clamp((t - ga) / 0.4)); s_ = 1.35 - 0.35 * c
        text_a(img, (W / 2, 1140), sc.get("gap", "4 DAYS EARLIER"), F("anton", int(110 * s_)), T["accent"], c, "mm", shadow=12)
    ba = sc.get("b_at", 99)
    if t > ba:
        c = ease(clamp((t - ba) / 0.35))
        rect_a(img, (170, 1235, W - 170, 1330), (50, 30, 6), 0.92 * c, 20, SG_SAF, 3)
        text_a(img, (W / 2, 1283), sc.get("tag", ""), fit_font("anton", 50, sc.get("tag", ""), W - 380), WHITE, c, "mm")
    text_a(img, (W / 2, 1450), sc.get("src", ""), fit_font("mono", 20, sc.get("src", ""), W - 120), (170, 180, 195), 0.85, "mm")
    chrome(img, tg)

def sc_sg_alt(img, sc, t, D, tg, k):
    if sc.get("bg"): cine_bg(img, sc, t, D, k, dark=sc.get("dark", 0.55)); credit(img, sc["bg"], clamp(t / 0.6))
    _sg_snow(img, t, 60, 140)
    _sg_head(img, t, sc)
    aa = sc.get("a_at", 0.4); g = ease_io(clamp((t - aa) / sc.get("a_dur", 4.0)))
    alt = int(sc.get("alt0", 3000) + (sc.get("alt1", 5450) - sc.get("alt0", 3000)) * g)
    x0, y0, y1 = 150, 520, 1260
    rect_a(img, (x0 - 14, y0, x0 + 14, y1), (30, 40, 60), 0.9, 12)
    fy = y1 - (y1 - y0) * (alt - 3000) / 2600
    rect_a(img, (x0 - 14, fy, x0 + 14, y1), SG_ICE, 1.0, 12)
    for m in range(3000, 5601, 500):
        yy = y1 - (y1 - y0) * (m - 3000) / 2600
        text_a(img, (x0 + 40, yy), f"{m:,} m", F("mono", 22), (200, 215, 230), 0.9, "lm")
    text_a(img, (W / 2 + 120, 760), f"{alt:,} m", F("anton", 150), WHITE, 1.0, "mm", shadow=14)
    text_a(img, (W / 2 + 120, 870), sc.get("alt_lbl", ""), fit_font("anton", 44, sc.get("alt_lbl", ""), 640), SG_ICE, 1.0, "mm", shadow=6)
    # helicopter shuttling
    ph = (t * 0.45) % 1.0; hx = 330 + 600 * (0.5 - 0.5 * math.cos(ph * 2 * math.pi)); hy = 1080 - 90 * math.sin(ph * math.pi)
    d = ImageDraw.Draw(img); fl = 1 if math.cos(ph * 2 * math.pi) > 0 else -1
    d.ellipse([hx - 46, hy - 20, hx + 46, hy + 22], fill=(220, 225, 230, 255)); d.line([(hx - 40 * fl, hy), (hx - 110 * fl, hy - 8)], fill=(220, 225, 230, 255), width=9)
    rw = 120 * abs(math.sin(t * 30)); d.line([(hx - rw, hy - 34), (hx + rw, hy - 34)], fill=(240, 240, 240, 255), width=5)
    d.line([(hx, hy - 20), (hx, hy - 34)], fill=(200, 200, 200, 255), width=5)
    ma = sc.get("m_at", 99)
    if t > ma:
        c = ease(clamp((t - ma) / 0.4)); s_ = 1.35 - 0.35 * c
        rect_a(img, (150, 1270, W - 150, 1390), (40, 26, 4), 0.92 * c, 22, T["accent"], 4)
        text_a(img, (W / 2, 1330), sc.get("name", ""), fit_font("anton", int(70 * s_), sc.get("name", ""), W - 360), T["accent"], c, "mm", shadow=6)
    text_a(img, (W / 2, 1450), sc.get("src", ""), fit_font("mono", 20, sc.get("src", ""), W - 120), (170, 180, 195), 0.85, "mm")
    chrome(img, tg)

def sc_sg_years(img, sc, t, D, tg, k):
    if sc.get("bg"): cine_bg(img, sc, t, D, k, dark=sc.get("dark", 0.65)); credit(img, sc["bg"], clamp(t / 0.6))
    _sg_snow(img, t, 50, 120)
    _sg_head(img, t, sc)
    fa = sc.get("f_at", 0.4); g = ease_io(clamp((t - fa) / 2.4)); yr = int(1984 + (sc.get("y1", 2026) - 1984) * g)
    text_a(img, (W / 2, 700), str(yr), F("anton", 230), WHITE, 1.0, "mm", shadow=14)
    text_a(img, (W / 2, 840), "SINCE 13 APRIL 1984", F("anton", 46), SG_ICE, 1.0, "mm", shadow=6)
    ea = sc.get("e_at", 99)
    if t > ea:
        c = ease(clamp((t - ea) / 0.4)); s_ = 1.3 - 0.3 * c
        rect_a(img, (130, 950, W - 130, 1110), (40, 26, 4), 0.92 * c, 26, T["accent"], 5)
        text_a(img, (W / 2, 1030), sc.get("big", ""), fit_font("anton", int(84 * s_), sc.get("big", ""), W - 320), T["accent"], c, "mm", shadow=8)
        text_a(img, (W / 2, 1175), sc.get("big_lbl", ""), fit_font("anton", 44, sc.get("big_lbl", ""), W - 200), WHITE, c, "mm", shadow=6)
    chips = sc.get("chips", []); cats = sc.get("ch_at", [99] * len(chips))
    for j, ch in enumerate(chips):
        if t < cats[j]: continue
        c = ease(clamp((t - cats[j]) / 0.35)); y = 1250 + j * 0
        f_ = F("anton", 34); w_ = 300
        xs = [W / 2 - 320, W / 2, W / 2 + 320][j] if len(chips) == 3 else W / 2
        rect_a(img, (xs - w_ / 2, 1235 - 10 * (1 - c), xs + w_ / 2, 1305 - 10 * (1 - c)), (6, 24, 44), 0.92 * c, 18, SG_ICE, 3)
        text_a(img, (xs, 1270 - 10 * (1 - c)), ch, f_, WHITE, c, "mm")
    text_a(img, (W / 2, 1450), sc.get("src", ""), fit_font("mono", 20, sc.get("src", ""), W - 120), (170, 180, 195), 0.85, "mm")
    chrome(img, tg)

R.SCENE_FN.update({"sg_hook": sc_sg_hook, "sg_map": sc_sg_map, "sg_order": sc_sg_order, "sg_race": sc_sg_race, "sg_alt": sc_sg_alt, "sg_years": sc_sg_years})

# ---------------------------------------------------------------- reel 053: Turkey's S-400 vs India's S-400 (s4_*)
S4_RED = (235, 70, 60); S4_SAF = (255, 160, 60); S4_GRN = (90, 220, 140)

def _s4_launcher(d, x, y, s, col, tilt):
    # truck + 4 canisters raised at 'tilt' (0..1)
    d.rounded_rectangle([x - 260 * s, y - 40 * s, x + 260 * s, y + 30 * s], int(10 * s), fill=col)
    d.rounded_rectangle([x + 170 * s, y - 120 * s, x + 280 * s, y - 35 * s], int(12 * s), fill=col)
    for k in range(5):
        cx = x - 200 * s + k * 100 * s; r = 34 * s
        d.ellipse([cx - r, y + 10 * s, cx + r, y + 10 * s + 2 * r], fill=(20, 22, 26, 255))
    a = math.radians(8 + 70 * tilt); px, py = x - 180 * s, y - 45 * s
    for j in range(4):
        off = (j - 1.5) * 34 * s; L = 380 * s; w = 30 * s
        bx, by = px + off * 0.2, py - abs(off) * 0.05
        ex, ey = bx + L * math.cos(a), by - L * math.sin(a)
        nx, ny = -math.sin(a) * w / 2, -math.cos(a) * w / 2
        d.polygon([(bx + nx, by + ny + off * 0.3), (ex + nx, ey + ny + off * 0.3), (ex - nx, ey - ny + off * 0.3), (bx - nx, by - ny + off * 0.3)], fill=col)

def sc_s4_hook(img, sc, t, D, tg, k):
    if sc.get("bg"): cine_bg(img, sc, t, D, k, dark=sc.get("dark", 0.55)); credit(img, sc["bg"], clamp(t / 0.6))
    else:
        lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
        _s4_launcher(d, W / 2, 1180, 1.25, (70, 80, 60, 255), 0.5 + 0.5 * ease(clamp(t / 2.5)))
        img.alpha_composite(lay)
    rect_a(img, (60, 210, W - 60, 640), (6, 8, 12), 0.8, 24)
    text_a(img, (W / 2, 290), sc.get("top", ""), fit_font("anton", 60, sc.get("top", ""), W - 180), (255, 150, 140), 1.0, "mm", shadow=8)
    s_ = 1.0 + 0.03 * math.sin(t * 4)
    text_a(img, (W / 2, 420), sc.get("big", ""), fit_font("anton", int(124 * s_), sc.get("big", ""), W - 150), WHITE, 1.0, "mm", shadow=12)
    qa = sc.get("q_at", 99)
    if t > qa:
        c = ease(clamp((t - qa) / 0.35)); s2 = 1.3 - 0.3 * c
        text_a(img, (W / 2, 560), sc.get("q", ""), fit_font("anton", int(74 * s2), sc.get("q", ""), W - 180), T["accent"], c, "mm", shadow=8)
    chrome(img, tg)

def _s4_jet(d, x, y, s, col):
    d.polygon([(x + 60 * s, y), (x - 50 * s, y - 10 * s), (x - 50 * s, y + 10 * s)], fill=col)
    d.polygon([(x + 5 * s, y), (x - 25 * s, y - 45 * s), (x - 35 * s, y - 45 * s), (x - 20 * s, y)], fill=col)
    d.polygon([(x + 5 * s, y), (x - 25 * s, y + 45 * s), (x - 35 * s, y + 45 * s), (x - 20 * s, y)], fill=col)
    d.polygon([(x - 40 * s, y), (x - 58 * s, y - 20 * s), (x - 62 * s, y - 20 * s), (x - 55 * s, y)], fill=col)

def sc_s4_kills(img, sc, t, D, tg, k):
    if sc.get("bg"): cine_bg(img, sc, t, D, k, dark=sc.get("dark", 0.75)); credit(img, sc["bg"], clamp(t / 0.6))
    rect_a(img, (60, 220, W - 60, 420), (5, 8, 10), 0.8, 22)
    text_a(img, (W / 2, 275), typed(sc.get("kicker", ""), prog(t, 0.1, 0.8)), fit_font("mono", 28, sc.get("kicker", ""), W - 160), T["accent"], 0.95, "mm")
    text_a(img, (W / 2, 355), sc.get("title", ""), fit_font("anton", 74, sc.get("title", ""), W - 160), WHITE, 1.0, "mm", shadow=8)
    # radar rings centred low-left, sweep
    cx, cy = 200, 1240
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    for r in (250, 500, 750):
        d.arc([cx - r, cy - r, cx + r, cy + r], -90, 0, fill=(90, 220, 140, 110), width=3)
    ang = -90 + ((t * 60) % 90)
    d.line([(cx, cy), (cx + 800 * math.cos(math.radians(ang)), cy + 800 * math.sin(math.radians(ang)))], fill=(90, 220, 140, 170), width=4)
    img.alpha_composite(lay)
    text_a(img, (cx + 760, cy - 40), sc.get("range", "≈300 KM"), F("anton", 40), S4_GRN, 0.9, "mm")
    ja = sc.get("j_at", [99] * 5); ba = sc.get("b_at", 99)
    pos = [(430, 560), (620, 640), (820, 560), (520, 800), (760, 820)]
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    for i, (x, y) in enumerate(pos):
        if t < ja[i]: continue
        c = ease(clamp((t - ja[i]) / 0.3))
        _s4_jet(d, x, y, 1.1, (230, 235, 240, int(255 * c)))
        if t > ja[i] + 0.35:
            cc = clamp((t - ja[i] - 0.35) / 0.25); dd = ImageDraw.Draw(lay)
            dd.line([(x - 55, y - 55), (x + 55, y + 55)], fill=S4_RED + (int(255 * cc),), width=12)
            dd.line([(x - 55, y + 55), (x + 55, y - 55)], fill=S4_RED + (int(255 * cc),), width=12)
    if t > ba:
        c = ease(clamp((t - ba) / 0.3)); x, y = 880, 1020
        d.ellipse([x - 120, y - 22, x + 120, y + 22], fill=(230, 235, 240, int(255 * c)))
        d.polygon([(x - 10, y), (x - 60, y - 110), (x - 85, y - 110), (x - 55, y)], fill=(230, 235, 240, int(255 * c)))
        d.polygon([(x - 10, y), (x - 60, y + 110), (x - 85, y + 110), (x - 55, y)], fill=(230, 235, 240, int(255 * c)))
        d.ellipse([x - 60, y - 48, x + 20, y - 30], fill=(200, 205, 210, int(255 * c)))
        if t > ba + 0.4:
            cc = clamp((t - ba - 0.4) / 0.25)
            d.line([(x - 90, y - 90), (x + 90, y + 90)], fill=S4_RED + (int(255 * cc),), width=14); d.line([(x - 90, y + 90), (x + 90, y - 90)], fill=S4_RED + (int(255 * cc),), width=14)
    img.alpha_composite(lay)
    ca = sc.get("c_at", 99)
    if t > ca:
        c = ease(clamp((t - ca) / 0.35))
        rect_a(img, (110, 1300, W - 110, 1400), (40, 26, 4), 0.92 * c, 20, T["accent"], 3)
        text_a(img, (W / 2, 1350), sc.get("count", ""), fit_font("anton", 52, sc.get("count", ""), W - 280), WHITE, c, "mm")
    text_a(img, (W / 2, 1440), sc.get("src", ""), fit_font("mono", 20, sc.get("src", ""), W - 120), (180, 190, 185), 0.85, "mm")
    chrome(img, tg)

R.SCENE_FN.update({"s4_hook": sc_s4_hook, "s4_kills": sc_s4_kills})


if __name__ == "__main__":
    R.main()
