#!/usr/bin/env python3
"""Render THE WORLD TODAY — Thursday 3 December 2026 — as a 1024x1024
front-page image. All stories below were first reported on 3 December 2026
(India Standard Time morning editions / overnight US wires). Text is drawn
programmatically with PIL; no AI image generation is used."""

from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
MARGIN = 26
GUTTER = 18
COLW = (W - 2 * MARGIN - GUTTER) // 2

FONT_DIR = "/usr/share/fonts/truetype/noto/"
BLACK = FONT_DIR + "NotoSans-Black.ttf"
BOLD = FONT_DIR + "NotoSans-Bold.ttf"
REG = FONT_DIR + "NotoSans-Regular.ttf"
SEMIBOLD = FONT_DIR + "NotoSans-SemiBold.ttf"

INK = (18, 18, 18)
PAPER = (253, 252, 248)
NAVY = (11, 42, 74)
RED = (178, 34, 34)
GREY = (90, 90, 90)
RULE = (200, 200, 196)
BAND = (238, 241, 244)

SECTIONS = [
    ("ASIA–PACIFIC", (146, 32, 32), [
        ("Punjab defections:", "Two more AAP MLAs quit and join the BJP ahead of the 2027 polls."),
        ("Delimitation row:", "Kharge alleges coercion over the bills; Amit Shah hits back."),
        ("Rajya Sabha:", "Adjourned till 11am as the delimitation debate carries into a second day."),
        ("Karnataka shooting:", "A BJP MLA's son is accused of killing an ex-panchayat chief at a wedding."),
        ("Nuclear first:", "India's fourth 700 MW reactor at Rawatbhata reaches first criticality."),
        ("DRDO chief:", "Scientist Jagannath Nayak is appointed to lead India's defence research body."),
        ("New air link:", "EVA Air launches direct Taipei–New Delhi flights after a six-year gap."),
    ]),
    ("MIDDLE EAST", (120, 70, 10), [
        ("Lebanon:", "The government hardens its stance on Hezbollah despite street protests."),
        ("Israel politics:", "Ex-military chief Gadi Eisenkot is close to forming a new coalition government."),
    ]),
    ("EUROPE", (20, 60, 140), [
        ("Kyiv under fire:", "Russian attacks kill 24 across Ukraine and damage the German embassy."),
        ("Westminster:", "The UK Parliament bans smart glasses on its grounds over privacy concerns."),
    ]),
    ("AMERICAS", (20, 90, 60), [
        ("Epstein files:", "The Senate unanimously passes a second transparency bill; it heads to Trump."),
        ("Fort Hood:", "An appeals court clears the way for Nidal Hasan's firing-squad execution, set for 1pm today."),
        ("Senate leadership:", "Chuck Schumer survives a challenge and is re-elected incoming majority leader."),
        ("Close call:", "A Spirit Airlines jet is scolded after coming within 8 miles of Air Force One."),
        ("Energy:", "The US House passes permitting reform, lifting pipeline and LNG stocks."),
        ("Defence:", "Trump seeks a $1.5 trillion military budget to match China's might."),
        ("Canada:", "Government networks are hit by suspected AI-enabled cyberattacks."),
    ]),
    ("MARKETS & ECONOMY", (140, 100, 0), [
        ("Wall Street:", "Nasdaq falls 0.42% as chip stocks slide 2.57%; the Dow rises 0.68%."),
        ("Crypto & gold:", "Bitcoin slips below $60,000 to $59,650; gold jumps 1.78% to $3,692."),
        ("Oil:", "Brent crude hits $95.50 after two more tankers are struck by mines in the Strait of Hormuz."),
        ("India:", "Sensex drops 852 points to 83,630; Tata Sons clears a Rs 11,500 cr Air India infusion."),
        ("Rates:", "Traders price a December Fed hike at 94%; the 10-year yield rises to 5.08%."),
        ("Europe:", "STOXX 600 climbs 1.12% as inflation cools."),
    ]),
    ("SPORT", (10, 110, 50), [
        ("Chess:", "Gukesh draws Game 7 with Sindarov in Geneva; the challenger still leads 4–3."),
        ("Cricket:", "Women's Champions Trophy 2027 schedule is out; India open against England."),
        ("Cricket:", "Abhishek stars as Punjab beat Mumbai in a Syed Mushtaq Ali run-fest."),
    ]),
    ("SCIENCE & TECH", (90, 40, 130), [
        ("Space crops:", "NASA grows strawberries, cucumbers and melons in chambers mimicking ISS life."),
        ("Chips:", "Nvidia chief Jensen Huang is due to testify publicly to a Senate panel today."),
        ("Phones:", "Google's Pixel 11 gets a price cut in India."),
    ]),
    ("AFRICA & CULTURE", (150, 90, 20), [
        ("Mauritania:", "The IOM says 100+ are feared dead after a migrant boat runs out of food and water."),
        ("Cinema:", "Gunmaaster G9 continues its box-office run into a sixth day."),
    ]),
]

