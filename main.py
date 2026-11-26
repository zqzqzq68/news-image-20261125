#!/usr/bin/env python3
"""Draw one 1024x1024 front page summing up the world news of
Wednesday 25 November 2026 and write it to /output/entry.png.

No network, no randomness, no clock: the same input always produces
the same bytes. Run with:  python3 main.py
"""

import os

from PIL import Image, ImageDraw, ImageFont

WIDTH = 1024
HEIGHT = 1024
OUT_PATH = "/output/entry.png"

PAPER = (247, 243, 232)
INK = (20, 20, 20)
NAVY = (20, 36, 62)
NAVY_LIGHT = (38, 62, 96)
GOLD = (176, 141, 60)
RULE = (120, 110, 88)
MUTED = (92, 86, 72)
CARD = (255, 253, 246)
RED = (158, 32, 28)
WHITE = (255, 255, 255)

SERIF_BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
SERIF = "/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf"
SANS = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
SANS_BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"


def font(path, size):
    return ImageFont.truetype(path, size)


def wrap(draw, text, fnt, max_width):
    """Greedy word wrap returning a list of lines that fit max_width."""
    lines = []
    for paragraph in text.split("\n"):
        words = paragraph.split()
        if not words:
            lines.append("")
            continue
        current = words[0]
        for word in words[1:]:
            trial = current + " " + word
            if draw.textlength(trial, font=fnt) <= max_width:
                current = trial
            else:
                lines.append(current)
                current = word
        lines.append(current)
    return lines


def draw_wrapped(draw, x, y, text, fnt, max_width, fill, spacing=4):
    """Draw wrapped text, returning the y just below the last line."""
    for line in wrap(draw, text, fnt, max_width):
        draw.text((x, y), line, font=fnt, fill=fill)
        y += fnt.size + spacing
    return y


def tag_chip(draw, x, y, label, fill):
    """A small coloured region tag; returns the chip width used."""
    fnt = font(SANS_BOLD, 15)
    pad_x = 10
    text_w = draw.textlength(label, font=fnt)
    w = int(text_w) + pad_x * 2
    h = 26
    draw.rounded_rectangle([x, y, x + w, y + h], radius=4, fill=fill)
    draw.text((x + pad_x, y + 4), label, font=fnt, fill=WHITE)
    return w


def skyline(draw, x, y, w, h):
    """A simple dusk skyline: dark towers, one tall tower, a burst."""
    base = y + h
    draw.rectangle([x, y, x + w, base], fill=(233, 226, 205))
    towers = [
        (0.00, 0.55, 0.10, 0.95),
        (0.11, 0.40, 0.09, 0.95),
        (0.21, 0.62, 0.10, 0.95),
        (0.32, 0.30, 0.08, 0.95),
        (0.41, 0.50, 0.09, 0.95),
        (0.51, 0.18, 0.09, 0.95),
        (0.61, 0.58, 0.10, 0.95),
        (0.72, 0.42, 0.09, 0.95),
        (0.82, 0.60, 0.09, 0.95),
        (0.92, 0.48, 0.08, 0.95),
    ]
    for fx, fy, fw, fh in towers:
        tx = x + int(fx * w)
        ty = y + int(fy * h)
        tw = int(fw * w)
        th = int(fh * h)
        draw.rectangle([tx, ty, tx + tw, ty + th], fill=NAVY)
    # Tall tower with a lit crown (the PIF Tower stand-in).
    tx = x + int(0.51 * w)
    ty = y + int(0.18 * h)
    tw = int(0.09 * w)
    draw.rectangle([tx - 3, ty - 14, tx + tw + 3, ty], fill=GOLD)
    # Burst above the tower.
    cx = tx + tw // 2
    cy = ty - 34
    for dx, dy in [(0, -16), (11, -11), (16, 0), (11, 11),
                   (0, 16), (-11, 11), (-16, 0), (-11, -11)]:
        draw.line([cx, cy, cx + dx, cy + dy], fill=RED, width=4)
    draw.ellipse([cx - 6, cy - 6, cx + 6, cy + 6], fill=RED)
    draw.line([x, base, x + w, base], fill=RULE, width=2)


