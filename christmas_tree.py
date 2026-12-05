
#!/usr/bin/env python3
#
# Copyright 2026 yotashuku
#
# SPDX-License-Identifier: Apache-2.0
#
# Licensed under the Apache License, Version 2.0 (the "License");
# you may not use this file except in compliance with the License.
# You may obtain a copy of the License at:
#
# https://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing, software
# distributed under the License is distributed on an "AS IS" BASIS,
# WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
# See the License for the specific language governing permissions and
# limitations under the License.

#!/usr/bin/env python3
"""Cinematic ASCII Christmas tree animation with fireworks (standard library only)."""

import math
import random
import shutil
import sys
import time

# -----------------------------------------------------------------------------
# ANSI / True Color
# -----------------------------------------------------------------------------
RESET = "\033[0m"
BOLD = "\033[1m"
DIM = "\033[2m"
HOME = "\033[H"
CLEAR_SCREEN = "\033[2J"
CLEAR_DOWN = "\033[J"
CLEAR_LINE = "\033[K"
HIDE_CURSOR = "\033[?25l"
SHOW_CURSOR = "\033[?25h"
ALT_SCREEN_ON = "\033[?1049h"
ALT_SCREEN_OFF = "\033[?1049l"


def rgb(r, g, b, bold=False):
    prefix = "1;" if bold else ""
    return f"\033[{prefix}38;2;{r};{g};{b}m"


GREEN_DARK = rgb(4, 65, 30)
GREEN_MID = rgb(8, 112, 43)
GREEN_BRIGHT = rgb(24, 166, 61)
GREEN_LIGHT = rgb(95, 220, 105, True)

GOLD = rgb(255, 205, 65, True)
GOLD_DIM = rgb(176, 125, 36)
RED = rgb(255, 70, 82, True)
BLUE = rgb(75, 160, 255, True)
CYAN = rgb(65, 225, 245, True)
MAGENTA = rgb(240, 100, 225, True)
WHITE = rgb(250, 252, 255, True)
BROWN = rgb(165, 105, 57, True)
SNOW_WHITE = rgb(240, 248, 255, True)
SNOW_BLUE = rgb(135, 175, 215)
SNOW_DIM = rgb(90, 125, 165)

# Firework palette
FW_RED = rgb(255, 50, 50, True)
FW_ORANGE = rgb(255, 165, 40, True)
FW_YELLOW = rgb(255, 230, 50, True)
FW_GREEN = rgb(50, 255, 100, True)
FW_BLUE = rgb(50, 120, 255, True)
FW_PURPLE = rgb(180, 80, 255, True)
FW_PINK = rgb(255, 100, 180, True)
FW_CYAN = rgb(80, 240, 255, True)
FW_WHITE = rgb(255, 255, 255, True)
FW_GOLD = rgb(255, 200, 80, True)
FW_DIM_RED = rgb(140, 30, 30)
FW_DIM_ORANGE = rgb(140, 85, 20)
FW_DIM_YELLOW = rgb(140, 125, 25)
FW_DIM_GREEN = rgb(25, 120, 50)
FW_DIM_BLUE = rgb(25, 60, 140)
FW_DIM_PURPLE = rgb(90, 40, 130)

FIREWORK_PALETTES = [
    (FW_RED, FW_ORANGE, FW_YELLOW, FW_DIM_RED),
    (FW_BLUE, FW_CYAN, FW_WHITE, FW_DIM_BLUE),
    (FW_GREEN, FW_YELLOW, FW_CYAN, FW_DIM_GREEN),
    (FW_PURPLE, FW_PINK, FW_WHITE, FW_DIM_PURPLE),
    (FW_GOLD, FW_YELLOW, FW_ORANGE, FW_DIM_ORANGE),
    (FW_CYAN, FW_BLUE, FW_WHITE, FW_DIM_BLUE),
    (FW_PINK, FW_RED, FW_YELLOW, FW_DIM_RED),
]

