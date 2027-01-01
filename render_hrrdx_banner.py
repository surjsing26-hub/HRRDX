from pathlib import Path
import math
import random

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont
import imageio.v2 as imageio


ROOT = Path(__file__).resolve().parent
LOGO_PATH = ROOT / "HRRDX" / "ai-business-builder-visual.png"
OUTPUT_DIR = ROOT / "HRRDX" / "assets"
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

W, H = 1920, 1080
FPS = 30
DURATION = 8
FRAMES = FPS * DURATION


def font(size, bold=False):
    candidates = [
        r"C:\Windows\Fonts\consola.ttf",
        r"C:\Windows\Fonts\arial.ttf",
    ] if bold else [
        r"C:\Windows\Fonts\consola.ttf",
        r"C:\Windows\Fonts\cour.ttf",
    ]
    for path in candidates:
        if Path(path).exists():
            return ImageFont.truetype(path, size)
    return ImageFont.load_default()


def alpha_color(color, alpha):
    return (*color, alpha)


random.seed(31)
logo = Image.open(LOGO_PATH).convert("RGBA")
logo.thumbnail((620, 620), Image.Resampling.LANCZOS)

matrix_columns = []
for x in range(18, W - 18, 28):
    matrix_columns.append({
        "x": x,
        "y": random.randint(-900, 900),
        "speed": random.uniform(2.2, 6.5),
        "length": random.randint(5, 12),
        "chars": [random.choice("01ABCDEF<>/\\[]{}:;") for _ in range(18)],
    })

tiny_font = font(16)
small_font = font(20)
terminal_font = font(24)
panel_title_font = font(18, bold=True)

frames = []