def main():
    img = Image.new("RGB", (WIDTH, HEIGHT), PAPER)
    d = ImageDraw.Draw(img)
    margin = 36
    content_w = WIDTH - margin * 2

    # ---- Masthead -------------------------------------------------
    d.rectangle([0, 0, WIDTH, 128], fill=NAVY)
    d.rectangle([0, 128, WIDTH, 132], fill=GOLD)
    title_f = font(SERIF_BOLD, 56)
    title = "THE WORLD IN ONE DAY"
    tw = d.textlength(title, font=title_f)
    d.text(((WIDTH - tw) / 2, 22), title, font=title_f, fill=WHITE)
    sub_f = font(SANS, 19)
    sub = "WEDNESDAY  ·  25 NOVEMBER 2026  ·  ONE IMAGE, ONE DAY'S NEWS"
    sw = d.textlength(sub, font=sub_f)
    d.text(((WIDTH - sw) / 2, 92), sub, font=sub_f, fill=(214, 196, 140))

    # ---- Lead story ----------------------------------------------
    y = 152
    tag_chip(d, margin, y, "MIDDLE EAST  —  LEAD STORY", RED)
    y += 40
    lead_head = ("Missiles hit Riyadh's tallest tower again")
    y = draw_wrapped(d, margin, y, lead_head, font(SERIF_BOLD, 36),
                     content_w - 330, INK, spacing=6)
    y += 8
    lead_deck = ("A Houthi attack wounds 11 at the PIF Tower, home of Saudi "
                 "Arabia's sovereign wealth fund, for the second time in a "
                 "week. Riyadh condemns a \u201cterrorist attack\u201d; the "
                 "coalition answers with strikes on Hodeidah port.")
    y = draw_wrapped(d, margin, y, lead_deck, font(SERIF, 20),
                     content_w - 330, INK, spacing=5)
    skyline(d, WIDTH - margin - 300, 196, 300, 158)

    # ---- Story grid ----------------------------------------------
    stories = [
        ("UKRAINE", NAVY_LIGHT,
         "Kyiv confirms it hit a Russian ship in the Gulf of Finland",
         "Zelenskiy owns the drone strike; Moscow calls the Baltic and "
         "Libya attacks \u201cterrorism\u201d."),
        ("CLIMATE", (46, 110, 74),
         "COP31 collapses in Antalya",
         "No final deal as oil and gas producers block fossil-fuel "
         "phase-out language; vulnerable nations wait on finance."),
        ("UNITED STATES", (90, 60, 110),
         "Trump gives Giuliani the Medal of Freedom",
         "The highest US civilian honour, awarded at the White House "
         "on the eve of Thanksgiving."),
        ("MARKETS", (24, 96, 58),
         "Nvidia's Huang is back \u2014 shares jump 31.5%",
         "Reinstated as CEO after a spy scandal, Huang regains about "
         "$34bn in a day."),
        ("CHINA", (150, 74, 20),
         "Beijing investigates a Politburo member",
         "Shanghai party chief Chen Jining under investigation; a US jury "
         "convicts Huawei of trade-secret theft."),
        ("GAZA", RED,
         "Hamas security chief killed in Gaza City strike",
         "An Israeli air strike kills a senior Hamas security figure; "
         "Gaza's death toll reaches 74,746, officials say."),
    ]
    grid_top = 392
    grid_bottom = 872
    gap = 16
    col_w = (content_w - gap) // 2
    row_h = (grid_bottom - grid_top - gap * 2) // 3
    for i, (region, colour, head, deck) in enumerate(stories):
        col = i % 2
        row = i // 2
        x0 = margin + col * (col_w + gap)
        y0 = grid_top + row * (row_h + gap)
        d.rounded_rectangle([x0, y0, x0 + col_w, y0 + row_h],
                            radius=6, fill=CARD, outline=RULE, width=1)
        tag_chip(d, x0 + 14, y0 + 12, region, colour)
        hy = draw_wrapped(d, x0 + 14, y0 + 48, head,
                          font(SERIF_BOLD, 20), col_w - 28, INK, spacing=3)
        draw_wrapped(d, x0 + 14, hy + 4, deck, font(SANS, 15),
                     col_w - 28, MUTED, spacing=3)

    # ---- Also-on ticker ------------------------------------------
    y = 892
    d.line([margin, y, WIDTH - margin, y], fill=RULE, width=2)
    y += 12
    tick_f = font(SANS_BOLD, 16)
    d.text((margin, y), "ALSO ON 25 NOVEMBER", font=tick_f, fill=RED)
    y += 26
    ticker = ("Sarkozy corruption case sent to trial  \u00b7  Shein to pay "
              "$100m to settle FTC claims  \u00b7  Gunmen hold 25 hostage in "
              "a Colombia supermarket  \u00b7  Senegal reinstated as AFCON "
              "champions")
    draw_wrapped(d, margin, y, ticker, font(SANS, 16), content_w,
                 INK, spacing=5)

    # ---- Footer ---------------------------------------------------
    fy = 982
    d.line([margin, fy, WIDTH - margin, fy], fill=RULE, width=1)
    foot_f = font(SANS, 14)
    foot = ("Headlines as reported on 25 November 2026  ·  Sources: Reuters, "
            "AP, AFP, SCMP  ·  Drawn by a program \u2014 no photographs")
    fw = d.textlength(foot, font=foot_f)
    d.text(((WIDTH - fw) / 2, fy + 10), foot, font=foot_f, fill=MUTED)

    os.makedirs(os.path.dirname(OUT_PATH), exist_ok=True)
    img.save(OUT_PATH, format="PNG")
    print("wrote", OUT_PATH, img.size, os.path.getsize(OUT_PATH), "bytes")


if __name__ == "__main__":
    main()
