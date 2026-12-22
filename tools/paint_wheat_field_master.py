"""Paint the master PNG for the wheat-field mission icon.

The output is art_src/interface/missions/source/ruthenian_wheat_field.png, which
tools/build_core_ruthenia_icons.py --missions-only turns into
gfx/interface/missions/rip_gfx_mission_ruthenian_wheat_field_icon.dds.
The painting is deterministic (fixed seeds), so re-running reproduces the master.

    python -B tools/paint_wheat_field_master.py
"""
import math
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter
rng = np.random.default_rng(1648)
W, H = 1215, 1295
def noise(shape, scale, octaves=4, seed=0):
    r = np.random.default_rng(seed); out = np.zeros(shape, np.float32); amp=1; tot=0
    for o in range(octaves):
        s = max(2, int(scale*(2**o)))
        n = r.random((s, s)).astype(np.float32)
        img = Image.fromarray((n*255).astype(np.uint8)).resize((shape[1], shape[0]), Image.BICUBIC)
        out += amp*np.asarray(img, np.float32)/255; tot+=amp; amp*=0.5
    return out/tot
y, x = np.mgrid[0:H, 0:W].astype(np.float32)
hz = int(H*0.42)
# --- sky
t = np.clip(y/hz, 0, 1)[..., None]
top = np.array([88,124,158]); low=np.array([226,206,160])
sky = top + (low-top)*t**1.3
cn = noise((H,W), 2.5, 5, 7)
cloud = np.clip((cn-0.50)*3.2, 0, 1) * np.clip(1.2 - t[...,0]*1.1, 0, 1)
cloud = np.asarray(Image.fromarray((cloud*255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(14)),np.float32)/255
lit = np.array([244,234,212]); shd = np.array([170,164,160])
cs = np.clip((noise((H,W),5,3,9)-0.35)*1.6,0,1)
ccol = lit*(1-cs[...,None]*0.55) + shd*(cs[...,None]*0.55)
img = sky*(1-cloud[...,None]) + ccol*cloud[...,None]
# distant hills
hill = hz - 26 - 16*np.sin(x/W*3.1+0.6) - 9*np.sin(x/W*9+2)
m = (y > hill) & (y <= hz)
img[m] = img[m]*0.35 + np.array([128,140,124])*0.65
# treeline (dark green, uneven)
tree = hz - 4 - 26*np.clip(noise((1,W),30,3,11)[0]-0.35,0,1)*2
m = (y > tree) & (y <= hz+2)
img[m] = np.array([58,72,50]) + 22*noise((H,W),40,2,4)[m][...,None]
# --- field
fy = np.clip((y-hz)/(H-hz), 0, 1)
gold_far = np.array([222,190,108]); gold_near=np.array([186,130,46])
field = gold_far + (gold_near-gold_far)*fy[...,None]**0.8
vx = W*0.40
ang = (x-vx)/np.maximum(y-hz+2,2)
rows = 0.5+0.5*np.sin(ang*26)
fn = noise((H,W), 10, 4, 21)
field = field*(0.90+0.10*rows[...,None])*(0.90+0.2*fn[...,None])
light = np.exp(-((fy-0.22)/0.16)**2)
field += light[...,None]*np.array([26,20,4])
fm = y > hz
img[fm] = field[fm]
d = Image.fromarray(np.clip(img,0,255).astype(np.uint8)); dr = ImageDraw.Draw(d)
# field strokes
for i in range(30000):
    py = rng.uniform(hz+2, H); f = (py-hz)/(H-hz)
    px = rng.uniform(0, W)
    L = 3 + 34*f**1.5; wdt = max(1, int(1+4*f))
    base = np.array(d.getpixel((int(px)%W, min(int(py),H-1))), np.float32)
    c = tuple(int(v) for v in np.clip(base*rng.uniform(0.82,1.16) + rng.normal(0,5,3),0,255))
    a = rng.normal(0.05, 0.16)
    dr.line([(px,py),(px+L*math.sin(a), py-L*math.cos(a))], fill=c, width=wdt)
# --- hut sitting on the field just below the horizon, right third
hx, hy = 900, hz+22
dr.polygon([(hx-58,hy),(hx-58,hy-40),(hx+58,hy-40),(hx+58,hy)], fill=(222,212,186))
dr.polygon([(hx-58,hy),(hx+58,hy),(hx+58,hy-4),(hx-58,hy-4)], fill=(150,130,96))
dr.polygon([(hx-78,hy-36),(hx-30,hy-92),(hx+30,hy-92),(hx+78,hy-36)], fill=(140,108,58))
dr.polygon([(hx-78,hy-36),(hx-30,hy-92),(hx-22,hy-92),(hx-60,hy-36)], fill=(170,134,74))
dr.rectangle([hx-34, hy-28, hx-16, hy-12], fill=(70,82,92))
dr.rectangle([hx+12, hy-28, hx+30, hy-12], fill=(70,82,92))
# pear tree next to it
for k in range(120):
    a = rng.uniform(0, 2*math.pi); r = rng.uniform(0, 42)
    cx, cy = hx+110+r*math.cos(a), hy-78+r*0.8*math.sin(a)
    g = int(rng.uniform(52,88)); dr.ellipse([cx-9,cy-7,cx+9,cy+7], fill=(g-8, g+14, g-18))
dr.line([(hx+110,hy),(hx+110,hy-50)], fill=(70,52,34), width=7)
# --- stooks (kopy)
def stook(cx, by, s):
    sh = s*150
    dr.ellipse([cx-60*s, by-8*s, cx+80*s, by+12*s], fill=(118,84,36))
    for k in range(-5, 6):
        lean = k*0.13
        bx0 = cx + k*11*s
        tx, ty = cx + k*2.5*s, by - sh
        shade = 1.0 - 0.06*(k+5)  # light from the left
        col = (int(214*shade), int(168*shade), int(78*shade))
        dr.polygon([(bx0-11*s, by), (tx-5*s, ty), (tx+5*s, ty), (bx0+11*s, by)], fill=col)
        dr.line([(bx0, by), (tx, ty)], fill=(int(160*shade), int(118*shade), 48), width=max(1,int(2*s)))
    dr.line([(cx-48*s, by-sh*0.45),(cx+48*s, by-sh*0.45)], fill=(112,80,38), width=max(2,int(7*s)))
    # capping sheaf with ears hanging down
    for k in range(-7, 8):
        ex, ey = cx + k*9*s, by - sh - 6*s + abs(k)*5*s
        dr.line([(cx, by-sh-26*s), (ex, ey+20*s)], fill=(206,160,72), width=max(1,int(5*s)))
        dr.ellipse([ex-6*s, ey+10*s, ex+6*s, ey+34*s], fill=(228,186,92))
for cx, by, s in [(170,hz+64,0.24),(470,hz+56,0.20),(660,hz+92,0.33),(250,hz+150,0.50),(1010,hz+140,0.46)]:
    stook(cx, by, s)
# --- foreground ears
for i in range(90):
    bx = rng.uniform(-40, W+40); byy = H+30
    h = rng.uniform(240, 460); a = rng.normal(0.04,0.14)
    tx, ty = bx+h*math.sin(a), byy-h*math.cos(a)
    stem = (int(rng.uniform(120,160)), int(rng.uniform(88,116)), 40)
    dr.line([(bx,byy),(tx,ty)], fill=stem, width=int(rng.uniform(5,8)))
    gl = rng.uniform(0.9,1.1)
    for g in range(10):
        gx = tx - (g*12)*math.sin(a); gy = ty + g*12*math.cos(a)
        gx, gy = tx + (gx-tx), ty - (gy-ty)  # grow upward from stem top
        for sgn in (-1,1):
            col = (int(222*gl), int(170*gl), 70)
            dr.ellipse([gx+sgn*8-8, gy-13, gx+sgn*8+8, gy+13], fill=col, outline=(150,104,40))
        if g % 2 == 0:
            for sgn in (-1,1):
                dr.line([(gx+sgn*9,gy-6),(gx+sgn*24+rng.normal(0,4),gy-60)], fill=(236,206,130), width=2)
d = d.filter(ImageFilter.GaussianBlur(1.0))
arr = np.asarray(d, np.float32)
vig = 1 - 0.24*(((x-W/2)/(W/2))**2 + ((y-H/2)/(H/2))**2)
arr = arr*vig[...,None]*np.array([1.02,1.0,0.95])
OUT = Path(__file__).resolve().parent.parent / "art_src/interface/missions/source/ruthenian_wheat_field.png"
Image.fromarray(np.clip(arr,0,255).astype(np.uint8)).save(OUT)
print(f"wrote {OUT}")
