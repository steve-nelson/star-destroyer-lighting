#!/usr/bin/env python3
"""
Star Destroyer display base - opening sequence for the Pimoroni Display HAT Mini.

Each time it is triggered it plays, in order:
    [optional intro line] -> logo -> ship card -> perspective crawl -> credits
then fades to black and switches the backlight off.

Trigger:  GPIO26 (physical pin 37) goes HIGH when the Nano ESP32 starts the light
          show (its D0 output) and LOW when the show stops. If the lights are
          switched off part-way through, the display fades out early.
Test:     Display HAT Mini button A plays the sequence without the Nano
          (press it again to skip to the end).

Run modes:
    python3 show.py                  normal use on the Raspberry Pi
    python3 show.py --preview DIR    render frames to PNG files on any computer,
                                     with no display, GPIO or audio hardware
    python3 show.py --timings        print how long each part of the sequence lasts

Everything you are likely to change (text, timings, colours, volume, file names)
is in config.toml and crawl.txt, not in this file.
"""
import argparse
import math
import os
import random
import signal
import subprocess
import sys
import time
from pathlib import Path

try:
    import tomllib                      # Python 3.11+ (Raspberry Pi OS Bookworm and later)
except ModuleNotFoundError:             # pragma: no cover
    sys.exit("This needs Python 3.11 or later (for tomllib).")

import numpy as np
from PIL import Image, ImageDraw, ImageFont

W, H = 320, 240                          # Display HAT Mini resolution
HERE = Path(__file__).resolve().parent
DEFAULT_FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
DEFAULT_FONT_REGULAR = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"


# ---------------------------------------------------------------------------
# Small helpers
# ---------------------------------------------------------------------------
def load_config(path):
    with open(path, "rb") as f:
        return tomllib.load(f)


def font(path, size, fallback=DEFAULT_FONT):
    """Load a TrueType font, falling back to DejaVu, then Pillow's built-in font."""
    for p in (path, fallback):
        if p:
            fp = Path(p)
            if not fp.is_absolute():
                fp = HERE / fp
            if fp.exists():
                return ImageFont.truetype(str(fp), size)
    return ImageFont.load_default(size)


def envelope(t, dur, fade_in, fade_out):
    """0..1 brightness for a scene: fade in, hold, fade out."""
    if t < 0 or t > dur:
        return 0.0
    a = 1.0
    if fade_in > 0:
        a = min(a, t / fade_in)
    if fade_out > 0:
        a = min(a, (dur - t) / fade_out)
    return max(0.0, min(1.0, a))


def text_width(fnt, s):
    return fnt.getlength(s)


def wrap(fnt, text, width):
    """Greedy word wrap. Returns a list of lines (each a list of words)."""
    words, lines, cur = text.split(), [], []
    for w_ in words:
        trial = " ".join(cur + [w_])
        if cur and text_width(fnt, trial) > width:
            lines.append(cur)
            cur = [w_]
        else:
            cur.append(w_)
    if cur:
        lines.append(cur)
    return lines


def blend(base, colour, alpha):
    """Composite a solid colour over base (HxWx3 uint8) using alpha (HxW 0..1)."""
    a = alpha[..., None]
    out = base.astype(np.float32) * (1 - a) + np.array(colour, np.float32) * a
    return out.astype(np.uint8)


def mask_from_draw(size, draw_fn):
    """Draw white-on-black with PIL and return a float32 0..1 mask."""
    img = Image.new("L", size, 0)
    draw_fn(ImageDraw.Draw(img))
    return np.asarray(img, dtype=np.float32) / 255.0


def make_starfield(seed=7, count=150):
    rng = random.Random(seed)
    sky = np.zeros((H, W, 3), np.uint8)
    for _ in range(count):
        x, y = rng.randrange(W), rng.randrange(H)
        b = rng.choice([70, 100, 140, 190, 255])
        tint = rng.choice([(1, 1, 1), (0.85, 0.9, 1), (1, 0.95, 0.85)])
        sky[y, x] = [int(b * c) for c in tint]
        if b == 255 and rng.random() < 0.4:          # a few brighter, fatter stars
            for dx, dy in ((1, 0), (0, 1), (-1, 0), (0, -1)):
                if 0 <= x + dx < W and 0 <= y + dy < H:
                    sky[y + dy, x + dx] = [90, 90, 100]
    return sky