LEAD_KICKER = "LEAD STORY  •  ASIA"
LEAD_HEAD = "KIM ENDS STATE VISIT TO CHINA"
LEAD_BODY = ("After talks and a lunch with Xi Jinping in Beijing, North Korea's Kim Jong Un "
             "tours Tianjin and leaves by train, ending his first state visit to China in 15 years.")

TIMELINE = [
    ("00:01", "Karnataka shooting reported"),
    ("00:09", "Gukesh draws Game 7"),
    ("00:31", "Kharge–Shah clash"),
    ("00:41", "Epstein bill reaches Trump"),
    ("01:10", "Mauritania toll fears"),
    ("01:38", "AAP MLAs defect"),
    ("02:39", "Kyiv embassy hit"),
    ("03:03", "Champions Trophy fixtures"),
    ("04:47", "Trump $1.5tn budget"),
]


def font(path, size):
    return ImageFont.truetype(path, size)


def wrap(draw, text, fnt, width):
    """Greedy word wrap using real text widths."""
    words = text.split()
    lines, cur = [], ""
    for w in words:
        trial = (cur + " " + w).strip()
        if draw.textlength(trial, font=fnt) <= width:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def draw_story(draw, x, y, width, lead, rest, body_fnt, bold_fnt, lh):
    """Draw one bullet story; returns the y after it."""
    bullet = "•  "
    bw = draw.textlength(bullet, font=body_fnt)
    draw.text((x, y), bullet, font=body_fnt, fill=RED)
    tx = x + bw
    tw = width - bw
    # First line starts with the bold lead-in; wrap the rest around it.
    full = lead + " " + rest
    words = full.split()
    lines, cur = [], ""
    lead_w = draw.textlength(lead + " ", font=bold_fnt)
    first = True
    for w in words:
        trial = (cur + " " + w).strip()
        limit = tw if not first else tw
        if draw.textlength(trial, font=body_fnt) <= limit:
            cur = trial
        else:
            lines.append(cur)
            cur = w
            first = False
    if cur:
        lines.append(cur)
    # Re-render: bold the lead-in words on the first line.
    y_cur = y
    lead_words = lead.split()
    for i, line in enumerate(lines):
        if i == 0:
            # Split the first line into bold lead part and regular remainder.
            n = 0
            acc = ""
            while n < len(lead_words):
                trial = (acc + " " + lead_words[n]).strip()
                if draw.textlength(trial, font=bold_fnt) <= draw.textlength(line, font=body_fnt) + 2 and line.startswith(trial):
                    acc = trial
                    n += 1
                else:
                    break
            draw.text((tx, y_cur), acc, font=bold_fnt, fill=INK)
            rest_of_line = line[len(acc):].lstrip()
            draw.text((tx + draw.textlength(acc + " ", font=bold_fnt), y_cur),
                      rest_of_line, font=body_fnt, fill=INK)
        else:
            draw.text((tx, y_cur), line, font=body_fnt, fill=INK)
        y_cur += lh
    return y_cur


def section_height(draw, stories, body_fnt, bold_fnt, lh, gap):
    h = 0
    for lead, rest in stories:
        full = lead + " " + rest
        lines = wrap(draw, full, body_fnt, COLW - draw.textlength("•  ", font=body_fnt))
        h += len(lines) * lh + gap
    return h - gap


