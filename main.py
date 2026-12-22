"""One image: a cat working the night shift at a convenience store.

Draws an original flat illustration with PIL -- a sleepy orange tabby in
a shop uniform and cap, paw on the scanner at the till at 3 a.m., with
snack shelves, a drinks fridge and a night window behind it -- and
writes it to /output/entry.png (1024x1024). Falls back to ./output
when /output is not writable, e.g. a local test run.
"""

import math
import os

from PIL import Image, ImageDraw, ImageFont

S = 2  # supersampling factor; drawn at 2048, shrunk to 1024


def c(hex_color):
    h = hex_color.lstrip("#")
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


# Palette
WALL = c("#17424f")
WALL_DARK = c("#12333f")
FLOOR = c("#232a33")
CREAM = c("#fdf3e0")
TEAL = c("#0e7c86")
TEAL_DARK = c("#0a5a62")
ORANGE = c("#f2a65a")
ORANGE_DARK = c("#d9822b")
CREAM_FUR = c("#ffe8c9")
PINK = c("#f49ac1")
INK = c("#263238")
RED = c("#e84855")
YELLOW = c("#ffd166")
GREEN = c("#7bc950")
BLUE = c("#4ea8de")
PURPLE = c("#9b5de5")
WHITE = c("#ffffff")
GREY = c("#90a4ae")
DARK = c("#37474f")


def font(size, bold=True):
    names = (
        ["/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
         "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
         "/usr/share/fonts/truetype/noto/NotoSans-Bold.ttf"]
        if bold else
        ["/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
         "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf",
         "/usr/share/fonts/truetype/noto/NotoSans-Regular.ttf"]
    )
    for path in names:
        if os.path.exists(path):
            return ImageFont.truetype(path, size * S)
    return ImageFont.load_default()


class Canvas:
    """Draw in 1024-space on a supersampled image."""

    def __init__(self):
        self.img = Image.new("RGB", (1024 * S, 1024 * S), WALL)
        self.d = ImageDraw.Draw(self.img, "RGBA")

    def box(self, xy):
        return [v * S for v in xy]

    def rect(self, xy, fill, outline=None, width=1, radius=0):
        if radius:
            self.d.rounded_rectangle(self.box(xy), radius * S, fill=fill,
                                     outline=outline, width=width * S)
        else:
            self.d.rectangle(self.box(xy), fill=fill, outline=outline,
                             width=width * S)

    def ellipse(self, xy, fill, outline=None, width=1):
        self.d.ellipse(self.box(xy), fill=fill, outline=outline,
                       width=width * S)

    def circle(self, cx, cy, r, fill, outline=None, width=1):
        self.ellipse([cx - r, cy - r, cx + r, cy + r], fill, outline, width)

    def poly(self, pts, fill, outline=None, width=1):
        p = [(x * S, y * S) for x, y in pts]
        self.d.polygon(p, fill=fill)
        if outline:
            self.d.line(p + [p[0]], fill=outline, width=width * S, joint="curve")

    def line(self, pts, fill, width=3):
        p = [(x * S, y * S) for x, y in pts]
        self.d.line(p, fill=fill, width=width * S, joint="curve")

    def arc(self, xy, start, end, fill, width=3):
        self.d.arc(self.box(xy), start, end, fill=fill, width=width * S)

    def pieslice(self, xy, start, end, fill):
        self.d.pieslice(self.box(xy), start, end, fill=fill)

    def text(self, cx, cy, s, size, fill, bold=True):
        self.d.text((cx * S, cy * S), s, font=font(size, bold), fill=fill,
                    anchor="mm")


def draw_background(cv):
    # Wall with a darker lower band and a tiled floor strip.
    cv.rect([0, 0, 1024, 1024], WALL)
    cv.rect([0, 560, 1024, 1024], WALL_DARK)
    cv.rect([0, 0, 1024, 54], TEAL_DARK)
    cv.text(512, 28, "NIGHT  MART", 30, CREAM)
    # Hanging lamps (sides only; the clock hangs in the middle).
    for x in (180, 844):
        cv.line([(x, 54), (x, 92)], INK, 4)
        cv.circle(x, 130, 72, (255, 209, 102, 26))
        cv.poly([(x - 42, 128), (x + 42, 128), (x + 20, 92), (x - 20, 92)], YELLOW)
        cv.circle(x, 132, 13, CREAM)


