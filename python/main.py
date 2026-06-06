"""Pygame battle simulator — main application."""
import sys
import math
import random
import pygame
import pygame.gfxdraw
from engine import compute_state, get_total_duration, SimState
from battles import ALL_BATTLES, Battle

# ─── layout ─────────────────────────────────────────────────────────────────
WIN_W, WIN_H = 1280, 780
MAP_W  = 880
SIDEBAR_W = WIN_W - MAP_W
CTRL_H = 110
MAP_H  = WIN_H - CTRL_H              # 670

# ─── colours ────────────────────────────────────────────────────────────────
BG       = (13,  15,  20)
BG2      = (19,  22,  30)
BG3      = (26,  30,  42)
GOLD     = (200, 168, 72)
GOLD_DIM = (140, 118, 50)
TEXT     = (232, 224, 208)
TEXT_DIM = (160, 155, 140)
TEXT_MID = (198, 190, 174)
RED      = (200, 60,  60)
GREEN    = (80,  180, 80)
PANEL_BG = (22,  26,  36)
CTRL_BG  = (16,  19,  26)
BORDER   = (50,  55,  70)

LOGICAL_W, LOGICAL_H = 1000, 700
SPEEDS = [0.25, 0.5, 1.0, 2.0, 5.0, 10.0]


# ─── coordinate helpers ──────────────────────────────────────────────────────
def map_scale(mr: pygame.Rect) -> float:
    return min(mr.width / LOGICAL_W, mr.height / LOGICAL_H)


def to_screen(lx, ly, mr: pygame.Rect):
    s = map_scale(mr)
    ox = mr.x + (mr.width  - LOGICAL_W * s) / 2
    oy = mr.y + (mr.height - LOGICAL_H * s) / 2
    return int(ox + lx * s), int(oy + ly * s)


# ─── seeded dot offsets ──────────────────────────────────────────────────────
_dot_cache: dict[str, list] = {}


def _mulberry32(seed: int):
    def rng():
        nonlocal seed
        seed = (seed + 0x6D2B79F5) & 0xFFFFFFFF
        z = seed
        z = ((z ^ (z >> 15)) * (z | 1)) & 0xFFFFFFFF
        z ^= z + ((z ^ (z >> 7)) * (z | 61)) & 0xFFFFFFFF
        z  = (z ^ (z >> 14)) & 0xFFFFFFFF
        return z / 0xFFFFFFFF
    return rng


def get_dot_offsets(unit_id: str, num_dots: int) -> list:
    key = f"{unit_id}-{num_dots}"
    if key in _dot_cache:
        return _dot_cache[key]
    rng = _mulberry32(sum(ord(c) for c in unit_id) * 9301 + 49297)
    r_max = math.sqrt(num_dots) * 5
    pts, attempts = [], 0
    while len(pts) < num_dots and attempts < num_dots * 20:
        attempts += 1
        angle = rng() * 2 * math.pi
        r = r_max * math.sqrt(rng())
        pts.append((r * math.cos(angle), r * math.sin(angle)))
    pts.sort(key=lambda p: p[0]**2 + p[1]**2)
    _dot_cache[key] = pts
    return pts


# ─── small helpers ───────────────────────────────────────────────────────────
def lerp_color(a, b, t):
    return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))


def draw_text(surf, text, font, color, x, y, anchor="topleft"):
    img = font.render(text, True, color)
    r = img.get_rect()
    setattr(r, anchor, (x, y))
    surf.blit(img, r)


def format_num(n):
    if n >= 1_000_000: return f"{n/1_000_000:.1f}M"
    if n >= 1_000:     return f"{n/1_000:.1f}K"
    return str(n)


# ─── terrain type classification ─────────────────────────────────────────────
def _terrain_type(fid: str) -> str:
    f = fid.lower()
    if any(k in f for k in ("sea", "river", "volga", "don-bend", "marsh", "lake")):
        return "water"
    if any(k in f for k in ("mountain", "hill", "ridge", "kurgan", "top", "caldbec")):
        return "elevation"
    if any(k in f for k in ("forest", "wood", "soignes", "andresweald")):
        return "forest"
    if any(k in f for k in ("road", "rail", "path", "anopaea", "brussels", "emmitsburg")):
        return "road"
    if any(k in f for k in ("farm", "factory", "town", "center", "hougoumont",
                             "sainte", "alliance", "wall", "building", "gettysburg")):
        return "structure"
    return "plain"


def _poly_bbox(pts):
    """Return (bx, by, bw, bh) bounding box of a point list."""
    xs = [p[0] for p in pts]
    ys = [p[1] for p in pts]
    bx, by = min(xs), min(ys)
    return bx, by, max(xs) - bx + 1, max(ys) - by + 1