# ---------------------------------------------------------------------------
# Scenes. Each has .duration (seconds) and .render(t) -> HxWx3 uint8 array.
# ---------------------------------------------------------------------------
class IntroScene:
    """Optional short line of text before the logo (your own words)."""

    def __init__(self, cfg):
        c = cfg.get("intro", {})
        self.text = c.get("text", "").strip()
        self.duration = float(c.get("seconds", 6)) if self.text else 0.0
        self.colour = tuple(c.get("colour", [75, 213, 238]))
        fnt = font(c.get("font", ""), int(c.get("size", 17)), DEFAULT_FONT_REGULAR)
        lines = [" ".join(l) for l in wrap(fnt, self.text, W - 40)] if self.text else []
        lh = int(fnt.size * 1.35)
        y0 = (H - lh * len(lines)) // 2

        def d(dr):
            for i, ln in enumerate(lines):
                dr.text(((W - text_width(fnt, ln)) / 2, y0 + i * lh), ln, font=fnt, fill=255)
        self.mask = mask_from_draw((W, H), d)

    def render(self, t):
        a = envelope(t, self.duration, 1.2, 1.2)
        return blend(np.zeros((H, W, 3), np.uint8), self.colour, self.mask * a)


class LogoScene:
    """Your logo image, starting full size and shrinking away into the stars."""

    def __init__(self, cfg, stars):
        c = cfg.get("logo", {})
        self.duration = float(c.get("seconds", 8))
        self.stars = stars
        self.end_scale = float(c.get("end_scale", 0.04))
        path = HERE / c.get("file", "assets/logo.png")
        if path.exists():
            img = Image.open(path).convert("RGBA")
        else:                                   # placeholder so previews still work
            img = Image.new("RGBA", (300, 150), (0, 0, 0, 0))
            dr = ImageDraw.Draw(img)
            dr.rectangle((2, 2, 297, 147), outline=(255, 232, 31, 255), width=4)
            f = font("", 22)
            for i, s in enumerate(["YOUR LOGO", "assets/logo.png"]):
                dr.text(((300 - f.getlength(s)) / 2, 40 + i * 40), s, font=f, fill=(255, 232, 31, 255))
        fit = min((W - 20) / img.width, (H - 40) / img.height)
        self.base = img.resize((max(1, int(img.width * fit)), max(1, int(img.height * fit))), Image.LANCZOS)

    def render(self, t):
        u = min(1.0, max(0.0, t / self.duration))
        scale = self.end_scale ** u                # exponential shrink: steady "moving away" feel
        alpha = 1.0 if u < 0.65 else max(0.0, 1 - (u - 0.65) / 0.35)
        frame = Image.fromarray(self.stars.copy())
        w_ = max(1, int(self.base.width * scale))
        h_ = max(1, int(self.base.height * scale))
        logo = self.base.resize((w_, h_), Image.BILINEAR)
        if alpha < 1:
            a = np.asarray(logo.getchannel("A"), np.float32) * alpha
            logo.putalpha(Image.fromarray(a.astype(np.uint8)))
        frame.paste(logo, ((W - w_) // 2, (H - h_) // 2), logo)
        return np.asarray(frame)


class ShipCardScene:
    """Title and fact lines about the ship and the model, appearing one by one."""

    def __init__(self, cfg, stars):
        c = cfg.get("ship", {})
        self.duration = float(c.get("seconds", 14))
        self.stars = (stars * 0.5).astype(np.uint8)
        self.title_colour = tuple(c.get("title_colour", [255, 232, 31]))
        self.text_colour = tuple(c.get("text_colour", [225, 230, 240]))
        self.stagger = float(c.get("line_delay", 0.7))
        ft = font(c.get("font", ""), int(c.get("title_size", 19)))
        fl = font(c.get("font_regular", ""), int(c.get("text_size", 14)), DEFAULT_FONT_REGULAR)
        title_lines = [" ".join(l) for l in wrap(ft, c.get("title", ""), W - 30)]
        lines = list(c.get("lines", []))
        tlh, llh = int(ft.size * 1.25), int(fl.size * 1.5)
        total = tlh * len(title_lines) + 14 + llh * len(lines)
        y = (H - total) // 2

        def title(dr):
            for i, ln in enumerate(title_lines):
                dr.text(((W - text_width(ft, ln)) / 2, y + i * tlh), ln, font=ft, fill=255)
        self.title_mask = mask_from_draw((W, H), title)
        rule_y = y + tlh * len(title_lines) + 5
        self.rule_mask = mask_from_draw((W, H), lambda dr: dr.line((60, rule_y, W - 60, rule_y), fill=150, width=1))
        self.line_masks = []
        y2 = rule_y + 9
        for i, ln in enumerate(lines):
            yy = y2 + i * llh

            def d(dr, ln=ln, yy=yy):
                dr.text(((W - text_width(fl, ln)) / 2, yy), ln, font=fl, fill=255)
            self.line_masks.append(mask_from_draw((W, H), d))

    def render(self, t):
        out_a = envelope(t, self.duration, 0, 1.5)
        text = self.rule_mask * min(1, max(0, t - 0.6) / 0.8)
        for i, m in enumerate(self.line_masks):          # lines never overlap, so their masks can be added
            a = min(1.0, max(0.0, (t - 1.2 - i * self.stagger) / 0.6))
            if a > 0:
                text = text + m * a
        frame = blend(self.stars, self.title_colour, self.title_mask * (min(1, t / 1.2) * out_a))
        return blend(frame, self.text_colour, np.minimum(text, 1) * out_a)


class CrawlScene:
    """
    The tilted, receding text crawl.

    The text is drawn once onto a tall flat image (the "page"). Each frame, every
    screen row y is mapped to one row of that page: rows near the bottom of the
    screen are close to the viewer (large), rows near the horizon are far away
    (small). For screen row y at distance d = y - horizon below the horizon:
        page row    r = T - A / d       (T increases with time, so the text moves away)
        page column c = centre + (x - screen centre) * B / d
    Far rows are sampled from pre-shrunk copies of the page (mip levels) so small
    text does not shimmer.
    """

    def __init__(self, cfg, stars):
        c = cfg.get("crawl", {})
        self.stars = stars
        self.colour = tuple(c.get("colour", [255, 232, 31]))
        self.speed = float(c.get("speed", 22))             # page rows per second
        self.page_w = int(c.get("page_width", 300))
        body = font(c.get("font", ""), int(c.get("text_size", 20)))
        title = font(c.get("font", ""), int(c.get("title_size", 30)))
        small = font(c.get("font", ""), int(c.get("heading_size", 18)))
        text_file = HERE / c.get("file", "crawl.txt")
        blocks = self._read_blocks(text_file)
        self.page = self._layout(blocks, body, title, small)          # float32 0..1, rows x page_w
        self.levels = [self.page]
        for _ in range(3):                                            # mip levels 1..3
            p = self.levels[-1]
            hh, ww = p.shape[0] // 2 * 2, p.shape[1] // 2 * 2
            p = p[:hh, :ww]
            self.levels.append((p[0::2, 0::2] + p[1::2, 0::2] + p[0::2, 1::2] + p[1::2, 1::2]) / 4)

        # projection constants
        self.horizon = int(c.get("horizon", 16))
        d_bottom = (H - 1) - self.horizon
        k_bottom = 1.0 / float(c.get("bottom_scale", 0.95))           # page px per screen px at the bottom
        self.B = d_bottom * k_bottom
        self.A = k_bottom * d_bottom * d_bottom
        ys = np.arange(self.horizon + 1, H)
        d = (ys - self.horizon).astype(np.float32)
        self.rows = ys
        self.offset = self.A / d                                     # per row
        k = self.B / d                                               # page px per screen px, per row
        self.level = np.digitize(k, [1.5, 3.0, 6.0])               # which pre-shrunk copy to sample, per row
        xs = np.arange(W, dtype=np.float32) - W / 2
        self.src_x = self.page_w / 2 + xs[None, :] * k[:, None]      # page columns, per pixel
        self.depth_fade = np.clip((d - 4) / 55.0, 0, 1) ** 1.3         # dim towards the horizon

        self.d_end = float(c.get("end_distance", 60))               # stop when last line is this far below the horizon
        self.T0 = self.A / d_bottom - 4
        T_end = self.page.shape[0] + self.A / self.d_end
        self.fade_out = 3.0
        self.duration = (T_end - self.T0) / self.speed + self.fade_out * 0.5

    @staticmethod
    def _read_blocks(path):
        if not path.exists():
            return [("title", ["crawl.txt is missing"])]
        blocks, cur = [], []
        for raw in path.read_text(encoding="utf-8").splitlines():
            if raw.startswith("#"):
                continue
            if not raw.strip():
                if cur:
                    blocks.append(cur)
                    cur = []
                continue
            cur.append(raw.rstrip())
        if cur:
            blocks.append(cur)
        out = []
        for b in blocks:
            if b[0].startswith("=="):
                out.append(("title", [l.lstrip("= ").strip() for l in b]))
            elif b[0].startswith("--"):
                out.append(("heading", [l.lstrip("- ").strip() for l in b]))
            else:
                out.append(("body", [" ".join(l.strip() for l in b)]))
        return out

    def _layout(self, blocks, body, title, small):
        pw = self.page_w
        lh = int(body.size * 1.3)
        items, y = [], 0
        for kind, lines in blocks:
            if kind in ("title", "heading"):
                f = title if kind == "title" else small
                for ln in lines:
                    items.append(("centre", f, ln, y))
                    y += int(f.size * 1.3)
                y += lh // 2
            else:
                wrapped = wrap(body, lines[0], pw)
                for i, words in enumerate(wrapped):
                    last = i == len(wrapped) - 1
                    items.append(("left" if last else "justify", body, words, y))
                    y += lh
                y += lh                                          # blank line between paragraphs
        page = Image.new("L", (pw, y + 4), 0)
        dr = ImageDraw.Draw(page)
        for mode, f, content, yy in items:
            if mode == "centre":
                dr.text(((pw - f.getlength(content)) / 2, yy), content, font=f, fill=255)
            elif mode == "left":
                dr.text((0, yy), " ".join(content), font=f, fill=255)
            else:                                               # full justification
                widths = [f.getlength(w_) for w_ in content]
                gaps = len(content) - 1
                space = (pw - sum(widths)) / gaps if gaps else 0
                x = 0.0
                for w_, ww in zip(content, widths):
                    dr.text((x, yy), w_, font=f, fill=255)
                    x += ww + space
        return np.asarray(page, np.float32) / 255.0

    def render(self, t):
        T = self.T0 + self.speed * t
        alpha = np.zeros((H, W), np.float32)
        r_page = T - self.offset                                    # page row for each screen row
        for L, lvl in enumerate(self.levels):
            sel = np.nonzero(self.level == L)[0]
            if sel.size == 0:
                continue
            s = 2 ** L
            rr = np.floor(r_page[sel] / s).astype(int)[:, None]
            cc = np.floor(self.src_x[sel] / s).astype(int)
            ok = (rr >= 0) & (rr < lvl.shape[0]) & (cc >= 0) & (cc < lvl.shape[1])
            vals = lvl[np.clip(rr, 0, lvl.shape[0] - 1), np.clip(cc, 0, lvl.shape[1] - 1)] * ok
            alpha[self.rows[sel]] = vals * self.depth_fade[sel, None]
        a = envelope(t, self.duration, 0.0, self.fade_out)
        return blend(self.stars, self.colour, alpha * a)


class CreditsScene:
    """End credits rolling up the screen."""

    def __init__(self, cfg):
        c = cfg.get("credits", {})
        self.speed = float(c.get("speed", 24))                       # pixels per second
        self.hold = float(c.get("hold_last", 3))
        fb = font(c.get("font", ""), int(c.get("title_size", 20)))
        fn = font(c.get("font", ""), int(c.get("name_size", 17)))
        fh = font(c.get("font_regular", ""), int(c.get("heading_size", 12)), DEFAULT_FONT_REGULAR)
        self.colour = tuple(c.get("colour", [140, 212, 224]))
        self.heading_colour = tuple(c.get("heading_colour", [128, 192, 204]))
        fr = font(c.get("font_regular", ""), int(c.get("role_size", 13)), DEFAULT_FONT_REGULAR)
        gap = 10                                                       # space either side of the centre line
        items, y = [], 0
        for ln in c.get("lines", []):
            if ln.startswith("=="):
                f, kind, txt = fb, "main", ln.lstrip("= ").strip()
            elif ln.startswith("--"):
                f, kind, txt = fh, "head", ln.lstrip("- ").strip()
            else:
                f, kind, txt = fn, "main", ln.strip()
            if not txt:
                y += 14
                continue
            if "|" in txt and kind == "main":                          # "Role | NAME": two columns
                role, name = (p.strip() for p in txt.split("|", 1))
                items.append(("pair", (fr, fn), (role, name), y))
            else:
                items.append((kind, f, txt, y))
            y += int(f.size * 1.45)
        self.height = y
        self.main = Image.new("L", (W, y + 2), 0)
        self.head = Image.new("L", (W, y + 2), 0)
        for kind, f, txt, yy in items:
            if kind == "pair":                                         # role right-aligned, name left-aligned
                (rf, nf), (role, name) = f, txt
                dr = ImageDraw.Draw(self.head)
                dr.text((W / 2 - gap - rf.getlength(role), yy + (nf.size - rf.size) * 0.7), role, font=rf, fill=255)
                ImageDraw.Draw(self.main).text((W / 2 + gap, yy), name, font=nf, fill=255)
                continue
            dr = ImageDraw.Draw(self.main if kind == "main" else self.head)
            dr.text(((W - f.getlength(txt)) / 2, yy), txt, font=f, fill=255)
        self.main = np.asarray(self.main, np.float32) / 255
        self.head = np.asarray(self.head, np.float32) / 255
        # roll until the block is centred on screen, then hold, then fade
        self.stop_y = (H - self.height) / 2
        self.roll_time = (H - self.stop_y) / self.speed
        self.duration = self.roll_time + self.hold + 1.5

    def render(self, t):
        top = H - min(t, self.roll_time) * self.speed                  # screen y of the first line
        a = envelope(t, self.duration, 0.0, 1.5)
        frame = np.zeros((H, W, 3), np.uint8)
        y0 = int(round(top))
        src0, dst0 = max(0, -y0), max(0, y0)
        n = min(self.height + 2 - src0, H - dst0)
        if n > 0:
            m = np.zeros((H, W), np.float32)
            h = np.zeros((H, W), np.float32)
            m[dst0:dst0 + n] = self.main[src0:src0 + n]
            h[dst0:dst0 + n] = self.head[src0:src0 + n]
            frame = blend(frame, self.colour, m * a)
            frame = blend(frame, self.heading_colour, h * a)
        return frame


class Sequence:
    def __init__(self, cfg):
        stars = make_starfield()
        self.cfg = cfg
        self.scenes = [("intro", IntroScene(cfg)), ("logo", LogoScene(cfg, stars)),
                       ("ship", ShipCardScene(cfg, stars)), ("crawl", CrawlScene(cfg, stars)),
                       ("credits", CreditsScene(cfg))]
        self.scenes = [(n, s) for n, s in self.scenes if s.duration > 0]
        self.starts = {}
        t = 0.0
        for n, s in self.scenes:
            self.starts[n] = t
            t += s.duration
        self.duration = t

    def render(self, t):
        for n, s in self.scenes:
            st = self.starts[n]
            if t < st + s.duration:
                return s.render(t - st)
        return np.zeros((H, W, 3), np.uint8)


# ---------------------------------------------------------------------------
# Hardware: screen, trigger input, test button, audio
# ---------------------------------------------------------------------------
class Hardware:
    def __init__(self, cfg):
        import st7789                                   # pip package "st7789" (Pimoroni)
        from gpiozero import Button, DigitalInputDevice
        hw = cfg.get("hardware", {})
        self.flip = bool(hw.get("flip_180", False))
        self.lcd = st7789.ST7789(port=0, cs=1, dc=9, backlight=13, width=W, height=H,
                                 rotation=180, spi_speed_hz=60_000_000)
        self.trigger = DigitalInputDevice(int(hw.get("trigger_gpio", 26)), pull_up=False)
        self.button = Button(int(hw.get("test_button_gpio", 5)))
        self.blank()

    def show(self, frame):
        if self.flip:
            frame = np.ascontiguousarray(np.rot90(frame, 2))
        self.lcd.display(frame)

    def backlight(self, on):
        self.lcd.set_backlight(bool(on))

    def blank(self):
        self.show(np.zeros((H, W, 3), np.uint8))
        self.backlight(False)

    def trigger_high(self):
        return bool(self.trigger.value)

    def button_pressed(self):
        return self.button.is_pressed


class Audio:
    """Plays your own audio file through sox's 'play' command (mp3 or wav)."""

    def __init__(self, cfg):
        c = cfg.get("audio", {})
        f = c.get("file", "").strip()
        self.path = (HERE / f) if f else None
        self.volume = max(0.0, min(1.0, float(c.get("volume", 0.6))))
        self.device = c.get("device", "plughw:CARD=sndrpihifiberry,DEV=0")
        self.start_with = c.get("start_with", "logo")
        self.proc = None

    def start(self):
        if not self.path or not self.path.exists():
            return
        env = dict(os.environ, AUDIODRIVER="alsa", AUDIODEV=self.device)
        try:
            self.proc = subprocess.Popen(["play", "-q", str(self.path), "vol", f"{self.volume:.2f}"],
                                         env=env, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
                                         start_new_session=True)       # own process group, so stop() ends it cleanly
        except FileNotFoundError:
            print("Audio skipped: 'play' not found (sudo apt install sox libsox-fmt-mp3)")

    def stop(self):
        if self.proc and self.proc.poll() is None:
            try:
                os.killpg(self.proc.pid, signal.SIGTERM)
            except ProcessLookupError:
                pass
        self.proc = None


def play(seq, hw, audio, fps, should_stop):
    """Run the whole sequence once in real time. should_stop() ends it early."""
    hw.show(seq.render(0))
    hw.backlight(True)
    start = time.monotonic()
    audio_started = False
    music_at = seq.starts.get(audio.start_with, 0.0)
    frame_time = 1.0 / fps
    stopped_at = None
    last = None
    while True:
        now = time.monotonic()
        t = now - start
        if not audio_started and t >= music_at:
            audio.start()
            audio_started = True
        if stopped_at is None and should_stop():
            stopped_at = t
        if stopped_at is not None:                        # quick fade from the last frame
            k = 1 - (t - stopped_at) / 0.8
            if k <= 0:
                break
            frame = (last.astype(np.float32) * k).astype(np.uint8)
        else:
            if t >= seq.duration:
                break
            frame = seq.render(t)
            last = frame
        hw.show(frame)
        spare = frame_time - (time.monotonic() - now)
        if spare > 0:
            time.sleep(spare)
    audio.stop()
    hw.blank()


def run_hardware(cfg):
    seq = Sequence(cfg)
    hw = Hardware(cfg)
    audio = Audio(cfg)
    fps = float(cfg.get("hardware", {}).get("fps", 25))
    print(f"Ready. Sequence lasts {seq.duration:.0f} s. Waiting for the trigger on GPIO26 or button A.")
    last = hw.trigger_high()
    if last:                                              # lights already on when the Pi finished booting
        play(seq, hw, audio, fps, lambda: not hw.trigger_high())
    while True:
        now = hw.trigger_high()
        if now and not last:
            play(seq, hw, audio, fps, lambda: not hw.trigger_high() or hw.button_pressed())
        elif hw.button_pressed():
            while hw.button_pressed():                    # wait for release so it doesn't skip at once
                time.sleep(0.02)
            play(seq, hw, audio, fps, hw.button_pressed)
            while hw.button_pressed():
                time.sleep(0.02)
        last = now
        time.sleep(0.05)


def run_preview(cfg, out_dir, fps):
    seq = Sequence(cfg)
    out = Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)
    n = int(seq.duration * fps)
    for i in range(n + 1):
        t = i / fps
        Image.fromarray(seq.render(t)).save(out / f"frame_{i:05d}.png")
    print(f"Wrote {n + 1} frames ({seq.duration:.1f} s at {fps} fps) to {out}")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--config", default=str(HERE / "config.toml"))
    ap.add_argument("--preview", metavar="DIR", help="render frames to PNG files instead of the screen")
    ap.add_argument("--preview-fps", type=float, default=5)
    ap.add_argument("--timings", action="store_true", help="print scene timings and exit")
    args = ap.parse_args()
    cfg = load_config(args.config)
    if args.timings:
        seq = Sequence(cfg)
        for n, s in seq.scenes:
            print(f"{n:8s} starts {seq.starts[n]:6.1f} s   lasts {s.duration:5.1f} s")
        print(f"total    {seq.duration:.1f} s")
        return
    if args.preview:
        run_preview(cfg, args.preview, args.preview_fps)
        return
    run_hardware(cfg)


if __name__ == "__main__":
    main()
