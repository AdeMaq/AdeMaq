"""Turn avatar.jpg into theme-coloured outline portraits (avatar-dark.png / avatar-light.png).

Pipeline: difference-of-Gaussians edge detection -> vertical accent gradient on the lines ->
soft tinted shading from the photo's darkness -> glow (dark theme) -> subtle scanlines.
Run:  python3 .github/scripts/stylize_avatar.py
"""
import os

import numpy as np
from PIL import Image, ImageFilter, ImageOps

HERE = os.path.dirname(os.path.abspath(__file__))
SIZE = 300

THEMES = {
    "dark": dict(a=(34, 211, 238), b=(129, 140, 248), fill=(20, 120, 150), glow=True, fill_gain=0.55, line_gain=1.0),
    "light": dict(a=(8, 145, 178), b=(79, 70, 229), fill=(60, 150, 190), glow=False, fill_gain=0.40, line_gain=1.0),
}


def blur(arr, r):
    img = Image.fromarray(np.clip(arr * 255, 0, 255).astype("uint8"))
    return np.asarray(img.filter(ImageFilter.GaussianBlur(r)), dtype="float32") / 255


def build(theme):
    cfg = THEMES[theme]
    src = Image.open(os.path.join(HERE, "avatar.jpg")).convert("RGB").resize((SIZE, SIZE), Image.LANCZOS)
    gray = ImageOps.autocontrast(ImageOps.grayscale(src), cutoff=1)
    g = np.asarray(gray, dtype="float32") / 255

    # Edges: difference of Gaussians, sharpened with a soft threshold (xDoG look)
    dog = blur(g, 1.3) - blur(g, 3.2)
    edges = np.clip((-dog - 0.004) * 22, 0, 1) ** 0.8          # dark lines on light areas
    edges = np.maximum(edges, np.clip((dog - 0.012) * 10, 0, 1) * 0.35)

    # Person mask (photo background is near white); keep a little feathering
    mask = blur((g < 0.93).astype("float32"), 3.0)
    edges *= np.clip(mask * 1.4, 0, 1)

    # Soft shading: darker photo regions become faint tinted fill
    shade = np.clip((1 - g) * 1.25, 0, 1) * mask
    shade = blur(shade, 1.2)

    h, w = g.shape
    ramp = np.linspace(0, 1, h, dtype="float32")[:, None, None]
    line_rgb = np.array(cfg["a"], dtype="float32") * (1 - ramp) + np.array(cfg["b"], dtype="float32") * ramp
    line_rgb = np.broadcast_to(line_rgb, (h, w, 3))
    fill_rgb = np.broadcast_to(np.array(cfg["fill"], dtype="float32"), (h, w, 3))

    line_a = np.clip(edges * cfg["line_gain"], 0, 1)
    fill_a = shade * cfg["fill_gain"] * (1 - line_a)

    if cfg["glow"]:
        glow_a = np.clip(blur(line_a, 4.0) * 1.8, 0, 1) * 0.55
    else:
        glow_a = np.zeros_like(line_a)

    # Composite layers (premultiplied) -> RGBA
    alpha = np.clip(line_a + fill_a + glow_a * (1 - line_a), 0, 1)
    rgb = (line_rgb * line_a[..., None] + fill_rgb * fill_a[..., None]
           + line_rgb * (glow_a * (1 - line_a))[..., None])
    rgb = rgb / np.maximum(alpha[..., None], 1e-4)

    # Scanlines: every 4th row dimmer
    alpha[::4, :] *= 0.72

    out = np.dstack([np.clip(rgb, 0, 255), alpha * 255]).astype("uint8")
    Image.fromarray(out, "RGBA").save(os.path.join(HERE, f"avatar-{theme}.png"), optimize=True)


if __name__ == "__main__":
    for name in THEMES:
        build(name)
        print("wrote", f"avatar-{name}.png")