def _clipped_effect(pts, bx, by, bw, bh, draw_fn) -> pygame.Surface:
    """
    Creates a surface of size bw×bh, draws draw_fn(pattern_surf) on it,
    then masks it to the polygon so only pixels inside the polygon are visible.
    Returns the finished SRCALPHA surface.
    """
    local = [(int(p[0] - bx), int(p[1] - by)) for p in pts]
    mask = pygame.Surface((int(bw), int(bh)), pygame.SRCALPHA)
    pygame.gfxdraw.filled_polygon(mask, local, (255, 255, 255, 255))

    pattern = pygame.Surface((int(bw), int(bh)), pygame.SRCALPHA)
    draw_fn(pattern, int(bw), int(bh))

    # Multiply: pattern alpha zeroed wherever mask is transparent
    pattern.blit(mask, (0, 0), special_flags=pygame.BLEND_RGBA_MULT)
    return pattern


# ─── terrain visual effects (water shimmer, forest canopy, etc.) ──────────────
def _draw_terrain_effect(surf, pts, feat_id: str, fill_color: tuple):
    t = _terrain_type(feat_id)
    if t not in ("water", "forest", "elevation", "structure"):
        return
    bx, by, bw, bh = _poly_bbox(pts)
    if bw < 4 or bh < 4:
        return

    rng_seed = abs(hash(feat_id))

    if t == "water":
        def _waves(p, w, h):
            step = max(5, h // 10)
            for row in range(step // 2, h, step):
                wave_pts = []
                for col in range(0, w, 2):
                    wy = row + int(2.5 * math.sin((col + row * 0.4) / 11))
                    wy = max(0, min(h - 1, wy))
                    wave_pts.append((col, wy))
                if len(wave_pts) >= 2:
                    pygame.draw.lines(p, (190, 225, 255, 65), False, wave_pts, 1)
        result = _clipped_effect(pts, bx, by, bw, bh, _waves)
        surf.blit(result, (int(bx), int(by)))

    elif t == "forest":
        def _trees(p, w, h):
            r = random.Random(rng_seed)
            spacing = 13
            for row in range(spacing // 2, h, spacing):
                for col in range(spacing // 2, w, spacing):
                    jx = r.randint(-4, 4)
                    jy = r.randint(-4, 4)
                    cx_, cy_ = col + jx, row + jy
                    if 0 <= cx_ < w and 0 <= cy_ < h:
                        pygame.gfxdraw.filled_circle(p, cx_, cy_, 4, (25, 70, 15, 75))
        result = _clipped_effect(pts, bx, by, bw, bh, _trees)
        surf.blit(result, (int(bx), int(by)))

    elif t == "elevation":
        def _hachures(p, w, h):
            r = random.Random(rng_seed)
            spacing = 10
            for row in range(0, h, spacing):
                for col in range(0, w, spacing):
                    jx = r.randint(-3, 3)
                    jy = r.randint(-3, 3)
                    sx_, sy_ = col + jx, row + jy
                    if 0 <= sx_ < w - 3 and 0 <= sy_ < h - 4:
                        pygame.draw.line(p, (60, 45, 25, 70),
                                         (sx_, sy_), (sx_ + 3, sy_ + 4), 1)
        result = _clipped_effect(pts, bx, by, bw, bh, _hachures)
        surf.blit(result, (int(bx), int(by)))

    elif t == "structure":
        def _hatch(p, w, h):
            spacing = 7
            c = (70, 60, 40, 55)
            for row in range(0, h, spacing):
                pygame.draw.line(p, c, (0, row), (w, row), 1)
            for col in range(0, w, spacing):
                pygame.draw.line(p, c, (col, 0), (col, h), 1)
        result = _clipped_effect(pts, bx, by, bw, bh, _hatch)
        surf.blit(result, (int(bx), int(by)))


# ─── terrain label with background pill ──────────────────────────────────────
def _map_label(surf, text: str, font, x: int, y: int):
    img = font.render(text, True, (18, 14, 8))
    r = img.get_rect(center=(x, y))
    pad = 3
    bg = pygame.Surface((r.width + pad * 2, r.height + pad * 2), pygame.SRCALPHA)
    bg.fill((252, 245, 220, 175))
    surf.blit(bg, (r.x - pad, r.y - pad))
    surf.blit(img, r)


# ─── terrain surface (built once per battle) ─────────────────────────────────
_terrain_cache: dict[str, pygame.Surface] = {}


def _get_terrain_surf(battle: Battle, map_rect: pygame.Rect, fonts) -> pygame.Surface:
    key = f"{battle.id}-{map_rect.width}-{map_rect.height}"
    if key in _terrain_cache:
        return _terrain_cache[key]

    # Work in map-local coords (0,0 origin)
    local = pygame.Rect(0, 0, map_rect.width, map_rect.height)
    s_scale = map_scale(local)

    def lts(lx, ly):
        s = s_scale
        ox = (local.width  - LOGICAL_W * s) / 2
        oy = (local.height - LOGICAL_H * s) / 2
        return int(ox + lx * s), int(oy + ly * s)

    ts = pygame.Surface((map_rect.width, map_rect.height))
    ts.fill(battle.bg_color)

    # Very faint grid
    grid_col = tuple(max(0, c - 18) for c in battle.bg_color)
    for gx in range(0, LOGICAL_W + 1, 100):
        sx, _ = lts(gx, 0)
        pygame.draw.line(ts, grid_col, (sx, 0), (sx, local.height), 1)
    for gy in range(0, LOGICAL_H + 1, 100):
        _, sy = lts(0, gy)
        pygame.draw.line(ts, grid_col, (0, sy), (local.width, sy), 1)

    for feat in battle.terrain:
        raw = feat.points
        if len(raw) < 2:
            continue
        pts = [lts(p[0], p[1]) for p in raw]

        if feat.closed and len(pts) >= 3:
            if feat.fill_color:
                pygame.gfxdraw.filled_polygon(ts, pts, feat.fill_color)
                _draw_terrain_effect(ts, pts, feat.id, feat.fill_color)
            # Outline
            if feat.stroke_color:
                lw = max(1, int(feat.line_width * s_scale))
                pygame.draw.polygon(ts, feat.stroke_color, pts, lw)
                pygame.gfxdraw.aapolygon(ts, pts, feat.stroke_color)
            elif feat.fill_color:
                edge = tuple(max(0, c - 28) for c in feat.fill_color[:3])
                pygame.draw.polygon(ts, edge, pts, 1)
                pygame.gfxdraw.aapolygon(ts, pts, edge)
        else:
            if feat.stroke_color:
                lw = max(1, int(feat.line_width * s_scale))
                t_type = _terrain_type(feat.id)
                if t_type == "road" and lw >= 2:
                    # Double-line road: dark border then lighter fill
                    darker = tuple(max(0, c - 30) for c in feat.stroke_color[:3])
                    pygame.draw.lines(ts, darker, False, pts, lw + 2)
                    lighter = tuple(min(255, c + 50) for c in feat.stroke_color[:3])
                    pygame.draw.lines(ts, lighter, False, pts, max(1, lw - 1))
                elif t_type == "road":
                    pygame.draw.lines(ts, feat.stroke_color, False, pts, lw)
                    # Dashed center for paths
                    for i in range(len(pts) - 1):
                        x0, y0 = pts[i]
                        x1, y1 = pts[i + 1]
                        dx, dy = x1 - x0, y1 - y0
                        length = math.hypot(dx, dy)
                        if length == 0:
                            continue
                        steps = max(1, int(length / 8))
                        for k in range(0, steps, 2):
                            t0 = k / steps
                            t1 = min(1.0, (k + 1) / steps)
                            px0 = int(x0 + dx * t0)
                            py0 = int(y0 + dy * t0)
                            px1 = int(x0 + dx * t1)
                            py1 = int(y0 + dy * t1)
                            light = tuple(min(255, c + 80) for c in feat.stroke_color[:3])
                            pygame.draw.line(ts, light, (px0, py0), (px1, py1), 1)
                else:
                    pygame.draw.lines(ts, feat.stroke_color, False, pts, lw)

        if feat.label and feat.label_x is not None:
            lx_s, ly_s = lts(feat.label_x, feat.label_y)
            _map_label(ts, feat.label, fonts["tiny"], lx_s, ly_s)

    # Subtle vignette — darken edges slightly
    vig = pygame.Surface((map_rect.width, map_rect.height), pygame.SRCALPHA)
    depth = 32
    for i in range(depth):
        alpha = int(90 * ((depth - i) / depth) ** 1.8)
        pygame.draw.rect(vig, (0, 0, 0, alpha),
                         (i, i, map_rect.width - 2 * i, map_rect.height - 2 * i), 1)
    ts.blit(vig, (0, 0))

    _terrain_cache[key] = ts
    return ts


# ─── compass rose ────────────────────────────────────────────────────────────
def draw_compass(surf, cx: int, cy: int, size: int, fonts):
    # South half (light)
    pygame.draw.polygon(surf, (215, 208, 190),
                        [(cx - 4, cy), (cx + 4, cy), (cx, cy + size // 2)])
    # North half (dark)
    pygame.draw.polygon(surf, (38, 32, 24),
                        [(cx - 4, cy), (cx + 4, cy), (cx, cy - size)])
    # Horizontal arms
    pygame.draw.line(surf, (80, 72, 58),
                     (cx - size // 2, cy), (cx + size // 2, cy), 1)
    # Centre dot
    pygame.gfxdraw.filled_circle(surf, cx, cy, 3, (100, 90, 70))
    # N label
    draw_text(surf, "N", fonts["tiny"], (38, 32, 24),
              cx, cy - size - 11, "midtop")


# ─── decorative map border ────────────────────────────────────────────────────
def draw_map_frame(surf, mr: pygame.Rect):
    # Outer thick border
    pygame.draw.rect(surf, (72, 62, 45), mr, 3)
    # Tick marks
    tick, step = 4, 60
    col = (72, 62, 45)
    for tx in range(mr.x + step, mr.right, step):
        pygame.draw.line(surf, col, (tx, mr.y),       (tx, mr.y + tick))
        pygame.draw.line(surf, col, (tx, mr.bottom - tick), (tx, mr.bottom))
    for ty in range(mr.y + step, mr.bottom, step):
        pygame.draw.line(surf, col, (mr.x,       ty), (mr.x + tick,       ty))
        pygame.draw.line(surf, col, (mr.right - tick, ty), (mr.right, ty))


# ─── legend with background ───────────────────────────────────────────────────
def draw_legend(surf, battle: Battle, mr: pygame.Rect, fonts):
    lines = [(s.color, s.name) for s in battle.sides]
    pad = 6
    w = max(fonts["tiny"].size(n)[0] for _, n in lines) + 26
    h = len(lines) * 20 + pad * 2
    bg = pygame.Surface((w, h), pygame.SRCALPHA)
    bg.fill((12, 14, 20, 190))
    sx, sy = mr.x + 8, mr.y + 28
    surf.blit(bg, (sx, sy))
    for i, (col, name) in enumerate(lines):
        cy_  = sy + pad + i * 20 + 7
        pygame.gfxdraw.filled_circle(surf, sx + 8, cy_, 5, col)
        pygame.gfxdraw.aacircle(surf, sx + 8, cy_, 5, col)
        draw_text(surf, name, fonts["tiny"], TEXT, sx + 18, cy_ - 6)


# ─── dot rendering ───────────────────────────────────────────────────────────
def draw_dots(surf, battle: Battle, state: SimState, mr: pygame.Rect):
    s = map_scale(mr)
    dot_r = max(2, min(5, round(2.8 * s)))

    side_colors = {side.id: (side.color, side.dead_color) for side in battle.sides}

    dead_pass, alive_pass = [], []
    for us in state.units:
        total_dots = round(us.total_troops / battle.troops_per_dot)
        if total_dots == 0:
            continue
        alive_dots = round(us.alive_troops / battle.troops_per_dot)
        dead_count = total_dots - alive_dots
        offsets = get_dot_offsets(us.unit_id, total_dots)
        cx, cy = to_screen(us.x, us.y, mr)
        col, dead_col = side_colors.get(us.side_id, ((200, 200, 200), (80, 80, 80)))
        entry = (cx, cy, offsets, alive_dots, total_dots, col, dead_col, dead_count)
        dead_pass.append(entry)
        alive_pass.append(entry)

    # Dead dots first
    for cx, cy, offsets, alive_dots, total_dots, col, dead_col, dead_count in dead_pass:
        for i in range(min(dead_count, len(offsets))):
            idx = total_dots - 1 - i
            if idx < 0 or idx >= len(offsets):
                continue
            ox, oy = offsets[idx]
            px, py = int(cx + ox * s), int(cy + oy * s)
            pygame.gfxdraw.filled_circle(surf, px, py, dot_r, dead_col)
            # X in a dark colour that doesn't need alpha
            xc = tuple(max(0, c - 40) for c in dead_col[:3])
            pygame.draw.line(surf, xc, (px - dot_r, py - dot_r), (px + dot_r, py + dot_r), 1)
            pygame.draw.line(surf, xc, (px + dot_r, py - dot_r), (px - dot_r, py + dot_r), 1)

    # Alive dots on top
    for cx, cy, offsets, alive_dots, total_dots, col, dead_col, dead_count in alive_pass:
        for i in range(min(alive_dots, len(offsets))):
            ox, oy = offsets[i]
            px, py = int(cx + ox * s), int(cy + oy * s)
            pygame.gfxdraw.filled_circle(surf, px, py, dot_r, col)
            pygame.gfxdraw.aacircle(surf, px, py, dot_r, col)


# ─── floating annotations ────────────────────────────────────────────────────
def draw_annotations(surf, state: SimState, mr: pygame.Rect, fonts):
    for ann in state.annotations:
        alpha = int(ann.opacity * 230)
        if alpha <= 0:
            continue
        sx, sy = to_screen(ann.x, ann.y, mr)
        shd = fonts["ann"].render(ann.text, True, (0, 0, 0))
        shd.set_alpha(alpha // 2)
        img = fonts["ann"].render(ann.text, True, (255, 232, 80))
        img.set_alpha(alpha)
        r = img.get_rect(center=(sx, sy))
        surf.blit(shd, r.move(1, 1))
        surf.blit(img, r)


# ─── dot scale note ──────────────────────────────────────────────────────────
def draw_dot_scale(surf, battle: Battle, mr: pygame.Rect, fonts):
    text = f"1 dot = {format_num(battle.troops_per_dot)} troops"
    img = fonts["tiny"].render(text, True, (18, 14, 8))
    bg = pygame.Surface((img.get_width() + 8, img.get_height() + 4), pygame.SRCALPHA)
    bg.fill((252, 245, 220, 175))
    bx, by = mr.x + 8, mr.bottom - 22
    surf.blit(bg, (bx, by))
    surf.blit(img, (bx + 4, by + 2))


# ─── sidebar ─────────────────────────────────────────────────────────────────
def draw_sidebar(surf, battle: Battle, state: SimState, fonts, sr: pygame.Rect):
    surf.fill(PANEL_BG, sr)
    pygame.draw.line(surf, BORDER, sr.topleft, sr.bottomleft, 1)

    x, y = sr.x + 14, sr.y + 12

    cur = battle.phases[state.phase_index]
    draw_text(surf, f"Phase {state.phase_index+1}/{len(battle.phases)}", fonts["small"], GOLD, x, y)
    y += 22
    # Phase name, wrapped to fit
    name_w = sr.width - 28
    name_words = cur.name.split()
    nlines, nline = [], ""
    for w in name_words:
        t = (nline + " " + w).strip()
        if fonts["med_bold"].size(t)[0] <= name_w:
            nline = t
        else:
            if nline: nlines.append(nline)
            nline = w
    if nline: nlines.append(nline)
    for ln in nlines:
        draw_text(surf, ln, fonts["med_bold"], TEXT, x, y)
        y += 20
    draw_text(surf, cur.time_label, fonts["small"], TEXT_DIM, x, y)
    y += 22

    pygame.draw.line(surf, BORDER, (x, y), (sr.right - 14, y)); y += 10

    # Description wrapped
    line_w = sr.width - 28
    lines_out, line = [], ""
    for w in cur.description.split():
        t = (line + " " + w).strip()
        if fonts["tiny"].size(t)[0] <= line_w:
            line = t
        else:
            if line: lines_out.append(line)
            line = w
    if line: lines_out.append(line)

    for ln in lines_out[:9]:
        if y + 15 > sr.y + 235:
            break
        draw_text(surf, ln, fonts["tiny"], TEXT_MID, x, y)
        y += 14
    y += 8

    pygame.draw.line(surf, BORDER, (x, y), (sr.right - 14, y)); y += 10

    # Per-side stats
    for side in battle.sides:
        sc = side.color
        draw_text(surf, side.name, fonts["small_bold"], sc, x, y)
        y += 18
        total_a = sum(u.alive_troops for u in state.units if u.side_id == side.id)
        total_t = sum(u.total_troops for u in state.units if u.side_id == side.id)
        pct = total_a / total_t if total_t else 0

        bar_w, bar_h = sr.width - 28, 10
        pygame.draw.rect(surf, BG3, pygame.Rect(x, y, bar_w, bar_h), border_radius=4)
        if pct > 0:
            pygame.draw.rect(surf, sc, pygame.Rect(x, y, int(bar_w * pct), bar_h), border_radius=4)
        y += bar_h + 4

        draw_text(surf, f"  Alive: {format_num(total_a)}  |  Lost: {format_num(total_t - total_a)}",
                  fonts["tiny"], TEXT_DIM, x, y)
        y += 16

        for us in state.units:
            if us.side_id != side.id:
                continue
            pu = us.alive_troops / us.total_troops if us.total_troops else 0
            col = lerp_color(RED, GREEN, pu)
            draw_text(surf, f"  {us.name}", fonts["tiny"], TEXT_DIM, x, y)
            draw_text(surf, format_num(us.alive_troops), fonts["tiny"], col,
                      sr.right - 14, y, "topright")
            y += 14
        y += 6

    pygame.draw.line(surf, BORDER, (x, y), (sr.right - 14, y)); y += 8

    draw_text(surf, "Sources:", fonts["tiny"], GOLD_DIM, x, y); y += 14
    max_w = sr.width - 28
    for src in battle.sources:
        name = src["name"]
        while fonts["tiny"].size("• " + name)[0] > max_w and len(name) > 10:
            name = name[:-4] + "…"
        draw_text(surf, "• " + name, fonts["tiny"], TEXT_DIM, x, y)
        y += 14


# ─── controls bar ────────────────────────────────────────────────────────────
def draw_controls(surf, battle: Battle, elapsed_ms: float, total_ms: float,
                  playing: bool, speed: float, fonts, cr: pygame.Rect, hovered_phase: int):
    surf.fill(CTRL_BG, cr)
    pygame.draw.line(surf, BORDER, cr.topleft, cr.topright, 1)

    row1_y = cr.y + 12
    btn_w, btn_h, gap = 48, 32, 6
    bx = cr.x + 14

    reset_rect = pygame.Rect(bx, row1_y, btn_w, btn_h)
    pygame.draw.rect(surf, BG3, reset_rect, border_radius=4)
    draw_text(surf, "⏮", fonts["icon"], TEXT, reset_rect.centerx, reset_rect.centery, "center")
    bx += btn_w + gap

    pp_rect = pygame.Rect(bx, row1_y, btn_w + 10, btn_h)
    pygame.draw.rect(surf, GOLD if playing else BG3, pp_rect, border_radius=4)
    draw_text(surf, "⏸" if playing else "▶", fonts["icon"], BG if playing else TEXT,
              pp_rect.centerx, pp_rect.centery, "center")
    bx += btn_w + 10 + gap

    prev_rect = pygame.Rect(bx, row1_y, btn_w, btn_h)
    pygame.draw.rect(surf, BG3, prev_rect, border_radius=4)
    draw_text(surf, "‹", fonts["med_bold"], TEXT, prev_rect.centerx, prev_rect.centery, "center")
    bx += btn_w + gap

    next_rect = pygame.Rect(bx, row1_y, btn_w, btn_h)
    pygame.draw.rect(surf, BG3, next_rect, border_radius=4)
    draw_text(surf, "›", fonts["med_bold"], TEXT, next_rect.centerx, next_rect.centery, "center")
    bx += btn_w + gap * 3

    speed_rects = []
    for sp in SPEEDS:
        label = f"{sp:g}×"
        sw = fonts["small"].size(label)[0] + 16
        sr2 = pygame.Rect(bx, row1_y, sw, btn_h)
        active = abs(sp - speed) < 0.01
        pygame.draw.rect(surf, GOLD if active else BG3, sr2, border_radius=4)
        draw_text(surf, label, fonts["small"], BG if active else TEXT_DIM,
                  sr2.centerx, sr2.centery, "center")
        speed_rects.append((sr2, sp))
        bx += sw + gap

    elapsed_s, total_s = elapsed_ms / 1000, total_ms / 1000
    draw_text(surf, f"{elapsed_s:.1f}s / {total_s:.1f}s", fonts["small"], TEXT_DIM,
              cr.right - 14, row1_y + btn_h // 2, "midright")

    # Timeline
    row2_y = cr.y + 58
    tl_x, tl_w, tl_h = cr.x + 14, cr.width - 28, 14
    tl_rect = pygame.Rect(tl_x, row2_y, tl_w, tl_h)
    pygame.draw.rect(surf, BG3, tl_rect, border_radius=6)
    progress = elapsed_ms / total_ms if total_ms > 0 else 0
    fill_w = int(tl_w * progress)
    if fill_w > 0:
        pygame.draw.rect(surf, GOLD, pygame.Rect(tl_x, row2_y, fill_w, tl_h), border_radius=6)

    acc = 0
    phase_tick_rects = []
    for i, ph in enumerate(battle.phases):
        acc += ph.duration_ms
        tx = tl_x + int(tl_w * acc / total_ms)
        if i < len(battle.phases) - 1:
            pygame.draw.line(surf, BORDER, (tx, row2_y), (tx, row2_y + tl_h), 2)
        phase_tick_rects.append((pygame.Rect(tx - 8, row2_y - 6, 16, tl_h + 12), i, ph))

    pygame.draw.circle(surf, GOLD, (tl_x + fill_w, row2_y + tl_h // 2), 7)

    if hovered_phase >= 0:
        ph = battle.phases[hovered_phase]
        tip_img = fonts["tiny"].render(f"Phase {hovered_phase+1}: {ph.name}", True, TEXT)
        tp_x = min(tl_x + fill_w, cr.right - tip_img.get_width() - 10)
        tip_bg = pygame.Rect(tp_x - 4, row2_y - 26, tip_img.get_width() + 8, 20)
        pygame.draw.rect(surf, BG3, tip_bg, border_radius=3)
        surf.blit(tip_img, (tp_x, row2_y - 24))

    out = battle.outcome
    max_ow = cr.width - 28
    while fonts["tiny"].size(out)[0] > max_ow and len(out) > 20:
        out = out[:out.rfind(" ")] + "…"
    draw_text(surf, out, fonts["tiny"], TEXT_DIM, cr.x + 14, cr.y + 82)

    return reset_rect, pp_rect, prev_rect, next_rect, speed_rects, tl_rect, phase_tick_rects


# ─── battle selection screen ──────────────────────────────────────────────────
def draw_battle_select(surf, fonts, selected: int, hover: int):
    surf.fill(BG)
    draw_text(surf, "BATTLE SIMULATOR", fonts["title"], GOLD, WIN_W // 2, 60, "midtop")
    draw_text(surf, "Select a battle to simulate", fonts["med"], TEXT_DIM, WIN_W // 2, 112, "midtop")

    card_h, card_w = 80, 640
    rects = []
    for i, b in enumerate(ALL_BATTLES):
        rx = (WIN_W - card_w) // 2
        ry = 155 + i * (card_h + 12)
        r = pygame.Rect(rx, ry, card_w, card_h)
        bg = GOLD_DIM if i == hover else (BG3 if i == selected else BG2)
        pygame.draw.rect(surf, bg, r, border_radius=8)
        pygame.draw.rect(surf, BORDER, r, 1, border_radius=8)
        draw_text(surf, b.name,     fonts["med_bold"], GOLD if i == selected else TEXT, rx + 20, ry + 14)
        draw_text(surf, b.date,     fonts["small"],    TEXT_DIM, rx + 20, ry + 38)
        draw_text(surf, b.location, fonts["tiny"],     TEXT_DIM, rx + 20, ry + 56)
        rects.append(r)
    return rects


# ─── main ────────────────────────────────────────────────────────────────────
def main():
    pygame.init()
    surf = pygame.display.set_mode((WIN_W, WIN_H))
    pygame.display.set_caption("Battle Simulator")
    clock = pygame.time.Clock()

    def mf(size, bold=False):
        for name in ("Segoe UI", "Arial", "DejaVu Sans", None):
            try:
                return pygame.font.SysFont(name, size, bold=bold) if name \
                       else pygame.font.Font(None, size + 4)
            except Exception:
                continue
        return pygame.font.Font(None, size + 4)

    fonts = {
        "title":      mf(40, bold=True),
        "med_bold":   mf(16, bold=True),
        "med":        mf(16),
        "small_bold": mf(13, bold=True),
        "small":      mf(13),
        "tiny":       mf(11),
        "ann":        mf(13, bold=True),
        "icon":       mf(17),
    }

    state_sel   = "select"
    hover_idx   = -1
    sel_idx     = 0
    battle      = None
    sim_state   = None
    elapsed_ms  = 0.0
    total_ms    = 0.0
    playing     = False
    speed       = 1.0
    hov_phase   = -1

    map_rect     = pygame.Rect(0,     0,         MAP_W,    MAP_H)
    sidebar_rect = pygame.Rect(MAP_W, 0,         SIDEBAR_W, MAP_H)
    ctrl_rect    = pygame.Rect(0,     MAP_H,     WIN_W,    CTRL_H)

    # Placeholders so events don't crash before first draw
    _reset_rect  = pygame.Rect(0, 0, 0, 0)
    _pp_rect     = _reset_rect
    _prev_rect   = _reset_rect
    _next_rect   = _reset_rect
    _speed_rects = []
    _tl_rect     = _reset_rect
    _ptick_rects = []
    _sel_rects   = []

    def load_battle(idx: int):
        nonlocal battle, sim_state, elapsed_ms, total_ms, playing
        battle = ALL_BATTLES[idx]
        total_ms   = get_total_duration(battle)
        elapsed_ms = 0.0
        playing    = False
        sim_state  = compute_state(battle, 0.0)
        # Pre-build the terrain surface now (shows loading is instant)
        _get_terrain_surf(battle, map_rect, fonts)

    while True:
        dt_ms = clock.tick(60)

        # ── events ──────────────────────────────────────────────────────────
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit(); sys.exit()

            if state_sel == "select":
                if event.type == pygame.MOUSEMOTION:
                    hover_idx = next((i for i, r in enumerate(_sel_rects)
                                      if r.collidepoint(event.pos)), -1)
                if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                    for i, r in enumerate(_sel_rects):
                        if r.collidepoint(event.pos):
                            sel_idx = i
                            load_battle(i)
                            state_sel = "sim"
                            playing   = True
                if event.type == pygame.KEYDOWN and event.key == pygame.K_RETURN:
                    load_battle(sel_idx)
                    state_sel = "sim"
                    playing   = True

            elif state_sel == "sim":
                if event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_ESCAPE:
                        playing   = False
                        state_sel = "select"
                    if event.key == pygame.K_SPACE:
                        playing = not playing
                    if event.key == pygame.K_r:
                        elapsed_ms = 0.0; playing = False
                        sim_state  = compute_state(battle, 0.0)
                    if event.key in (pygame.K_RIGHT, pygame.K_l) and sim_state:
                        acc = sum(p.duration_ms for p in battle.phases[:sim_state.phase_index + 1])
                        elapsed_ms = min(float(acc), total_ms)
                        sim_state  = compute_state(battle, elapsed_ms)
                    if event.key in (pygame.K_LEFT, pygame.K_h) and sim_state:
                        pi  = max(0, sim_state.phase_index - 1)
                        acc = sum(p.duration_ms for p in battle.phases[:pi])
                        elapsed_ms = float(acc)
                        sim_state  = compute_state(battle, elapsed_ms)

                if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                    mx, my = event.pos
                    if _reset_rect.collidepoint(mx, my):
                        elapsed_ms = 0.0; playing = False
                        sim_state  = compute_state(battle, 0.0)
                    elif _pp_rect.collidepoint(mx, my):
                        playing = not playing
                    elif _prev_rect.collidepoint(mx, my) and sim_state:
                        pi  = max(0, sim_state.phase_index - 1)
                        acc = sum(p.duration_ms for p in battle.phases[:pi])
                        elapsed_ms = float(acc)
                        sim_state  = compute_state(battle, elapsed_ms)
                    elif _next_rect.collidepoint(mx, my) and sim_state:
                        acc = sum(p.duration_ms for p in battle.phases[:sim_state.phase_index + 1])
                        elapsed_ms = min(float(acc), total_ms)
                        sim_state  = compute_state(battle, elapsed_ms)
                    else:
                        for sr2, sp in _speed_rects:
                            if sr2.collidepoint(mx, my):
                                speed = sp
                        if _tl_rect.collidepoint(mx, my):
                            ratio      = (mx - _tl_rect.x) / _tl_rect.width
                            elapsed_ms = max(0.0, min(ratio * total_ms, total_ms))
                            sim_state  = compute_state(battle, elapsed_ms)

                if event.type == pygame.MOUSEMOTION:
                    mx, my = event.pos
                    hov_phase = next((pidx for tr, pidx, _ in _ptick_rects
                                      if tr.collidepoint(mx, my)), -1)

        # ── simulation tick ──────────────────────────────────────────────────
        if state_sel == "sim" and battle and playing:
            elapsed_ms = min(elapsed_ms + dt_ms * speed, total_ms)
            if elapsed_ms >= total_ms:
                playing = False
            sim_state = compute_state(battle, elapsed_ms)

        # ── drawing ──────────────────────────────────────────────────────────
        surf.fill(BG)

        if state_sel == "select":
            _sel_rects = draw_battle_select(surf, fonts, sel_idx, hover_idx)

        elif state_sel == "sim" and battle and sim_state:
            # 1 — terrain layer (cached)
            terrain_surf = _get_terrain_surf(battle, map_rect, fonts)
            surf.blit(terrain_surf, map_rect.topleft)

            # 2 — troops
            draw_dots(surf, battle, sim_state, map_rect)

            # 3 — floating annotation text
            draw_annotations(surf, sim_state, map_rect, fonts)

            # 4 — legend + scale
            draw_legend(surf, battle, map_rect, fonts)
            draw_dot_scale(surf, battle, map_rect, fonts)

            # 5 — compass (bottom-right of map)
            compass_cx = map_rect.right - 30
            compass_cy = map_rect.bottom - 38
            draw_compass(surf, compass_cx, compass_cy, 18, fonts)

            # 6 — decorative map frame (on top so it covers any overflow)
            draw_map_frame(surf, map_rect)

            # 7 — title bar at top of map
            title_text = f"{battle.name}  ·  {battle.date}"
            tw = fonts["small_bold"].size(title_text)[0]
            tpad = 5
            tbg = pygame.Surface((tw + tpad * 2, 20), pygame.SRCALPHA)
            tbg.fill((12, 14, 20, 200))
            surf.blit(tbg, (map_rect.centerx - tw // 2 - tpad, map_rect.y + 4))
            draw_text(surf, title_text, fonts["small_bold"], GOLD,
                      map_rect.centerx, map_rect.y + 6, "midtop")

            # 8 — ESC hint
            draw_text(surf, "ESC: back  SPACE: play/pause  ←/→: phase",
                      fonts["tiny"], TEXT_DIM, map_rect.x + 10, map_rect.bottom - 38)

            # 9 — sidebar + controls
            draw_sidebar(surf, battle, sim_state, fonts, sidebar_rect)
            (_reset_rect, _pp_rect, _prev_rect, _next_rect,
             _speed_rects, _tl_rect, _ptick_rects) = draw_controls(
                surf, battle, elapsed_ms, total_ms, playing, speed,
                fonts, ctrl_rect, hov_phase)

        pygame.display.flip()


if __name__ == "__main__":
    main()
