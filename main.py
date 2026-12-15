# Golden Retriever Sofa Cushion Contest entry.
# The whole gag: one proud golden planted in the crater of a burst cushion.
# He sits dead centre, chest out, chin up, as if enthroned on the evidence.
# White fluff drifts over the sofa arms, the rug and his own head.
# A tuft still hangs from the corner of his mouth, which he ignores.
# His eyes are serenely half closed; smug innocence beats a guilty stare.
# The speech bubble asks "WHAT CUSHION?" so the denial lands at a glance.
# Torn teal fabric flaps peel back from the exploded middle seat.
# A loose spring and flying buttons sell that the cushion truly burst.
# The two side cushions stay neat, making the middle wreck funnier.
# A tilted picture frame hints the explosion shook the whole room.
# Palette is deliberately small: teal sofa, golden dog, cream wall, white fluff.
# Bold dark-brown outlines keep every shape readable as a thumbnail.
# Front paws rest primly together on the fluff mound like a portrait pose.
# The tail curls out sideways, wagging through a drift of stuffing.
# Everything is drawn with plain geometry on a raw pixel buffer.
# No image library is used; the PNG is encoded by hand with zlib.
# Output is a single 1024x1024 picture written to /output/entry.png.
import math, os, struct, zlib

W = H = 1024
px = bytearray(W * H * 3)
INK = (58, 36, 24)

def put(x, y, c):
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3
        px[i:i+3] = bytes(c)

def rect(x0, y0, x1, y1, c):
    for y in range(max(0, y0), min(H, y1)):
        base = y * W * 3
        for x in range(max(0, x0), min(W, x1)):
            i = base + x * 3
            px[i:i+3] = bytes(c)

def ellipse(cx, cy, rx, ry, c, outline=None, ow=7):
    for y in range(int(cy-ry-ow), int(cy+ry+ow+1)):
        for x in range(int(cx-rx-ow), int(cx+rx+ow+1)):
            d = ((x-cx)/rx)**2 + ((y-cy)/ry)**2
            if d <= 1.0:
                put(x, y, c)
            elif outline and d <= ((rx+ow)/rx)**2 and ((x-cx)/(rx+ow))**2 + ((y-cy)/(ry+ow))**2 <= 1.0:
                put(x, y, outline)

def circle(cx, cy, r, c, outline=None, ow=6):
    ellipse(cx, cy, r, r, c, outline, ow)

def line(x0, y0, x1, y1, c, w=8):
    pad = w + 2
    dx, dy = x1-x0, y1-y0
    L2 = dx*dx + dy*dy or 1
    for y in range(min(y0, y1)-pad, max(y0, y1)+pad+1):
        for x in range(min(x0, x1)-pad, max(x0, x1)+pad+1):
            t = max(0.0, min(1.0, ((x-x0)*dx + (y-y0)*dy) / L2))
            if (x-(x0+t*dx))**2 + (y-(y0+t*dy))**2 <= (w/2)**2:
                put(x, y, c)

def poly(pts, c, outline=None, ow=7):
    xs = [p[0] for p in pts]; ys = [p[1] for p in pts]
    for y in range(min(ys), max(ys)+1):
        for x in range(min(xs), max(xs)+1):
            inside = False
            j = len(pts) - 1
            for i in range(len(pts)):
                xi, yi = pts[i]; xj, yj = pts[j]
                if (yi > y) != (yj > y) and x < (xj-xi)*(y-yi)/(yj-yi)+xi:
                    inside = not inside
                j = i
            if inside:
                put(x, y, c)
    if outline:
        for i in range(len(pts)):
            a = pts[i]; b = pts[(i+1) % len(pts)]
            line(a[0], a[1], b[0], b[1], outline, ow)

def rrect(x0, y0, x1, y1, r, c, outline=None, ow=8):
    if outline:
        rrect(x0-ow, y0-ow, x1+ow, y1+ow, r+ow, outline)
    rect(x0+r, y0, x1-r, y1, c); rect(x0, y0+r, x1, y1-r, c)
    for cx, cy in [(x0+r, y0+r), (x1-r, y0+r), (x0+r, y1-r), (x1-r, y1-r)]:
        circle(cx, cy, r, c)

def fluff(cx, cy, s=1.0):
    # one cloud of stuffing: overlapping white puffs, soft grey underside
    for dx, dy, r in [(-42, 8, 34), (0, -14, 44), (44, 8, 36), (-18, 16, 36), (22, 16, 34)]:
        circle(int(cx+dx*s), int(cy+dy*s)+5, int(r*s), (205, 212, 218))
    for dx, dy, r in [(-42, 8, 34), (0, -14, 44), (44, 8, 36), (-18, 16, 36), (22, 16, 34)]:
        circle(int(cx+dx*s), int(cy+dy*s), int(r*s), (255, 253, 248))

