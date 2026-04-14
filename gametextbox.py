"""
GameTextbox - rendert Videospiel-Textboxen mit Typewriter-Effekt als
transparentes Video (ProRes 4444 / WebM VP9) fuer DaVinci Resolve.
"""
from __future__ import annotations

import math
import os
import random
import shutil
import subprocess
import tempfile
from dataclasses import dataclass, field
from pathlib import Path
from typing import Optional

from PIL import Image, ImageDraw, ImageFilter, ImageFont

from presets import get_preset


# --- Hilfsfunktionen ---

def find_free_path(path) -> Path:
    """
    Gibt path zurueck wenn frei. Sonst path mit _2, _3, ... Suffix vor der Extension.

    >>> find_free_path('out/video.mov')
    # wenn out/video.mov existiert -> out/video_2.mov
    # wenn out/video_2.mov auch existiert -> out/video_3.mov
    """
    p = Path(path)
    if not p.exists():
        return p
    stem, suffix, parent = p.stem, p.suffix, p.parent
    n = 2
    while True:
        candidate = parent / f"{stem}_{n}{suffix}"
        if not candidate.exists():
            return candidate
        n += 1


def _load_font(font_path: Optional[str], size: int) -> ImageFont.FreeTypeFont:
    """Laedt den Font. Fallback auf System-Font wenn nix gegeben."""
    if font_path and Path(font_path).exists():
        return ImageFont.truetype(font_path, size)

    # Windows system fonts als Fallback (Reihenfolge = Praeferenz)
    candidates = [
        r"C:\Windows\Fonts\consola.ttf",   # Consolas (monospace)
        r"C:\Windows\Fonts\segoeui.ttf",   # Segoe UI
        r"C:\Windows\Fonts\arial.ttf",
    ]
    for c in candidates:
        if Path(c).exists():
            return ImageFont.truetype(c, size)

    return ImageFont.load_default()


def _text_size(draw: ImageDraw.ImageDraw, text: str, font) -> tuple[int, int]:
    """Gibt (width, height) fuer einen Text zurueck."""
    if not text:
        return 0, 0
    bbox = draw.textbbox((0, 0), text, font=font)
    return bbox[2] - bbox[0], bbox[3] - bbox[1]


def _wrap_text(text: str, font, max_width: int, draw: ImageDraw.ImageDraw) -> list[str]:
    """Bricht Text so um, dass jede Zeile in max_width passt. Respektiert \\n."""
    lines: list[str] = []
    for paragraph in text.split("\n"):
        if not paragraph:
            lines.append("")
            continue
        words = paragraph.split(" ")
        current = ""
        for word in words:
            trial = word if not current else current + " " + word
            w, _ = _text_size(draw, trial, font)
            if w <= max_width:
                current = trial
            else:
                if current:
                    lines.append(current)
                current = word
        if current:
            lines.append(current)
    return lines


def _visible_prefix(wrapped_lines: list[str], n_chars: int) -> list[str]:
    """Gibt die ersten n_chars sichtbaren Zeichen als Zeilen zurueck.
    Newlines werden als 1 Zeichen gezaehlt (Cadence bleibt konsistent)."""
    visible: list[str] = [""]
    count = 0
    for i, line in enumerate(wrapped_lines):
        for ch in line:
            if count >= n_chars:
                return visible
            visible[-1] += ch
            count += 1
        if i < len(wrapped_lines) - 1:
            if count >= n_chars:
                return visible
            visible.append("")
            count += 1
    return visible


# --- Box-Rendering ---

def _draw_gradient_rect(
    target: Image.Image,
    box: tuple[int, int, int, int],
    start: tuple[int, int, int, int],
    end: tuple[int, int, int, int],
    direction: str = "vertical",
    corner_radius: int = 0,
):
    """Zeichnet ein Gradient-Rechteck (mit optional rounded corners) auf target."""
    x0, y0, x1, y1 = box
    w, h = x1 - x0, y1 - y0
    if w <= 0 or h <= 0:
        return

    grad = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    px = grad.load()
    steps = h if direction == "vertical" else w
    for i in range(steps):
        t = i / max(1, steps - 1)
        r = int(start[0] + (end[0] - start[0]) * t)
        g = int(start[1] + (end[1] - start[1]) * t)
        b = int(start[2] + (end[2] - start[2]) * t)
        a = int(start[3] + (end[3] - start[3]) * t)
        if direction == "vertical":
            for x in range(w):
                px[x, i] = (r, g, b, a)
        else:
            for y in range(h):
                px[i, y] = (r, g, b, a)

    if corner_radius > 0:
        mask = Image.new("L", (w, h), 0)
        mdraw = ImageDraw.Draw(mask)
        mdraw.rounded_rectangle((0, 0, w - 1, h - 1), corner_radius, fill=255)
        grad.putalpha(mask)

    target.alpha_composite(grad, (x0, y0))