def render():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)

    # ---- Masthead ----
    y = 14
    d.rectangle([MARGIN, y, W - MARGIN, y + 4], fill=RED)
    mast = font(BLACK, 58)
    title = "THE WORLD TODAY"
    tw = d.textlength(title, font=mast)
    d.text(((W - tw) / 2, y + 10), title, font=mast, fill=INK)
    date_f = font(BOLD, 25)
    date_line = "THURSDAY 3 DECEMBER 2026"
    dw = d.textlength(date_line, font=date_f)
    d.text(((W - dw) / 2, y + 72), date_line, font=date_f, fill=NAVY)
    d.line([MARGIN, 112, W - MARGIN, 112], fill=INK, width=2)

    # ---- Lead story box ----
    ly = 120
    lh_box = 104
    d.rectangle([MARGIN, ly, W - MARGIN, ly + lh_box], fill=NAVY)
    kick = font(BOLD, 14)
    d.text((MARGIN + 16, ly + 10), LEAD_KICKER, font=kick, fill=(255, 210, 90))
    head = font(BLACK, 30)
    d.text((MARGIN + 16, ly + 30), LEAD_HEAD, font=head, fill=(255, 255, 255))
    body_f = font(REG, 16)
    for i, line in enumerate(wrap(d, LEAD_BODY, body_f, W - 2 * MARGIN - 32)):
        d.text((MARGIN + 16, ly + 64 + i * 20), line, font=body_f, fill=(225, 232, 240))

    # ---- Timeline strip ----
    ty = 232
    th = 48
    d.rectangle([MARGIN, ty, W - MARGIN, ty + th], fill=BAND)
    d.rectangle([MARGIN, ty, MARGIN + 6, ty + th], fill=RED)
    tl_f = font(BOLD, 12)
    tl_body = font(REG, 12)
    label = "THE DAY SO FAR — IST  "
    lx = MARGIN + 16
    d.text((lx, ty + 8), label, font=tl_f, fill=NAVY)
    lx += d.textlength(label, font=tl_f)
    parts = []
    for t, what in TIMELINE:
        parts.append((t, what))
    # Lay the timeline items out inline, wrapping to a second line if needed.
    x = lx
    y_cur = ty + 8
    max_x = W - MARGIN - 10
    for i, (t, what) in enumerate(parts):
        seg = f"{t} {what}"
        seg_w = d.textlength(t, font=tl_f) + d.textlength(" " + what, font=tl_body) + 14
        if x + seg_w > max_x and i > 0:
            x = MARGIN + 16
            y_cur += 17
            if y_cur > ty + th - 13:
                break
        d.text((x, y_cur), t, font=tl_f, fill=RED)
        x += d.textlength(t, font=tl_f)
        d.text((x, y_cur), " " + what, font=tl_body, fill=INK)
        x += d.textlength(" " + what, font=tl_body)
        d.text((x, y_cur), "  •  ", font=tl_body, fill=GREY)
        x += d.textlength("  •  ", font=tl_body)

    # ---- Body: two columns, flowing stories across columns ----
    body_top = 284
    body_bottom = 990
    body_h = body_bottom - body_top
    body_fnt = font(REG, 13)
    bold_fnt = font(BOLD, 13)
    head_f = font(BOLD, 16)
    lh = 16
    gap = 2

    def story_h(lead, rest):
        full = lead + " " + rest
        lines = wrap(d, full, body_fnt, COLW - d.textlength("•  ", font=body_fnt))
        return len(lines) * lh + gap

    # Build a flat flow of blocks; headers may repeat when a section splits.
    blocks = []
    for name, colour, stories in SECTIONS:
        blocks.append(("header", name, colour, 23 + 6))
        for lead, rest in stories:
            blocks.append(("story", lead, rest, story_h(lead, rest)))

    cols = [[], []]
    heights = [0, 0]
    ci = 0
    cur_section = None
    for b in blocks:
        kind = b[0]
        if kind == "header":
            # Header + at least one story must fit together.
            need = b[3] + (blocks[blocks.index(b) + 1][3] if blocks.index(b) + 1 < len(blocks) else 0)
            if heights[ci] + need > body_h and heights[ci] > 0:
                ci = 1
            cols[ci].append(b)
            heights[ci] += b[3]
            cur_section = (b[1], b[2])
        else:
            if heights[ci] + b[3] > body_h and heights[ci] > 0:
                ci = 1
                # Repeat the section header at the top of the new column.
                cols[ci].append(("header", cur_section[0], cur_section[1], 23 + 6))
                heights[ci] += 23 + 6
            cols[ci].append(b)
            heights[ci] += b[3]
    print("column heights:", heights, "body height:", body_h)
    if max(heights) > body_h:
        raise SystemExit(f"OVERFLOW: tallest column {max(heights)} > {body_h}")

    for ci, blks in enumerate(cols):
        x = MARGIN + ci * (COLW + GUTTER)
        y = body_top
        for b in blks:
            if b[0] == "header":
                d.rectangle([x, y, x + COLW, y + 23], fill=b[2])
                d.text((x + 8, y + 4), b[1], font=head_f, fill=(255, 255, 255))
                y += 23 + 6
            else:
                y = draw_story(d, x, y, COLW, b[1], b[2], body_fnt, bold_fnt, lh)
                y += gap

    # ---- Footer ----
    d.line([MARGIN, 994, W - MARGIN, 994], fill=INK, width=2)
    foot = font(REG, 13)
    ftext = "Stories reported on Thursday 3 December 2026  •  Sources: BBC, Reuters, AP, The Hindu, KCNA, IOM, NDTV, India Today"
    fw = d.textlength(ftext, font=foot)
    d.text(((W - fw) / 2, 1000), ftext, font=foot, fill=GREY)
    return img


if __name__ == "__main__":
    image = render()
    # Save as JPEG bytes under the .png name (allowed: magic bytes decide).
    image.save("entry.png", format="JPEG", quality=88, optimize=True)
    print("saved entry.png")