FONT = {
 'W': ["10001","10001","10001","10101","10101","11011","10001"],
 'H': ["10001","10001","10001","11111","10001","10001","10001"],
 'A': ["01110","10001","10001","11111","10001","10001","10001"],
 'T': ["11111","00100","00100","00100","00100","00100","00100"],
 'C': ["01110","10001","10000","10000","10000","10001","01110"],
 'U': ["10001","10001","10001","10001","10001","10001","01110"],
 'S': ["01111","10000","10000","01110","00001","00001","11110"],
 'I': ["11111","00100","00100","00100","00100","00100","11111"],
 'O': ["01110","10001","10001","10001","10001","10001","01110"],
 'N': ["10001","11001","10101","10011","10001","10001","10001"],
 '?': ["01110","10001","00001","00110","00100","00000","00100"],
 ' ': ["00000"]*7,
}
def text(cx, cy, s, scale=9, c=INK):
    w = len(s) * 6 * scale - scale
    x = cx - w // 2
    for ch in s:
        g = FONT[ch]
        for ry, row in enumerate(g):
            for rx, bit in enumerate(row):
                if bit == '1':
                    rect(x+rx*scale, cy+ry*scale, x+(rx+1)*scale, cy+(ry+1)*scale, c)
        x += 6 * scale

# --- room ---
rect(0, 0, W, 770, (247, 231, 195))          # cream wall
rect(0, 770, W, H, (196, 132, 84))           # floor
for x in range(-200, W, 170):
    line(x, H, x+260, 770, (172, 110, 66), 5)
ellipse(512, 905, 430, 95, (176, 70, 60), INK, 6)   # rug
ellipse(512, 905, 350, 68, (198, 92, 76))

# tilted picture frame, shaken by the blast
poly([(92, 96), (300, 66), (322, 240), (112, 272)], (255, 250, 235), INK, 10)
poly([(122, 122), (278, 98), (294, 220), (138, 246)], (168, 205, 220))
circle(208, 168, 34, (240, 178, 84), INK, 5)  # little dog portrait inside
ellipse(178, 150, 16, 30, (201, 122, 36)); ellipse(238, 150, 16, 30, (201, 122, 36))
circle(196, 162, 5, INK); circle(220, 162, 5, INK); ellipse(208, 182, 10, 7, INK)

# --- sofa ---
TEAL = (23, 126, 122); TEAL_D = (15, 96, 96); TEAL_L = (42, 152, 146)
rrect(120, 300, 904, 660, 70, TEAL, INK, 9)               # back
for x in (300, 512, 724):                                  # back tuft buttons
    circle(x, 430, 11, TEAL_D, INK, 4)
rrect(150, 600, 874, 812, 40, TEAL_D, INK, 9)              # seat base
# neat side cushions
poly([(196, 596), (392, 578), (404, 690), (210, 706)], TEAL_L, INK, 8)
poly([(632, 578), (828, 596), (814, 706), (620, 690)], TEAL_L, INK, 8)
# exploded middle: torn flaps peeling outward
poly([(404, 690), (430, 560), (486, 640), (512, 700)], TEAL_D, INK, 7)
poly([(620, 690), (594, 560), (538, 640), (512, 700)], TEAL_D, INK, 7)
poly([(420, 706), (512, 646), (604, 706), (560, 742), (464, 742)], (12, 74, 74), INK, 7)
# popped spring, left of the crater
pts = [(352 + (26 if i % 2 else -6), 640 - i*22) for i in range(6)]
for a, b in zip(pts, pts[1:]):
    line(a[0], a[1], b[0], b[1], (90, 90, 96), 9)
circle(pts[-1][0], pts[-1][1]-16, 15, (214, 64, 54), INK, 5)  # flying button on spring
circle(676, 500, 14, (214, 64, 54), INK, 5)                   # another button mid-air
circle(330, 452, 12, (240, 190, 60), INK, 5)

# fluff mound in the crater, behind the dog, spilling out both sides
fluff(512, 668, 2.1); fluff(392, 640, 1.3); fluff(636, 640, 1.3)
fluff(512, 600, 1.5); fluff(300, 636, 1.15); fluff(724, 636, 1.15)
# torn fabric flaps jutting out past the dog so the burst seat reads clearly
poly([(392, 700), (252, 612), (330, 668), (238, 700), (360, 736)], TEAL_D, INK, 7)
poly([(632, 700), (772, 612), (694, 668), (786, 700), (664, 736)], TEAL_D, INK, 7)
poly([(360, 736), (300, 780), (420, 770)], (12, 74, 74), INK, 6)
poly([(664, 736), (724, 780), (604, 770)], (12, 74, 74), INK, 6)
for x0, y0, x1, y1 in [(330, 668, 286, 640), (694, 668, 738, 640),
                       (300, 706, 258, 700), (724, 706, 766, 700)]:
    line(x0, y0, x1, y1, (255, 253, 248), 4)   # ripped seam stitching