def _draw_box(
    canvas: Image.Image,
    box_rect: tuple[int, int, int, int],
    cfg: dict,
    intro_progress: float = 1.0,
):
    """Rendert die Textbox (Background + Border + Inner Border + Shadow)."""
    x0, y0, x1, y1 = box_rect

    # Intro-Animation: vertikal ausdehnen von der Mitte + Fade-in
    if intro_progress < 1.0:
        cy = (y0 + y1) // 2
        half_h = (y1 - y0) / 2
        new_half = half_h * max(0.01, intro_progress)
        y0 = int(cy - new_half)
        y1 = int(cy + new_half)

    # Shadow
    shadow = cfg.get("shadow")
    if shadow and intro_progress > 0.1:
        sw = canvas.size[0]
        sh = canvas.size[1]
        shadow_layer = Image.new("RGBA", (sw, sh), (0, 0, 0, 0))
        sdraw = ImageDraw.Draw(shadow_layer)
        sx0 = x0 + shadow["offset"][0]
        sy0 = y0 + shadow["offset"][1]
        sx1 = x1 + shadow["offset"][0]
        sy1 = y1 + shadow["offset"][1]
        sc = list(shadow["color"])
        sc[3] = int(sc[3] * intro_progress)
        sdraw.rounded_rectangle(
            (sx0, sy0, sx1, sy1),
            cfg.get("corner_radius", 0),
            fill=tuple(sc),
        )
        shadow_layer = shadow_layer.filter(ImageFilter.GaussianBlur(shadow.get("blur", 8)))
        canvas.alpha_composite(shadow_layer)

    # Box fill (mit optional gradient)
    gradient = cfg.get("gradient")
    fill = cfg["fill"]
    if intro_progress < 1.0:
        # leichter Alpha-Ramp beim Intro
        fill = (fill[0], fill[1], fill[2], int(fill[3] * intro_progress))
        if gradient:
            g0, g1 = gradient["start"], gradient["end"]
            g0 = (g0[0], g0[1], g0[2], int(g0[3] * intro_progress))
            g1 = (g1[0], g1[1], g1[2], int(g1[3] * intro_progress))
            gradient = {**gradient, "start": g0, "end": g1}

    if gradient:
        _draw_gradient_rect(
            canvas,
            (x0, y0, x1, y1),
            gradient["start"],
            gradient["end"],
            gradient.get("direction", "vertical"),
            cfg.get("corner_radius", 0),
        )
    else:
        draw = ImageDraw.Draw(canvas)
        draw.rounded_rectangle(
            (x0, y0, x1, y1),
            cfg.get("corner_radius", 0),
            fill=fill,
        )

    draw = ImageDraw.Draw(canvas)

    # Outer border
    bw = cfg.get("border_width", 0)
    if bw > 0:
        bc = list(cfg["border_color"])
        bc[3] = int(bc[3] * intro_progress)
        draw.rounded_rectangle(
            (x0, y0, x1, y1),
            cfg.get("corner_radius", 0),
            outline=tuple(bc),
            width=bw,
        )

    # Inner border
    ibw = cfg.get("inner_border_width", 0)
    if ibw > 0 and cfg.get("inner_border_color") and intro_progress > 0.5:
        off = cfg.get("inner_border_offset", 8)
        ibc = list(cfg["inner_border_color"])
        ibc[3] = int(ibc[3] * intro_progress)
        r = max(0, cfg.get("corner_radius", 0) - off)
        draw.rounded_rectangle(
            (x0 + off, y0 + off, x1 - off, y1 - off),
            r,
            outline=tuple(ibc),
            width=ibw,
        )

    # Accent line (z.B. fuer modern_game)
    accent = cfg.get("accent_line")
    if accent and intro_progress > 0.7:
        ac = list(accent["color"])
        ac[3] = int(ac[3] * intro_progress)
        h = accent["height"]
        if accent["position"] == "top":
            ay = y0 + bw
            draw.rectangle((x0 + bw, ay, x1 - bw, ay + h), fill=tuple(ac))
        else:
            ay = y1 - bw - h
            draw.rectangle((x0 + bw, ay, x1 - bw, ay + h), fill=tuple(ac))