for i in range(FRAMES):
    t = i / FPS
    phase = (i % FRAMES) / FRAMES
    base = Image.new("RGBA", (W, H), (3, 8, 18, 255))
    draw = ImageDraw.Draw(base)

    # Deep blue-green radial field
    glow = np.zeros((H, W, 4), dtype=np.uint8)
    cy, cx = H // 2, W // 2
    yy, xx = np.mgrid[0:H, 0:W]
    radius = np.sqrt(((xx - cx) / 980) ** 2 + ((yy - cy) / 720) ** 2)
    intensity = np.clip(1.0 - radius, 0, 1)
    glow[..., 0] = (intensity * 4).astype(np.uint8)
    glow[..., 1] = (intensity * 22).astype(np.uint8)
    glow[..., 2] = (intensity * 38).astype(np.uint8)
    glow[..., 3] = 255
    base = Image.alpha_composite(base, Image.fromarray(glow, "RGBA"))
    draw = ImageDraw.Draw(base)

    # Subtle grid
    grid_alpha = 28
    for x in range(0, W, 48):
        draw.line((x, 0, x, H), fill=(0, 170, 150, grid_alpha), width=1)
    for y in range(0, H, 48):
        draw.line((0, y, W, y), fill=(0, 170, 150, grid_alpha), width=1)

    # Matrix rain
    for col in matrix_columns:
        y = (col["y"] + t * 55 * col["speed"]) % (H + 560) - 180
        for n in range(col["length"]):
            char_y = int(y - n * 24)
            if 0 <= char_y < H:
                alpha = max(20, 180 - n * 18)
                char = col["chars"][n % len(col["chars"])]
                draw.text((col["x"], char_y), char, font=tiny_font,
                          fill=(0, 220, 170, alpha))

    # Animated circuit rails
    for idx, y in enumerate((210, 870)):
        offset = int((t * 180 + idx * 400) % 650)
        x = 40 + offset
        draw.line((40, y, 740, y), fill=(0, 180, 165, 34), width=2)
        draw.line((1180, y, 1880, y), fill=(0, 180, 165, 34), width=2)
        for px in range(x, 740, 130):
            draw.ellipse((px - 4, y - 4, px + 4, y + 4),
                         fill=(68, 255, 210, 190))
        for px in range(1180 + (650 - offset), 1880, 130):
            draw.ellipse((px - 4, y - 4, px + 4, y + 4),
                         fill=(68, 255, 210, 190))

    # Terminal panels
    panel = (4, 18, 38, 210)
    cyan = (54, 237, 210, 210)
    draw.rounded_rectangle((58, 80, 530, 920), radius=14,
                           fill=panel, outline=(0, 160, 185, 150), width=2)
    draw.rounded_rectangle((1390, 80, 1862, 920), radius=14,
                           fill=panel, outline=(0, 160, 185, 150), width=2)

    # Corner accents
    for box in ((58, 80, 530, 920), (1390, 80, 1862, 920)):
        x1, y1, x2, y2 = box
        draw.line((x1, y1 + 26, x1, y1), fill=(84, 255, 220, 255), width=4)
        draw.line((x1, y1, x1 + 26, y1), fill=(84, 255, 220, 255), width=4)
        draw.line((x2 - 26, y2, x2, y2), fill=(84, 255, 220, 255), width=4)
        draw.line((x2, y2 - 26, x2, y2), fill=(84, 255, 220, 255), width=4)

    draw.text((82, 108), "HRRDX://SYSTEM", font=panel_title_font,
              fill=(92, 255, 224, 255))
    draw.text((1414, 108), "SECURITY GRID", font=panel_title_font,
              fill=(92, 255, 224, 255))

    commands = [
        "hrrdx --scan --deep",
        "loading neural modules",
        "checking network vectors",
        "isolating threat surface",
        "shield: ACTIVE",
        "cipher: AES-256",
        "node: 127.0.0.1",
        "status: SECURE",
    ]
    visible = 5 + int(t * 1.1) % 4
    for n, command in enumerate(commands[:visible]):
        y = 170 + n * 58
        draw.text((82, y), "$ ", font=terminal_font,
                  fill=(0, 255, 190, 230))
        draw.text((112, y), command, font=terminal_font,
                  fill=(130, 218, 230, 220))
        if n == visible - 1 and int(t * 3) % 2 == 0:
            draw.rectangle((112 + len(command) * 15, y, 127 + len(command) * 15, y + 25),
                           fill=(90, 255, 220, 255))

    # Right panel metrics
    metrics = [
        ("SIGNAL", 72 + 18 * math.sin(t * 1.4)),
        ("SCAN", 64 + 20 * (1 + math.sin(t * 1.1)) / 2),
        ("TRACE", 88 + 8 * math.sin(t * 0.8)),
    ]
    for n, (label, value) in enumerate(metrics):
        y = 170 + n * 115
        draw.text((1414, y), label, font=small_font,
                  fill=(130, 218, 230, 220))
        draw.rounded_rectangle((1414, y + 38, 1818, y + 54),
                               radius=8, fill=(10, 45, 58, 255))
        bar = int((1818 - 1414) * min(value, 100) / 100)
        draw.rounded_rectangle((1414, y + 38, 1414 + bar, y + 54),
                               radius=8, fill=(0, 216, 170, 230))

    draw.text((1414, 540), "THREAT INDEX", font=small_font,
              fill=(130, 218, 230, 220))
    draw.text((1414, 576), "0.0002", font=font(52, bold=True),
              fill=(74, 255, 214, 255))

    # Radar scan rings
    radar_cx, radar_cy = 1638, 760
    for r, alpha in ((74, 90), (118, 65), (162, 40)):
        draw.ellipse((radar_cx-r, radar_cy-r, radar_cx+r, radar_cy+r),
                     outline=(0, 180, 200, alpha), width=2)
    for angle in range(0, 360, 30):
        rad = math.radians(angle)
        r1, r2 = 10, 162
        draw.line((radar_cx + r1 * math.cos(rad), radar_cy + r1 * math.sin(rad),
                   radar_cx + r2 * math.cos(rad), radar_cy + r2 * math.sin(rad)),
                  fill=(0, 150, 170, 35), width=1)
    sweep = t * 1.7
    sr = 158
    ex = radar_cx + sr * math.cos(sweep)
    ey = radar_cy + sr * math.sin(sweep)
    draw.line((radar_cx, radar_cy, ex, ey), fill=(54, 255, 210, 220), width=3)
    draw.ellipse((radar_cx-4, radar_cy-4, radar_cx+4, radar_cy+4),
                 fill=(160, 255, 235, 255))

    # Central shield and holographic rings
    cx, cy = W // 2, H // 2 - 10
    pulse = 1 + 0.025 * math.sin(t * 2.2)
    for r, alpha, width in ((336, 70, 2), (310, 105, 3), (278, 55, 2)):
        draw.ellipse((cx-r*pulse, cy-r*pulse, cx+r*pulse, cy+r*pulse),
                     outline=(0, 196, 230, alpha), width=width)

    for r in (250, 232):
        points = []
        for k in range(6):
            angle = math.radians(k * 60 - 90 + t * 8)
            points.append((cx + r * math.cos(angle),
                           cy + r * math.sin(angle)))
        draw.line(points + [points[0]], fill=(71, 255, 210, 150), width=3)

    # Flowing neon border
    border_offset = int(phase * 1600)
    draw.rounded_rectangle((560, 68, 1360, 1012), radius=22,
                           outline=(0, 230, 210, 70), width=3)
    for segment in range(6):
        sx = 560 + (border_offset + segment * 240) % 800
        draw.line((sx, 68, sx + 110, 68), fill=(90, 255, 225, 255), width=4)

    # Logo with controlled pulse and scanline flicker
    glow_alpha = int(55 + 20 * math.sin(t * 2.4))
    logo_layer = logo.copy()
    lw, lh = logo_layer.size
    logo_layer = logo_layer.filter(ImageFilter.GaussianBlur(0.5))
    glow_mask = logo_layer.getchannel("A")
    glow_mask = glow_mask.filter(ImageFilter.GaussianBlur(24))
    glow_img = Image.new("RGBA", logo_layer.size, (0, 255, 220, glow_alpha))
    glow_img.putalpha(glow_mask.point(lambda a: int(a * 0.55)))
    base.alpha_composite(glow_img, (cx-lw//2, cy-lh//2))
    base.alpha_composite(logo_layer, (cx-lw//2, cy-lh//2))

    # Laser scan beam
    draw = ImageDraw.Draw(base)
    beam_y = int(100 + ((phase * 940) % 940))
    draw.rectangle((548, beam_y-2, 1372, beam_y+2),
                   fill=(96, 255, 224, 210))
    draw.rectangle((548, beam_y-12, 1372, beam_y+12),
                   fill=(20, 255, 210, 18))

    # Tiny particles
    for n in range(38):
        px = int((n * 97 + t * (22 + n % 5)) % W)
        py = int((n * 233 + t * (12 + n % 7)) % H)
        alpha = 60 + int(70 * (0.5 + 0.5 * math.sin(t * 3 + n)))
        color = (92, 255, 220, alpha) if n % 3 else (180, 70, 255, alpha)
        draw.rectangle((px, py, px + 2, py + 2), fill=color)

    # RGB glitch flash, occasional and brief
    if i % 90 in (14, 15, 62):
        draw = ImageDraw.Draw(base)
        for _ in range(5):
            y = random.randint(150, 930)
            draw.rectangle((600, y, 1320, y + random.randint(2, 5)),
                           fill=(255, 0, 150, 45))

    frames.append(base.convert("RGB"))

static = frames[0].copy()
static.save(OUTPUT_DIR / "hrrdx-cyberpunk-banner-static.png",
            optimize=True)

mp4_path = OUTPUT_DIR / "hrrdx-cyberpunk-banner.mp4"
with imageio.get_writer(str(mp4_path), fps=FPS,
                        codec="libx264",
                        macro_block_size=1,
                        ffmpeg_params=[
                            "-pix_fmt", "yuv420p",
                            "-crf", "18",
                            "-preset", "medium",
                        ]) as writer:
    for frame in frames:
        writer.append_data(np.asarray(frame))

gif_path = OUTPUT_DIR / "hrrdx-cyberpunk-banner.gif"
gif_frames = [frame.quantize(colors=128, method=Image.Quantize.MEDIANCUT)
              for frame in frames[::2]]
gif_frames[0].save(
    gif_path,
    save_all=True,
    append_images=gif_frames[1:],
    duration=1000 // (FPS // 2),
    loop=0,
    optimize=True,
)

print(mp4_path)
print(gif_path)
print(OUTPUT_DIR / "hrrdx-cyberpunk-banner-static.png")