def draw_window(cv):
    # Night window, top right: moon, stars, neon OPEN sign.
    cv.rect([716, 76, 984, 330], c("#0b1d3a"), outline=CREAM, width=6, radius=10)
    cv.line([(850, 76), (850, 330)], CREAM, 5)
    cv.circle(922, 138, 30, YELLOW)
    cv.circle(938, 128, 26, c("#0b1d3a"))
    for x, y, r in [(752, 116, 4), (796, 168, 3), (760, 216, 3),
                    (812, 108, 3), (888, 220, 4), (946, 196, 3)]:
        cv.circle(x, y, r, WHITE)
    cv.rect([736, 252, 830, 302], None, outline=PINK, width=4, radius=8)
    cv.text(783, 278, "OPEN", 24, PINK)
    cv.text(916, 278, "24H", 30, YELLOW)


def draw_shelves(cv):
    # Snack shelves, left.
    cv.rect([34, 150, 338, 610], c("#0f2e39"), radius=8)
    snack_colors = [RED, YELLOW, GREEN, BLUE, PURPLE, ORANGE, PINK, TEAL]
    for row, shelf_y in enumerate((262, 392, 522)):
        for i in range(5):
            x = 52 + i * 56
            col = snack_colors[(row * 5 + i) % len(snack_colors)]
            if row == 1:  # bottles
                cv.rect([x + 10, shelf_y - 62, x + 34, shelf_y], col, radius=7)
                cv.rect([x + 16, shelf_y - 78, x + 28, shelf_y - 60], col, radius=3)
                cv.rect([x + 10, shelf_y - 40, x + 34, shelf_y - 18], CREAM)
            elif row == 2:  # cans
                cv.rect([x + 6, shelf_y - 52, x + 40, shelf_y], col, radius=5)
                cv.rect([x + 6, shelf_y - 52, x + 40, shelf_y - 42], GREY)
                cv.circle(x + 23, shelf_y - 24, 9, CREAM)
            else:  # packets
                cv.rect([x, shelf_y - 84, x + 46, shelf_y], col, radius=5)
                cv.rect([x, shelf_y - 84, x + 46, shelf_y - 70], CREAM)
                cv.circle(x + 23, shelf_y - 38, 12, CREAM)
        cv.rect([42, shelf_y, 330, shelf_y + 12], GREY, radius=3)
    cv.rect([34, 150, 338, 186], RED, radius=8)
    cv.text(186, 169, "SNACKS", 24, WHITE)


def draw_fridge(cv):
    # Drinks fridge, right, under the window.
    cv.rect([748, 356, 984, 676], c("#d7eef5"), outline=GREY, width=5, radius=10)
    cv.rect([748, 356, 984, 396], BLUE, radius=10)
    cv.text(866, 377, "COLD DRINKS", 22, WHITE)
    drink_colors = [RED, GREEN, BLUE, ORANGE, PURPLE, YELLOW]
    for row, shelf_y in enumerate((486, 576, 656)):
        for i in range(4):
            x = 772 + i * 52
            col = drink_colors[(row * 4 + i) % len(drink_colors)]
            cv.rect([x, shelf_y - 56, x + 34, shelf_y], col, radius=8)
            cv.rect([x + 11, shelf_y - 70, x + 23, shelf_y - 54], col, radius=3)
            cv.rect([x, shelf_y - 36, x + 34, shelf_y - 16], CREAM)
        cv.line([(760, shelf_y + 4), (972, shelf_y + 4)], GREY, 4)
    cv.line([(962, 420), (962, 620)], GREY, 6)