ORNAMENT_COLORS = [RED, GOLD, BLUE, CYAN, MAGENTA, WHITE]
BULB_COLORS = [
    rgb(255, 65, 75, True),
    rgb(255, 205, 55, True),
    rgb(65, 175, 255, True),
    rgb(245, 100, 225, True),
    rgb(105, 255, 155, True),
]
AURORA_COLORS = [
    rgb(45, 230, 155),
    rgb(55, 205, 220),
    rgb(105, 160, 255),
    rgb(185, 115, 245),
]

# Snow character sets
SNOW_CHARS_BG = [".", "·", ",", "'"]          # Background: subtle, small
SNOW_CHARS_FG = ["*", "❄", "✦", "❅", "+"]    # Foreground: prominent

# -----------------------------------------------------------------------------
# Animation settings
# -----------------------------------------------------------------------------
FRAME_DELAY = 0.065
ROTATION_SPEED = 0.010
AURORA_ENABLED = True
SHOOTING_STARS_ENABLED = True
SNOW_ENABLED = True
FIREWORKS_ENABLED = True

_rng = random.Random(2026)
_runtime_rng = random.Random()


# =============================================================================
# Firework system
# =============================================================================
class FireworkParticle:
    __slots__ = ("x", "y", "vx", "vy", "life", "max_life", "char", "color", "dim_color", "gravity")

    def __init__(self, x, y, vx, vy, life, char, color, dim_color, gravity=0.06):
        self.x = x
        self.y = y
        self.vx = vx
        self.vy = vy
        self.life = life
        self.max_life = life
        self.char = char
        self.color = color
        self.dim_color = dim_color
        self.gravity = gravity