def _draw_name_tag(
    canvas: Image.Image,
    name: str,
    box_rect: tuple[int, int, int, int],
    cfg: dict,
    font,
):
    """Rendert einen Namens-Tag oberhalb der Textbox (Visual Novel Style)."""
    if not name or "name_tag" not in cfg:
        return
    nt = cfg["name_tag"]
    draw = ImageDraw.Draw(canvas)

    tag_font = ImageFont.truetype(font.path, nt["font_size"]) if hasattr(font, "path") else font
    tw, th = _text_size(draw, name, tag_font)
    pad_x, pad_y = nt["padding_x"], nt["padding_y"]

    tag_w = tw + 2 * pad_x
    tag_h = th + 2 * pad_y
    tag_x0 = box_rect[0] + 20
    tag_y0 = box_rect[1] - tag_h - 4
    tag_x1 = tag_x0 + tag_w
    tag_y1 = tag_y0 + tag_h

    draw.rounded_rectangle(
        (tag_x0, tag_y0, tag_x1, tag_y1),
        nt.get("corner_radius", 4),
        fill=nt["fill"],
        outline=nt["border_color"],
        width=nt["border_width"],
    )
    draw.text(
        (tag_x0 + pad_x, tag_y0 + pad_y - 2),
        name,
        font=tag_font,
        fill=nt["text_color"],
    )


# --- Haupt-Renderer ---

@dataclass
class RenderConfig:
    text: str
    width: int = 1920
    height: int = 400          # nur die Textbox-Hoehe, Canvas-Hoehe wird automatisch
    fps: int = 60
    preset: str = "classic_rpg"
    font_path: Optional[str] = None
    speaker_name: str = ""
    output_path: str = "output/textbox.mov"
    format: str = "prores"     # "prores" (ProRes 4444, mov) oder "webm" (VP9)
    keep_frames: bool = False
    # Overrides (werden ueber Preset-Werte gelegt)
    overrides: dict = field(default_factory=dict)