def draw_clock(cv):
    # Wall clock showing 3:00, hung clear above the cat's cap.
    cx, cy, r = 512, 128, 47
    cv.line([(cx, 54), (cx, cy - r)], INK, 4)
    cv.circle(cx, cy, r, CREAM, outline=INK, width=6)
    for ang in range(0, 360, 30):
        a = math.radians(ang)
        cv.line([(cx + 35 * math.sin(a), cy - 35 * math.cos(a)),
                 (cx + 41 * math.sin(a), cy - 41 * math.cos(a))], INK, 4)
    cv.line([(cx, cy), (cx + 24, cy)], INK, 7)       # hour hand -> 3
    cv.line([(cx, cy), (cx, cy - 34)], INK, 5)       # minute hand -> 12
    cv.circle(cx, cy, 5, RED)


def draw_cat(cv):
    cx = 512
    # Tail curling up beside the fridge, tapering to a cream tip.
    tail = [(648, 706), (706, 664), (734, 600), (738, 528), (726, 466),
            (700, 430)]
    for (x1, y1), (x2, y2), w in zip(tail, tail[1:], (40, 38, 34, 30, 26)):
        cv.line([(x1, y1), (x2, y2)], ORANGE, w)
        cv.circle(x2, y2, w // 2, ORANGE)
    cv.circle(700, 430, 15, CREAM_FUR)
    for x, y in [(736, 564), (734, 498)]:
        cv.line([(x - 15, y + 8), (x + 15, y - 8)], ORANGE_DARK, 8)
    # Torso in a shop shirt + teal vest.
    cv.ellipse([cx - 168, 470, cx + 168, 760], ORANGE)
    cv.poly([(cx - 158, 536), (cx - 36, 496), (cx - 30, 740),
             (cx - 158, 740)], TEAL)
    cv.poly([(cx + 158, 536), (cx + 36, 496), (cx + 30, 740),
             (cx + 158, 740)], TEAL)
    cv.poly([(cx - 38, 496), (cx + 38, 496), (cx, 566)], CREAM_FUR)
    # Name tag, high on the vest where the scanning arm cannot cover it.
    cv.rect([cx + 66, 532, cx + 150, 568], WHITE, outline=INK, width=3, radius=6)
    cv.text(cx + 108, 551, "MOCHI", 21, INK)
    # Ears, poking out past the cap.
    cv.poly([(cx - 152, 364), (cx - 186, 204), (cx - 54, 280)], ORANGE)
    cv.poly([(cx + 152, 364), (cx + 186, 204), (cx + 54, 280)], ORANGE)
    cv.poly([(cx - 140, 332), (cx - 160, 240), (cx - 78, 290)], PINK)
    cv.poly([(cx + 140, 332), (cx + 160, 240), (cx + 78, 290)], PINK)
    # Head.
    cv.ellipse([cx - 172, 252, cx + 172, 560], ORANGE)
    # Forehead and cheek stripes.
    for dx in (-52, 0, 52):
        cv.line([(cx + dx, 268), (cx + dx, 312)], ORANGE_DARK, 11)
    for side in (-1, 1):
        cv.line([(cx + side * 158, 420), (cx + side * 118, 432)], ORANGE_DARK, 10)
        cv.line([(cx + side * 154, 462), (cx + side * 118, 462)], ORANGE_DARK, 10)
    # Cream muzzle.
    cv.ellipse([cx - 86, 428, cx + 86, 548], CREAM_FUR)
    # Sleepy half-closed eyes with heavy lids and tired brows.
    for side in (-1, 1):
        ex = cx + side * 78
        cv.ellipse([ex - 30, 378, ex + 30, 424], WHITE)
        cv.circle(ex, 404, 13, INK)
        cv.circle(ex + 4, 399, 4, WHITE)
        cv.pieslice([ex - 32, 374, ex + 32, 428], 180, 360, ORANGE)
        cv.arc([ex - 32, 374, ex + 32, 428], 180, 360, ORANGE_DARK, 6)
        cv.line([(ex - 30, 356), (ex + 28, 366)], ORANGE_DARK, 9)
    # Nose and small flat mouth.
    cv.poly([(cx - 16, 462), (cx + 16, 462), (cx, 482)], PINK)
    cv.line([(cx, 482), (cx, 494)], INK, 4)
    cv.arc([cx - 34, 478, cx, 510], 20, 160, INK, 5)
    cv.arc([cx, 478, cx + 34, 510], 20, 160, INK, 5)
    # Whiskers, kept inside the head's silhouette.
    for side in (-1, 1):
        for dy, tilt in ((-8, -12), (8, 0), (24, 12)):
            cv.line([(cx + side * 60, 478 + dy),
                     (cx + side * 168, 478 + dy + tilt)], CREAM, 4)
    # Shop cap with brim.
    cv.pieslice([cx - 150, 196, cx + 150, 392], 180, 360, TEAL)
    cv.rect([cx - 150, 288, cx + 150, 306], TEAL_DARK)
    cv.ellipse([cx - 108, 292, cx + 108, 332], TEAL_DARK)
    cv.circle(cx, 300, 17, YELLOW)
    cv.text(cx, 301, "N", 22, TEAL_DARK)


def draw_counter(cv):
    # Counter front and top.
    cv.rect([0, 692, 1024, 1024], c("#5d4037"))
    cv.rect([0, 692, 1024, 716], c("#795548"))
    for x in range(64, 1024, 128):
        cv.line([(x, 730), (x, 1000)], c("#4e342e"), 5)
    cv.rect([0, 650, 1024, 696], c("#d7ccc8"), radius=6)
    cv.rect([0, 650, 1024, 664], WHITE, radius=6)
    # Centre sign on the counter front: paw print + one short line.
    cv.rect([332, 780, 692, 940], CREAM, outline=c("#4e342e"), width=5, radius=18)
    cv.ellipse([476, 826, 548, 886], TEAL)
    for dx, dy in [(-52, -26), (-18, -40), (18, -40), (52, -26)]:
        cv.ellipse([512 + dx - 15, 840 + dy - 19, 512 + dx + 15, 840 + dy + 19], TEAL)
    cv.text(512, 916, "OPEN ALL NIGHT", 25, TEAL_DARK)
    # Side posters: an onigiri and a coffee cup, no words needed.
    cv.rect([92, 786, 252, 934], c("#fff8e1"), outline=c("#4e342e"), width=4, radius=10)
    cv.poly([(172, 818), (230, 906), (114, 906)], WHITE, outline=INK, width=4)
    cv.rect([146, 866, 198, 906], c("#2e7d32"))
    for x, y in [(158, 848), (186, 848), (172, 832)]:
        cv.circle(x, y, 4, GREY)
    cv.rect([772, 786, 932, 934], c("#fff8e1"), outline=c("#4e342e"), width=4, radius=10)
    cv.line([(868, 802), (848, 848)], TEAL, 10)
    cv.poly([(812, 840), (892, 840), (882, 910), (822, 910)], RED)
    cv.rect([806, 822, 898, 844], GREY, radius=6)
    cv.rect([818, 862, 886, 886], CREAM)


def draw_till_and_items(cv):
    # Register on the left of the counter.
    cv.rect([96, 548, 316, 656], DARK, radius=10)
    cv.rect([116, 500, 296, 566], DARK, radius=8)
    cv.rect([128, 512, 284, 554], c("#b9f6ca"), radius=5)
    cv.text(206, 534, "TOTAL 12.50", 20, INK)
    # A receipt curling out of the register's side.
    cv.poly([(302, 552), (334, 552), (340, 626), (324, 610), (314, 628),
             (306, 610)], WHITE, outline=GREY, width=3)
    for i in range(4):
        cv.line([(312, 570 + i * 13), (330, 570 + i * 13)], GREY, 3)
    for r in range(3):
        for col_i in range(5):
            x = 118 + col_i * 38
            y = 574 + r * 26
            cv.rect([x, y, x + 28, y + 18],
                    [GREY, GREY, YELLOW, GREY, RED][col_i], radius=4)
    # Items waiting to be scanned: noodle cup, milk carton, fish can.
    cv.poly([(424, 586), (492, 586), (482, 656), (434, 656)], RED)
    cv.ellipse([424, 574, 492, 598], CREAM)
    cv.text(458, 624, "RAMEN", 17, WHITE)
    cv.rect([512, 566, 572, 656], WHITE, outline=GREY, width=3)
    cv.poly([(512, 566), (542, 540), (572, 566)], BLUE)
    cv.rect([512, 600, 572, 632], BLUE)
    cv.text(542, 617, "MILK", 17, WHITE)
    # Fish can at the far end of the till, clear of both paws.
    cv.rect([24, 606, 88, 656], BLUE, radius=6)
    cv.ellipse([24, 596, 88, 618], GREY)
    cv.ellipse([36, 626, 68, 646], WHITE)
    cv.poly([(66, 636), (80, 627), (80, 645)], WHITE)
    cv.circle(44, 633, 3, INK)
    # Scanner pad on the right, wider than the paw that rests on it.
    cv.rect([682, 618, 884, 664], DARK, radius=8)
    cv.rect([698, 627, 868, 655], RED, radius=5)
    for x in range(708, 868, 18):
        cv.line([(x, 629), (x, 653)], c("#ff8a80"), 4)
    # A shopping basket waiting at the far end of the counter.
    cv.arc([900, 540, 968, 612], 180, 360, TEAL_DARK, 7)
    cv.rect([922, 552, 946, 596], GREEN, radius=6)
    cv.rect([928, 538, 940, 556], GREEN, radius=3)
    cv.poly([(896, 596), (972, 596), (960, 656), (908, 656)], TEAL)
    cv.rect([890, 584, 978, 602], TEAL_DARK, radius=6)
    for x in (916, 934, 952):
        cv.line([(x, 606), (x - 4, 648)], TEAL_DARK, 5)


def draw_paws(cv):
    # Left paw draped tiredly over the counter edge, toes hanging down.
    cv.line([(404, 592), (368, 664)], ORANGE, 50)
    cv.circle(404, 592, 25, ORANGE)
    cv.ellipse([316, 648, 420, 724], ORANGE)
    for dx in (-28, 0, 28):
        cv.line([(368 + dx, 690), (368 + dx, 714)], ORANGE_DARK, 5)
    # Right arm reaching low to the scanner, clear of the name tag.
    cv.line([(632, 622), (736, 634)], ORANGE, 48)
    cv.circle(632, 622, 24, ORANGE)
    cv.ellipse([716, 602, 836, 660], ORANGE)
    for dx in (-30, 0, 30):
        cv.line([(776 + dx, 618), (776 + dx, 644)], ORANGE_DARK, 5)
    # A thin red glow line where the paw meets the scanner glass.
    cv.line([(700, 656), (868, 656)], (255, 138, 128, 200), 5)


def build():
    cv = Canvas()
    draw_background(cv)
    draw_window(cv)
    draw_shelves(cv)
    draw_fridge(cv)
    draw_clock(cv)
    draw_cat(cv)
    draw_counter(cv)
    draw_till_and_items(cv)
    draw_paws(cv)
    img = cv.img.resize((1024, 1024), Image.LANCZOS)
    return img


def output_path():
    try:
        os.makedirs("/output", exist_ok=True)
        probe = "/output/.write-probe"
        with open(probe, "w", encoding="utf-8") as fh:
            fh.write("ok")
        os.remove(probe)
        return "/output/entry.png"
    except OSError:
        os.makedirs("output", exist_ok=True)
        return os.path.join("output", "entry.png")


def main():
    img = build()
    path = output_path()
    img.save(path, "PNG", optimize=True)
    print(f"wrote {img.size[0]}x{img.size[1]} PNG "
          f"({os.path.getsize(path)} bytes) to {path}")


if __name__ == "__main__":
    main()
