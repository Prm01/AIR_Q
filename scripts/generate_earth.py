from PIL import Image, ImageDraw, ImageFilter, ImageFont
import math, random, os
from pathlib import Path

OUT = Path(__file__).resolve().parents[1] / "assets"
OUT.mkdir(exist_ok=True)

W, H = 1920, 1080
CX, CY = W // 2, H // 2 + 60
R = 420

img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
draw = ImageDraw.Draw(img)

# ── Stars ──
random.seed(42)
for _ in range(600):
    x = random.randint(0, W)
    y = random.randint(0, H)
    r = random.uniform(0.5, 2.5)
    a = int(random.uniform(60, 200))
    draw.ellipse([x - r, y - r, x + r, y + r], fill=(255, 255, 255, a))

# ── Atmosphere glow ──
glow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
gdraw = ImageDraw.Draw(glow)
for i in range(80, 0, -1):
    a = max(0, int(20 * (1 - i / 80)))
    gdraw.ellipse([CX - R - i, CY - R - i, CX + R + i, CY + R + i],
                  fill=(0, 150, 255, a))
glow = glow.filter(ImageFilter.GaussianBlur(radius=30))
img = Image.alpha_composite(img, glow)

# ── Globe base ──
globe = Image.new("RGBA", (W, H), (0, 0, 0, 0))
gdraw = ImageDraw.Draw(globe)
gdraw.ellipse([CX - R, CY - R, CX + R, CY + R], fill=(0, 80, 180, 220))

# ── Continents (abstract shapes) ──
continents = [
    # North America
    [(CX-200, CY-180), (CX-120, CY-200), (CX-60, CY-150), (CX-80, CY-80),
     (CX-140, CY-60), (CX-180, CY-100), (CX-220, CY-140)],
    # South America
    [(CX-120, CY-40), (CX-70, CY-30), (CX-60, CY+60), (CX-80, CY+120),
     (CX-120, CY+100), (CX-140, CY+20)],
    # Europe
    [(CX+60, CY-180), (CX+120, CY-190), (CX+160, CY-160), (CX+140, CY-120),
     (CX+80, CY-110), (CX+40, CY-140)],
    # Africa
    [(CX+40, CY-80), (CX+100, CY-90), (CX+140, CY-40), (CX+150, CY+40),
     (CX+120, CY+100), (CX+60, CY+80), (CX+30, CY+20)],
    # Asia
    [(CX+100, CY-180), (CX+200, CY-200), (CX+280, CY-160), (CX+300, CY-80),
     (CX+260, CY-20), (CX+200, CY-20), (CX+160, CY-60), (CX+120, CY-100)],
    # India (highlighted)
    [(CX+120, CY-60), (CX+160, CY-70), (CX+180, CY-30), (CX+170, CY+10),
     (CX+140, CY+20), (CX+110, CY-10)],
    # Australia
    [(CX+220, CY+80), (CX+280, CY+70), (CX+300, CY+110), (CX+270, CY+150),
     (CX+220, CY+130)],
]

for cont in continents:
    pts = []
    for x, y in cont:
        dx = x - CX; dy = y - CY
        dist = math.sqrt(dx*dx + dy*dy)
        if dist > R * 0.85:
            scale = R * 0.83 / dist
            x = int(CX + dx * scale)
            y = int(CY + dy * scale)
        pts.append((x, y))
    if len(pts) >= 3:
        gdraw.polygon(pts, fill=(0, 160, 80, 200))
        gdraw.polygon(pts, fill=(0, 200, 100, 120))

# ── India highlight (brighter) ──
india_pts = [(CX+120, CY-60), (CX+160, CY-70), (CX+180, CY-30),
             (CX+170, CY+10), (CX+140, CY+20), (CX+110, CY-10)]
gdraw.polygon(india_pts, fill=(255, 180, 0, 180))

# ── Grid lines (latitude / longitude) ──
for lat in range(-60, 90, 30):
    angle = lat * math.pi / 180
    rr = R * abs(math.cos(angle))
    yy = CY - R * math.sin(angle)
    a = max(0, int(60 * (1 - abs(lat) / 90)))
    gdraw.ellipse([CX - rr, yy - 1, CX + rr, yy + 1], fill=(100, 200, 255, a))

for lon in range(0, 360, 30):
    a = 40
    angle = lon * math.pi / 180
    gdraw.line([CX + int(R*0.85*math.cos(angle)), CY + int(R*0.85*math.sin(angle)),
                CX + int(R*math.cos(angle)), CY + int(R*math.sin(angle))],
               fill=(100, 200, 255, a))

# ── Highlight ring ──
gdraw.ellipse([CX-R-3, CY-R-3, CX+R+3, CY+R+3], outline=(0, 200, 255, 120), width=2)
gdraw.ellipse([CX-R-8, CY-R-8, CX+R+8, CY+R+8], outline=(0, 200, 255, 40), width=1)

globe = globe.filter(ImageFilter.GaussianBlur(radius=1))
img = Image.alpha_composite(img, globe)

# ── Scan line overlay (watermark feel) ──
for y in range(0, H, 4):
    draw.line([(0, y), (W, y)], fill=(255, 255, 255, 3))

# ── Corner vignette ──
vignette = Image.new("RGBA", (W, H), (0, 0, 0, 0))
vdraw = ImageDraw.Draw(vignette)
for i in range(400, 0, -1):
    a = max(0, int(60 * (1 - i / 400)))
    vdraw.ellipse([-i, -i, W+i, H+i], fill=(0, 0, 0, a))
img = Image.alpha_composite(img, vignette)

# ── Save ──
out_path = OUT / "earth_bg.png"
img.save(out_path, "PNG")
print(f"Saved: {out_path} ({out_path.stat().st_size // 1024} KB)")