class Firework:
    """A single firework: rocket phase → explosion → fading particles."""

    def __init__(self, width, canvas_height, rng):
        self.phase = "rocket"  # rocket | burst | particles | done
        # Launch from bottom area
        self.x = rng.uniform(width * 0.08, width * 0.92)
        self.y = float(canvas_height - 2)
        # Target altitude: upper 15-45% of screen
        self.target_y = rng.uniform(canvas_height * 0.08, canvas_height * 0.38)
        self.vy = -(rng.uniform(1.8, 3.2))
        self.vx = rng.uniform(-0.3, 0.3)
        self.trail = []  # rocket trail positions
        self.particles = []
        palette = rng.choice(FIREWORK_PALETTES)
        self.color_bright = palette[0]
        self.color_mid = palette[1]
        self.color_accent = palette[2]
        self.color_dim = palette[3]
        self.burst_timer = 0
        self.pattern = rng.choice(["sphere", "ring", "star", "double", "willow"])
        self.rng = rng
        self.width = width
        self.canvas_height = canvas_height

    def update(self, dt):
        if self.phase == "rocket":
            self._update_rocket(dt)
        elif self.phase == "burst":
            self.burst_timer += dt
            if self.burst_timer > 0.08:
                self._explode()
                self.phase = "particles"
        elif self.phase == "particles":
            self._update_particles(dt)

    def _update_rocket(self, dt):
        self.trail.append((self.x, self.y))
        if len(self.trail) > 6:
            self.trail.pop(0)
        self.x += self.vx * dt * 15
        self.y += self.vy * dt * 15
        self.vy *= 0.985
        if self.y <= self.target_y or self.vy > -0.4:
            self.phase = "burst"
            self.burst_timer = 0

    def _explode(self):
        rng = self.rng
        cx, cy = self.x, self.y

        if self.pattern == "sphere":
            count = rng.randint(28, 42)
            for i in range(count):
                angle = math.tau * i / count + rng.uniform(-0.1, 0.1)
                speed = rng.uniform(0.8, 2.6)
                vx = math.cos(angle) * speed
                vy = math.sin(angle) * speed * 0.55
                life = rng.uniform(0.9, 1.8)
                color = rng.choice([self.color_bright, self.color_mid, self.color_accent])
                char = rng.choice(["*", "o", ".", "+", "●"])
                self.particles.append(
                    FireworkParticle(cx, cy, vx, vy, life, char, color, self.color_dim)
                )

        elif self.pattern == "ring":
            count = rng.randint(24, 36)
            radius_speed = rng.uniform(1.6, 2.4)
            for i in range(count):
                angle = math.tau * i / count
                vx = math.cos(angle) * radius_speed
                vy = math.sin(angle) * radius_speed * 0.5
                life = rng.uniform(0.8, 1.4)
                color = rng.choice([self.color_bright, self.color_mid])
                self.particles.append(
                    FireworkParticle(cx, cy, vx, vy, life, "o", color, self.color_dim)
                )
            # Inner sparkles
            for _ in range(8):
                angle = rng.uniform(0, math.tau)
                speed = rng.uniform(0.3, 0.9)
                self.particles.append(
                    FireworkParticle(cx, cy, math.cos(angle) * speed,
                                     math.sin(angle) * speed * 0.5,
                                     rng.uniform(0.5, 1.0), "*",
                                     self.color_accent, self.color_dim)
                )

        elif self.pattern == "star":
            arms = rng.choice([5, 6])
            for arm in range(arms):
                base_angle = math.tau * arm / arms
                for j in range(6):
                    angle = base_angle + rng.uniform(-0.08, 0.08)
                    speed = 0.6 + j * 0.35
                    vx = math.cos(angle) * speed
                    vy = math.sin(angle) * speed * 0.5
                    life = rng.uniform(0.8, 1.6)
                    color = self.color_bright if j < 3 else self.color_mid
                    char = "*" if j < 2 else "."
                    self.particles.append(
                        FireworkParticle(cx, cy, vx, vy, life, char, color, self.color_dim)
                    )

        elif self.pattern == "double":
            # Two concentric rings
            for ring, (speed_base, cnt) in enumerate([(1.0, 18), (2.2, 26)]):
                color = self.color_bright if ring == 0 else self.color_mid
                for i in range(cnt):
                    angle = math.tau * i / cnt + ring * 0.15
                    speed = speed_base + rng.uniform(-0.2, 0.2)
                    vx = math.cos(angle) * speed
                    vy = math.sin(angle) * speed * 0.5
                    life = rng.uniform(0.7, 1.5)
                    self.particles.append(
                        FireworkParticle(cx, cy, vx, vy, life,
                                         "O" if ring == 0 else "o",
                                         color, self.color_dim)
                    )

        elif self.pattern == "willow":
            count = rng.randint(20, 32)
            for i in range(count):
                angle = math.tau * i / count + rng.uniform(-0.15, 0.15)
                speed = rng.uniform(0.6, 2.0)
                vx = math.cos(angle) * speed
                vy = math.sin(angle) * speed * 0.5
                life = rng.uniform(1.4, 2.5)
                color = rng.choice([self.color_bright, self.color_accent])
                self.particles.append(
                    FireworkParticle(cx, cy, vx, vy, life, ".", color, self.color_dim, gravity=0.12)
                )

        self.trail.clear()

    def _update_particles(self, dt):
        alive = []
        for p in self.particles:
            p.life -= dt
            if p.life <= 0:
                continue
            p.x += p.vx * dt * 12
            p.y += p.vy * dt * 12
            p.vy += p.gravity * dt * 12
            p.vx *= 0.97
            alive.append(p)
        self.particles = alive
        if not alive:
            self.phase = "done"

    def draw(self, put):
        if self.phase == "rocket":
            px, py = int(self.x), int(self.y)
            put(px, py, 60000, "▲", FW_WHITE)
            for i, (tx, ty) in enumerate(reversed(self.trail)):
                fade = max(0.0, 1.0 - i / 6)
                if fade > 0.5:
                    put(int(tx), int(ty), 59999, "|", FW_YELLOW)
                elif fade > 0.2:
                    put(int(tx), int(ty), 59998, ":", FW_DIM_ORANGE)
        elif self.phase == "burst":
            px, py = int(self.x), int(self.y)
            put(px, py, 65000, "✦", FW_WHITE)
            for dx in (-1, 0, 1):
                for dy in (-1, 0, 1):
                    if dx != 0 or dy != 0:
                        put(px + dx, py + dy, 64999, "*", self.color_bright, True)
        elif self.phase == "particles":
            for p in self.particles:
                px, py = int(p.x), int(p.y)
                t = p.life / p.max_life
                if t > 0.6:
                    color = p.color
                    char = p.char
                elif t > 0.3:
                    color = p.color
                    char = "." if p.char in ("*", "o", "O", "●", "+") else p.char
                else:
                    color = p.dim_color
                    char = "."
                depth = 55000 + t * 1000
                put(px, py, depth, char, color)