class TextboxRenderer:
    def __init__(self, cfg: RenderConfig):
        self.cfg = cfg
        self.preset = get_preset(cfg.preset)

        # Overrides anwenden
        self._apply_overrides(self.preset, cfg.overrides)

        self.box_cfg = self.preset["box"]
        self.text_cfg = self.preset["text"]
        self.cursor_cfg = self.preset["cursor"]
        self.anim_cfg = self.preset["animation"]

        self.font = _load_font(cfg.font_path, self.text_cfg["font_size"])

        # Box-Rect berechnen (zentriert horizontal, unten im Frame)
        self.margin = 60
        self.box_x0 = self.margin
        self.box_x1 = cfg.width - self.margin

        # Text wrappen anhand innerer Breite
        tmp = Image.new("RGBA", (10, 10))
        tmp_draw = ImageDraw.Draw(tmp)
        self.inner_width = (self.box_x1 - self.box_x0) - 2 * self.box_cfg["padding"]
        self.wrapped_lines = _wrap_text(cfg.text, self.font, self.inner_width, tmp_draw)

        # Linien-Hoehe ermitteln
        _, line_h = _text_size(tmp_draw, "Ag", self.font)
        self.line_height = int(line_h * self.text_cfg["line_spacing"])
        total_text_h = self.line_height * max(1, len(self.wrapped_lines))

        inner_h = max(cfg.height, total_text_h + 2 * self.box_cfg["padding"])
        self.box_y1 = cfg.height - self.margin // 2 if False else self.margin + inner_h
        self.box_y0 = self.margin
        self.box_y1 = self.box_y0 + inner_h

        # Canvas-Hoehe: box + Luft fuer Shadow + Name-Tag
        shadow = self.box_cfg.get("shadow")
        shadow_h = (shadow["offset"][1] + shadow.get("blur", 0) * 2) if shadow else 0
        has_name_tag = "name_tag" in self.box_cfg and cfg.speaker_name
        name_tag_h = (self.box_cfg["name_tag"]["font_size"] + 2 * self.box_cfg["name_tag"]["padding_y"] + 8) if has_name_tag else 0
        self.canvas_height = self.box_y1 + shadow_h + self.margin
        self.canvas_width = cfg.width

        # Ggf. Box nach unten verschieben um Platz fuer Name-Tag zu schaffen
        if has_name_tag:
            self.box_y0 += name_tag_h
            self.box_y1 += name_tag_h
            self.canvas_height += name_tag_h

        # Gesamt-Chars (Newlines zaehlen mit)
        self.total_chars = sum(len(l) for l in self.wrapped_lines) + max(0, len(self.wrapped_lines) - 1)

    def _apply_overrides(self, preset: dict, overrides: dict):
        """Rekursiv Overrides in das Preset merge."""
        for k, v in overrides.items():
            if isinstance(v, dict) and k in preset and isinstance(preset[k], dict):
                self._apply_overrides(preset[k], v)
            else:
                preset[k] = v

    def total_frames(self) -> int:
        intro = self.anim_cfg["box_intro_frames"]
        typewriter_frames = math.ceil(
            self.total_chars * self.cfg.fps / self.anim_cfg["chars_per_second"]
        )
        hold = self.anim_cfg["hold_frames"]
        return intro + typewriter_frames + hold

    def render_frame(self, frame_idx: int) -> Image.Image:
        intro_frames = self.anim_cfg["box_intro_frames"]
        chars_per_frame = self.anim_cfg["chars_per_second"] / self.cfg.fps

        canvas = Image.new("RGBA", (self.canvas_width, self.canvas_height), (0, 0, 0, 0))

        # Box-Intro-Progress
        if frame_idx < intro_frames and intro_frames > 0:
            intro_progress = (frame_idx + 1) / intro_frames
            # ease-out
            intro_progress = 1 - (1 - intro_progress) ** 3
        else:
            intro_progress = 1.0

        _draw_box(
            canvas,
            (self.box_x0, self.box_y0, self.box_x1, self.box_y1),
            self.box_cfg,
            intro_progress,
        )

        # Name-Tag nur wenn Box voll sichtbar
        if intro_progress >= 0.9 and self.cfg.speaker_name:
            _draw_name_tag(
                canvas,
                self.cfg.speaker_name,
                (self.box_x0, self.box_y0, self.box_x1, self.box_y1),
                self.box_cfg,
                self.font,
            )

        # Text (nur wenn Box fertig ist)
        if intro_progress < 1.0:
            return canvas

        chars_since_text_start = max(0, frame_idx - intro_frames)
        visible_chars = min(self.total_chars, int(chars_since_text_start * chars_per_frame))
        visible_lines = _visible_prefix(self.wrapped_lines, visible_chars)

        draw = ImageDraw.Draw(canvas)
        tx = self.box_x0 + self.box_cfg["padding"]
        ty = self.box_y0 + self.box_cfg["padding"]

        shake_amplitude = 2 if self.anim_cfg.get("per_char_shake") else 0

        for li, line in enumerate(visible_lines):
            # Letzter sichtbarer Buchstabe der letzten Zeile wackelt (Undertale style)
            x = tx
            for ci, ch in enumerate(line):
                sx, sy = 0, 0
                if shake_amplitude:
                    # deterministic pseudo-random pro frame+position
                    rnd = random.Random(frame_idx * 10007 + li * 131 + ci)
                    sx = rnd.randint(-shake_amplitude, shake_amplitude)
                    sy = rnd.randint(-shake_amplitude, shake_amplitude)

                # Text-Shadow
                if self.text_cfg.get("shadow_color"):
                    sh_off = self.text_cfg["shadow_offset"]
                    draw.text(
                        (x + sh_off[0] + sx, ty + li * self.line_height + sh_off[1] + sy),
                        ch,
                        font=self.font,
                        fill=self.text_cfg["shadow_color"],
                    )
                draw.text(
                    (x + sx, ty + li * self.line_height + sy),
                    ch,
                    font=self.font,
                    fill=self.text_cfg["color"],
                )
                cw, _ = _text_size(draw, ch, self.font)
                x += cw

        # Cursor (nur wenn Text fertig geschrieben)
        if (
            self.cursor_cfg.get("enabled")
            and visible_chars >= self.total_chars
            and self.cursor_cfg.get("char")
        ):
            # Blink
            t_sec = frame_idx / self.cfg.fps
            blink = self.cursor_cfg.get("blink_rate", 2.0)
            visible = (math.sin(t_sec * blink * 2 * math.pi) >= 0) if blink > 0 else True
            if visible:
                cc = self.cursor_cfg["color"]
                cur_font = ImageFont.truetype(self.font.path, self.text_cfg["font_size"]) if hasattr(self.font, "path") else self.font
                ccx = self.box_x1 - self.box_cfg["padding"] - 24
                ccy = self.box_y1 - self.box_cfg["padding"] - self.text_cfg["font_size"]
                draw.text((ccx, ccy), self.cursor_cfg["char"], font=cur_font, fill=cc)

        return canvas

    def render_video(self, progress_callback=None, log_callback=None):
        """
        progress_callback(stage: str, current: int, total: int)
            stage in {"frames", "encode", "done"}
        log_callback(msg: str)
        """
        def log(msg):
            if log_callback:
                log_callback(msg)
            else:
                print(msg)

        total = self.total_frames()
        out_path = Path(self.cfg.output_path)
        out_path.parent.mkdir(parents=True, exist_ok=True)

        tmp_dir = Path(tempfile.mkdtemp(prefix="gametextbox_"))
        try:
            log(f"[1/2] Rendere {total} Frames...")
            for i in range(total):
                img = self.render_frame(i)
                img.save(tmp_dir / f"frame_{i:06d}.png")
                if progress_callback:
                    progress_callback("frames", i + 1, total)

            log(f"[2/2] Encodiere Video ({self.cfg.format})...")
            if progress_callback:
                progress_callback("encode", 0, 1)
            self._encode_video(tmp_dir, out_path)
            log(f"Fertig: {out_path.resolve()}")
            if progress_callback:
                progress_callback("done", 1, 1)

            if self.cfg.keep_frames:
                frames_dir = out_path.parent / (out_path.stem + "_frames")
                if frames_dir.exists():
                    shutil.rmtree(frames_dir)
                shutil.copytree(tmp_dir, frames_dir)
                log(f"    Frames behalten: {frames_dir}")
            return out_path
        finally:
            shutil.rmtree(tmp_dir, ignore_errors=True)

    def _encode_video(self, frames_dir: Path, out_path: Path):
        pattern = str(frames_dir / "frame_%06d.png")
        fmt = self.cfg.format.lower()

        if fmt == "prores":
            # ProRes 4444 mit Alpha-Channel, nativ in DaVinci Resolve
            if out_path.suffix.lower() != ".mov":
                out_path = out_path.with_suffix(".mov")
            cmd = [
                "ffmpeg", "-y",
                "-framerate", str(self.cfg.fps),
                "-i", pattern,
                "-c:v", "prores_ks",
                "-profile:v", "4444",
                "-pix_fmt", "yuva444p10le",
                "-vendor", "apl0",
                "-qscale:v", "9",
                str(out_path),
            ]
        elif fmt == "webm":
            if out_path.suffix.lower() != ".webm":
                out_path = out_path.with_suffix(".webm")
            cmd = [
                "ffmpeg", "-y",
                "-framerate", str(self.cfg.fps),
                "-i", pattern,
                "-c:v", "libvpx-vp9",
                "-pix_fmt", "yuva420p",
                "-b:v", "0",
                "-crf", "20",
                "-auto-alt-ref", "0",
                str(out_path),
            ]
        else:
            raise ValueError(f"Unbekanntes Format: {fmt}. Benutze 'prores' oder 'webm'.")

        result = subprocess.run(cmd, capture_output=True, text=True)
        if result.returncode != 0:
            print("FFmpeg stderr:")
            print(result.stderr[-2000:])
            raise RuntimeError("FFmpeg-Encoding fehlgeschlagen")


def render(
    text: str,
    preset: str = "classic_rpg",
    output: str = "output/textbox.mov",
    width: int = 1920,
    box_height: int = 360,
    fps: int = 60,
    font_path: Optional[str] = None,
    speaker_name: str = "",
    format: str = "prores",
    keep_frames: bool = False,
    **overrides,
):
    """Convenience-Funktion fuer One-Liner Aufrufe."""
    cfg = RenderConfig(
        text=text,
        width=width,
        height=box_height,
        fps=fps,
        preset=preset,
        font_path=font_path,
        speaker_name=speaker_name,
        output_path=output,
        format=format,
        keep_frames=keep_frames,
        overrides=overrides,
    )
    TextboxRenderer(cfg).render_video()