fluff(316, 600, 0.8); fluff(708, 600, 0.8)

# --- the golden, enthroned ---
GOLD = (232, 163, 61); GOLD_D = (201, 122, 36); CREAM = (255, 236, 198)
# tail sweeping right through the fluff
for i in range(9):
    t = i / 8
    circle(int(650 + 150*t), int(760 - 70*math.sin(t*2.2)), int(42 - 12*t), GOLD_D)
fluff(800, 716, 0.9)
ellipse(392, 742, 92, 62, GOLD, INK, 8)        # hind legs splayed
ellipse(632, 742, 92, 62, GOLD, INK, 8)
ellipse(512, 612, 168, 196, GOLD, INK, 9)      # proud chest-out body
ellipse(512, 650, 104, 142, CREAM)             # cream chest
ellipse(452, 730, 40, 92, GOLD, INK, 8)        # front legs, primly together
ellipse(572, 730, 40, 92, GOLD, INK, 8)
ellipse(448, 826, 56, 30, CREAM, INK, 7)       # paws on the fluff
ellipse(576, 826, 56, 30, CREAM, INK, 7)
for x in (430, 452, 558, 580):
    line(x, 812, x, 834, INK, 5)

# head, chin high
ellipse(382, 392, 52, 118, GOLD_D, INK, 8)     # long retriever ears
ellipse(642, 392, 52, 118, GOLD_D, INK, 8)
circle(512, 368, 148, GOLD, INK, 9)
ellipse(512, 268, 92, 52, (244, 188, 96))      # forehead highlight
ellipse(512, 444, 88, 62, CREAM, INK, 7)       # muzzle
ellipse(512, 420, 34, 24, (40, 28, 24))        # nose
circle(500, 412, 9, (255, 255, 255))
line(512, 444, 512, 466, INK, 7)
# smug little smile, one corner lifted higher
for i in range(21):
    t = i / 20
    x = 462 + 100*t
    y = 466 + 20*math.sin(t*math.pi) - 12*t
    circle(int(x), int(y), 6, INK)
# serene half-closed eyes: calm arcs, brows raised in innocence
for cx in (448, 576):
    for i in range(21):
        t = i / 20
        x = cx - 34 + 68*t
        y = 356 + 16*math.sin(t*math.pi)
        circle(int(x), int(y), 7, INK)
    line(cx-36, 312, cx+30, 300, GOLD_D, 10)   # raised brow
circle(416, 424, 24, (244, 150, 110))          # cheek blush
circle(608, 424, 24, (244, 150, 110))
fluff(512, 222, 0.85)                          # fluff hat he pretends is not there
fluff(596, 478, 0.42)                          # tuft hanging from mouth corner

# --- fluff everywhere else ---
fluff(168, 560, 1.0); fluff(856, 560, 1.0)     # on the sofa arms (drawn next)
rrect(72, 470, 238, 800, 56, TEAL, INK, 9)     # arms over seat edges
rrect(786, 470, 952, 800, 56, TEAL, INK, 9)
ellipse(155, 486, 84, 40, TEAL_L, INK, 7)
ellipse(869, 486, 84, 40, TEAL_L, INK, 7)
fluff(155, 452, 0.95); fluff(869, 452, 0.95)   # drifts on both arms
fluff(250, 872, 1.25); fluff(776, 884, 1.35)   # floor drifts
fluff(512, 928, 1.5)
fluff(120, 940, 0.9); fluff(912, 952, 0.95)
for cx, cy, s in [(250, 300, .45), (760, 300, .5), (660, 180, .4),
                  (330, 170, .38), (880, 330, .45), (140, 380, .4),
                  (700, 420, .35), (300, 500, .35)]:
    fluff(cx, cy, s)                           # fluff still floating in the air

# --- speech bubble: the denial ---
poly([(660, 210), (596, 300), (724, 238)], (255, 255, 255), INK, 7)
ellipse(730, 132, 232, 108, (255, 255, 255), INK, 9)
text(730, 62, "WHAT", 10)
text(730, 148, "CUSHION?", 7)

# --- encode PNG by hand ---
def chunk(tag, data):
    return struct.pack(">I", len(data)) + tag + data + struct.pack(">I", zlib.crc32(tag + data) & 0xffffffff)

raw = b"".join(b"\x00" + bytes(px[y*W*3:(y+1)*W*3]) for y in range(H))
png = (b"\x89PNG\r\n\x1a\n"
       + chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0))
       + chunk(b"IDAT", zlib.compress(raw, 9))
       + chunk(b"IEND", b""))
out = "/output/entry.png" if os.path.isdir("/output") else "entry.png"
with open(out, "wb") as f:
    f.write(png)
print(out, len(png))