class FireworkManager:
    """Manages multiple concurrent fireworks."""

    def __init__(self):
        self.fireworks = []
        self.last_launch = 0
        self.next_interval = 1.5

    def update(self, now, dt, width, canvas_height):
        # Launch new fireworks periodically
        if now - self.last_launch > self.next_interval:
            count = _runtime_rng.choice([1, 1, 1, 2, 2, 3])  # Occasionally launch multiples
            for _ in range(count):
                fw = Firework(width, canvas_height, _runtime_rng)
                self.fireworks.append(fw)
            self.last_launch = now
            self.next_interval = _runtime_rng.uniform(1.8, 4.5)

        # Update all fireworks
        for fw in self.fireworks:
            fw.update(dt)

        # Remove completed fireworks
        self.fireworks = [fw for fw in self.fireworks if fw.phase != "done"]

    def draw(self, put):
        for fw in self.fireworks:
            fw.draw(put)


# =============================================================================
# Tree geometry
# =============================================================================
def build_tree_geometry(tree_height, max_radius):
    """Create a stable 3D point cloud once; reuse it for every frame."""
    points = []
    geometry_rng = random.Random(2026 + tree_height)

    for level in range(tree_height):
        t = level / max(1, tree_height - 1)
        radius = 0.65 + max_radius * t
        count = 24 + int(radius * 5.0)

        for _ in range(count):
            r = radius * math.sqrt(geometry_rng.random())
            theta = geometry_rng.random() * math.tau
            x = r * math.cos(theta)
            z = r * math.sin(theta)
            shade = geometry_rng.random()
            leaf = geometry_rng.choices(
                [".", ":", "+", "*"],
                weights=[3, 3, 3, 1],
            )[0]
            points.append((x, level, z, leaf, shade))

    ornaments = []
    for i in range(29):
        t = 0.12 + i * 0.029
        theta = i * 2.399963 + 0.35
        ornaments.append((t, theta, ORNAMENT_COLORS[i % len(ORNAMENT_COLORS)]))

    return points, ornaments


_geometry_cache = {}


def build_tree_geometry_cached(tree_height, max_radius):
    key = (tree_height, round(max_radius, 3))
    if key not in _geometry_cache:
        _geometry_cache[key] = build_tree_geometry(tree_height, max_radius)
    return _geometry_cache[key]


# =============================================================================
# Snowflake system (enhanced: full-screen coverage)
# =============================================================================
def make_snowflakes(count, layers=3):
    """Create layered snowflakes covering the entire screen.

    layers:
        0 = far background (small, slow, dim)
        1 = mid background (medium)
        2 = foreground (larger, faster, bright)
    """
    flakes = []
    for _ in range(count):
        layer = _runtime_rng.choices([0, 1, 2], weights=[4, 3, 2])[0]
        if layer == 0:
            speed = _runtime_rng.uniform(0.04, 0.14)
            drift_amp = _runtime_rng.uniform(0.1, 0.3)
        elif layer == 1:
            speed = _runtime_rng.uniform(0.10, 0.28)
            drift_amp = _runtime_rng.uniform(0.25, 0.55)
        else:
            speed = _runtime_rng.uniform(0.20, 0.42)
            drift_amp = _runtime_rng.uniform(0.45, 0.85)

        flakes.append([
            _runtime_rng.random(),             # x_ratio
            _runtime_rng.uniform(0, 1),        # y_ratio
            speed,                             # fall speed
            _runtime_rng.uniform(0, math.tau), # phase for horizontal drift
            layer,                             # 0=far bg, 1=mid, 2=foreground
            drift_amp,                         # horizontal drift amplitude
            _runtime_rng.uniform(0.5, 2.0),    # drift frequency multiplier
        ])
    return flakes


def colorize_row(chars, row_colors):
    """Emit color changes only when needed, reducing terminal output."""
    out = []
    active_color = None

    for ch, color in zip(chars, row_colors):
        if ch == " ":
            if active_color is not None:
                out.append(RESET)
                active_color = None
            out.append(" ")
            continue

        color = color or RESET
        if color != active_color:
            out.append(color)
            active_color = color
        out.append(ch)

    if active_color is not None:
        out.append(RESET)

    return "".join(out)


def draw_text(put, x, y, text, color, depth=100000):
    for offset, char in enumerate(text):
        put(x + offset, y, depth, char, color)


def draw_present(put, center_x, top_y, offset, color, width=5):
    """Small ASCII gift box with ribbon and bow."""
    x = center_x + offset
    left = x - (width + 2) // 2
    draw_text(put, left, top_y, "/" + "-" * width + "\\", color, 500)
    draw_text(put, left, top_y + 1, "|" + "=" * width + "|", color, 500)
    draw_text(put, left, top_y + 2, "\\" + "_" * width + "/", color, 500)
    put(x, top_y, 510, "v", GOLD)
    put(x, top_y + 1, 510, "|", GOLD)


def render_frame(cols, terminal_rows, now, dt, angle, flakes, stars, fw_manager):
    """Render one complete frame and return the ANSI text."""
    width = max(30, cols - 1)
    if terminal_rows < 18 or width < 30:
        message = "Enlarge the terminal window to view the Christmas tree."
        return HOME + message[:width] + CLEAR_LINE + CLEAR_DOWN

    tree_height = max(4, min(30, terminal_rows - 14))
    # Fill the entire terminal: use full height minus 1 row to avoid scroll
    canvas_height = max(tree_height + 14, terminal_rows - 1)
    # Vertical offset: push the tree toward the bottom of the screen
    tree_content_height = tree_height + 13  # star(0) to greeting(tree_height+12)
    oy = max(0, canvas_height - tree_content_height - 1)
    max_radius = min(14.0, tree_height * 0.47)
    scale_x = min(1.85, (width / 2 - 4) / (max_radius + 2.0))
    center_x = width // 2

    foliage, ornaments = build_tree_geometry_cached(tree_height, max_radius)

    grid = [[" "] * width for _ in range(canvas_height)]
    colors = [[None] * width for _ in range(canvas_height)]
    zbuf = [[-1e9] * width for _ in range(canvas_height)]

    def put(px, py, depth, char, color, halo=False):
        if 0 <= px < width and 0 <= py < canvas_height:
            if depth >= zbuf[py][px]:
                zbuf[py][px] = depth
                grid[py][px] = char
                colors[py][px] = color
            elif halo and grid[py][px] == " ":
                grid[py][px] = char
                colors[py][px] = DIM + color

    cos_a = math.cos(angle)
    sin_a = math.sin(angle)

    # 1) Distant stars
    for sx_ratio, sy_ratio, phase in stars:
        sx = int(sx_ratio * (width - 1))
        sy = int(sy_ratio * (canvas_height - 1))
        twinkle = 0.5 + 0.5 * math.sin(now * 2.1 + phase)
        if twinkle > 0.84:
            put(sx, sy, -12000, "+", WHITE)
        elif twinkle > 0.30:
            put(sx, sy, -12000, ".", SNOW_BLUE)

    # 2) Aurora ribbons in the upper sky
    if AURORA_ENABLED:
        for band in range(3):
            for sx in range(0, width, 2):
                wave = (
                    math.sin(sx * 0.027 + now * (0.20 + band * 0.04) + band * 1.8)
                    + 0.45 * math.sin(sx * 0.061 - now * 0.13 + band)
                )
                sy = 2 + band * 2 + int((wave + 1.45) * 1.05)
                col = AURORA_COLORS[(sx // 18 + band) % len(AURORA_COLORS)]
                char = "~" if sx % 6 else "-"
                put(sx, sy, -7000 + band, char, DIM + col, True)

    # 3) Occasional shooting star
    if SHOOTING_STARS_ENABLED:
        cycle = now % 11.0
        if cycle < 1.25:
            head_x = int(width * 0.83 - cycle * max(18, width * 0.48))
            head_y = 2 + int(cycle * 3.5)
            for trail in range(10):
                px = head_x + trail
                py = head_y - trail // 3
                put(
                    px,
                    py,
                    -3000,
                    "*" if trail == 0 else ("-" if trail < 5 else "."),
                    GOLD if trail == 0 else SNOW_BLUE,
                )

    # 4) Background + mid-layer snow: full screen coverage
    if SNOW_ENABLED:
        for flake in flakes:
            x_ratio, y_ratio, speed, phase, layer, drift_amp, drift_freq = flake
            drift = math.sin(now * drift_freq + phase) * drift_amp
            # Normalize drift to screen width ratio
            drift_ratio = drift / max(30, width)
            px = int((x_ratio + drift_ratio) * (width - 1))
            py = int(y_ratio * (canvas_height - 1))

            # Wrap horizontally
            px = px % width

            if layer == 0:
                # Far background: tiny, dim
                char = _runtime_rng.choice(SNOW_CHARS_BG) if _runtime_rng.random() > 0.7 else "."
                put(px, py, -5500, char, SNOW_DIM, True)
            elif layer == 1:
                # Mid layer
                char = "·" if _runtime_rng.random() > 0.4 else ","
                put(px, py, -5000, char, SNOW_BLUE, True)

            # Update position: fall and drift
            y_ratio += speed / max(18, canvas_height)
            if y_ratio >= 1:
                y_ratio = _runtime_rng.uniform(-0.05, 0.0)
                x_ratio = _runtime_rng.uniform(0.0, 1.0)
            flake[0] = x_ratio
            flake[1] = y_ratio

    # 5) 3D foliage cloud
    for x, level, z, leaf, shade in foliage:
        xr = x * cos_a - z * sin_a
        zr = x * sin_a + z * cos_a
        px = int(center_x + xr * scale_x)
        py = oy + 2 + level

        if zr > 2.0:
            color = GREEN_LIGHT if shade > 0.63 else GREEN_BRIGHT
        elif zr > -2.0:
            color = GREEN_BRIGHT if shade > 0.55 else GREEN_MID
        else:
            color = GREEN_MID if shade > 0.55 else GREEN_DARK

        if shade > 0.975 and math.sin(now * 2.8 + x + z) > 0.45:
            leaf, color = "*", GREEN_LIGHT

        put(px, py, zr, leaf, color)

    # 6) Spiral light garland + colored LEDs
    garland_count = 520
    for i in range(garland_count):
        t = i / (garland_count - 1)
        py = oy + 2 + int(t * (tree_height - 1))
        radius = 0.65 + max_radius * t * 0.97
        theta = t * math.tau * 5.6 + angle * 1.35
        x = radius * math.cos(theta)
        z = radius * math.sin(theta)
        xr = x * cos_a - z * sin_a
        zr = x * sin_a + z * cos_a
        px = int(center_x + xr * scale_x)

        if i % 3 == 0:
            put(px, py, zr + 0.5, "~", GOLD_DIM, True)

        if i % 17 == 0:
            bulb = BULB_COLORS[(i // 17) % len(BULB_COLORS)]
            pulse = 0.5 + 0.5 * math.sin(now * 4.0 + i * 0.19)
            if pulse > 0.27:
                char = "O" if pulse > 0.78 else "o"
                put(px, py, zr + 1.6, char, bulb, True)

    # 7) Ornaments with sparkle halos
    for i, (t, theta0, color) in enumerate(ornaments):
        radius = 0.65 + max_radius * t * 0.94
        theta = theta0 + angle
        x = radius * math.cos(theta)
        z = radius * math.sin(theta)
        xr = x * cos_a - z * sin_a
        zr = x * sin_a + z * cos_a
        px = int(center_x + xr * scale_x)
        py = oy + 2 + int(t * (tree_height - 1))
        pulse = 0.5 + 0.5 * math.sin(now * 3.0 + i * 1.35)
        put(px, py, zr + 2.4, "O" if pulse > 0.65 else "o", color)
        if pulse > 0.72:
            for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                put(px + dx, py + dy, zr + 0.3, ".", color, True)

    # 8) Floating sparkles orbiting the tree
    for i in range(11):
        phase = now * 0.72 + i * math.tau / 11
        orbit = max_radius * (1.12 + 0.08 * math.sin(phase * 0.7))
        x = math.cos(phase) * orbit
        z = math.sin(phase) * orbit
        xr = x * cos_a - z * sin_a
        zr = x * sin_a + z * cos_a
        py = oy + 3 + int((i / 11) * (tree_height - 5) + math.sin(phase * 1.5) * 1.6)
        px = int(center_x + xr * scale_x)
        color = (GOLD, CYAN, WHITE)[i % 3]
        put(px, py, zr + 5.0, "*" if i % 2 else "+", color, True)

    # 9) Star topper and rays
    pulse = 0.5 + 0.5 * math.sin(now * 2.7)
    topper_color = GOLD if pulse > 0.30 else WHITE
    put(center_x, oy + 0, 50000, "*", topper_color)
    put(center_x, oy + 1, 49999, "|", GOLD)
    for dx, char in ((-5, "."), (-4, "."), (-3, "-"), (-2, "-"), (-1, "-"),
                     (1, "-"), (2, "-"), (3, "-"), (4, "."), (5, ".")):
        put(center_x + dx, oy + 0, 49998, char, GOLD, True)
    if pulse > 0.62:
        for dx, dy in ((-2, 1), (2, 1), (-3, 2), (3, 2)):
            put(center_x + dx, oy + dy, 49997, ".", WHITE, True)

    # 10) Trunk
    trunk_y = oy + tree_height + 2
    for py in range(trunk_y, trunk_y + 3):
        for dx in range(-2, 3):
            ch = "[" if dx == -2 else "]" if dx == 2 else "|"
            put(center_x + dx, py, 100, ch, BROWN)

    # 11) Energy rings around the base
    ring_y = oy + tree_height + 8
    ring_radius = min(max_radius * 1.75, (width / 2 - 5) / max(0.1, scale_x))
    for ring_index, factor in enumerate((0.84, 1.0)):
        hi = CYAN if ring_index == 0 else MAGENTA
        lo = rgb(35, 105, 155) if ring_index == 0 else rgb(125, 45, 140)
        for k in range(120):
            a = math.tau * k / 120 + angle * (0.6 if ring_index == 0 else -0.38)
            x = math.cos(a) * ring_radius * factor
            z = math.sin(a) * ring_radius * factor
            xr = x * cos_a - z * sin_a
            zr = x * sin_a + z * cos_a
            px = int(center_x + xr * scale_x)
            py = ring_y + int(math.sin(a) * (1.0 + ring_index * 0.35))
            wave = 0.5 + 0.5 * math.sin(now * 2.8 - k * 0.22 + ring_index)
            put(px, py, zr + 20, "~" if zr > 0 else ".", hi if wave > 0.48 else lo, True)

    # 12) Presents around the trunk
    present_y = oy + tree_height + 6
    draw_present(put, center_x, present_y, -12, RED, 5)
    draw_present(put, center_x, present_y + 1, -5, BLUE, 4)
    draw_present(put, center_x, present_y, 5, GOLD, 5)
    draw_present(put, center_x, present_y + 1, 12, MAGENTA, 4)

    # 13) Snowy ground
    ground_y = oy + tree_height + 10
    ground_half = int(ring_radius * scale_x * 1.35)
    for px in range(max(0, center_x - ground_half), min(width, center_x + ground_half + 1)):
        dist = abs(px - center_x) / max(1, ground_half)
        if dist < 1:
            shimmer = 0.5 + 0.5 * math.sin(now * 2.0 + px * 0.19)
            if shimmer > 0.72:
                put(px, ground_y, -10000, "=", SNOW_WHITE, True)
            elif shimmer > 0.38:
                put(px, ground_y, -10000, "-", SNOW_BLUE, True)

    # 14) Fireworks (drawn before foreground snow so snow can overlay distant ones)
    if FIREWORKS_ENABLED:
        fw_manager.update(now, dt, width, canvas_height)
        fw_manager.draw(put)

    # 15) Foreground snowflakes — deliberately drawn last (in front of everything)
    if SNOW_ENABLED:
        for flake in flakes:
            x_ratio, y_ratio, speed, phase, layer, drift_amp, drift_freq = flake
            if layer == 2:
                drift = math.sin(now * drift_freq * 1.3 + phase) * drift_amp
                drift_ratio = drift / max(30, width)
                px = int((x_ratio + drift_ratio) * (width - 1))
                py = int(y_ratio * (canvas_height - 1))
                px = px % width
                # Vary the snowflake character
                char_idx = int(phase * 10) % len(SNOW_CHARS_FG)
                char = SNOW_CHARS_FG[char_idx]
                put(px, py, 100000, char, SNOW_WHITE, True)

    # 16) Greeting
    greeting = "✧ MERRY CHRISTMAS ✧"
    draw_text(put, center_x - len(greeting) // 2, oy + tree_height + 12, greeting, GOLD, 200000)

    # Compose frame
    output = [HOME]
    for row_chars, row_colors in zip(grid, colors):
        output.append(colorize_row(row_chars, row_colors))
        output.append(RESET + CLEAR_LINE + "\n")
    output.append(CLEAR_DOWN)
    return "".join(output)


def main():
    angle = 0.0
    # Significantly more snowflakes for full-screen coverage
    flakes = make_snowflakes(240)
    stars = [
        (_runtime_rng.random(), _runtime_rng.uniform(0.03, 0.90), _runtime_rng.uniform(0, math.tau))
        for _ in range(75)
    ]
    fw_manager = FireworkManager()

    sys.stdout.write(ALT_SCREEN_ON + HIDE_CURSOR + CLEAR_SCREEN + HOME)
    sys.stdout.flush()

    prev_time = time.monotonic()

    try:
        while True:
            frame_start = time.monotonic()
            dt = frame_start - prev_time
            prev_time = frame_start

            size = shutil.get_terminal_size((100, 40))
            frame = render_frame(
                size.columns, size.lines, frame_start, dt, angle, flakes, stars, fw_manager
            )
            sys.stdout.write(frame)
            sys.stdout.flush()
            angle = (angle + ROTATION_SPEED) % math.tau
            elapsed = time.monotonic() - frame_start
            time.sleep(max(0.0, FRAME_DELAY - elapsed))

    except KeyboardInterrupt:
        pass
    finally:
        sys.stdout.write(RESET + SHOW_CURSOR + ALT_SCREEN_OFF)
        sys.stdout.flush()
        print("\nMerry Christmas! ！🎄✨🎆")


if __name__ == "__main__":
    main()
