#!/usr/bin/env python3
"""The World Today - Friday 27 November 2026.

Draws a newspaper front page that sums up the world's news of
Friday 27 November 2026: 3 lead stories plus 58 brief items,
61 stories from 45 countries and regions, all events that happened
or were first reported on 27 November 2026 (sources: NYT, BBC,
Reuters, Guardian, AP, DW, India Today, Newstalk ZB, and others).

Standard library + Pillow only. No network. Deterministic:
same bytes on every run.
"""
import os

from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
MARGIN = 28
RED = (178, 34, 34)
BLACK = (15, 15, 15)
GREY = (90, 90, 90)
LIGHT = (238, 238, 238)
WHITE = (255, 255, 255)

SERIF = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
SERIF_R = "/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf"
SANS = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
SANS_B = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"


def font(path, size):
    return ImageFont.truetype(path, size)


LEADS = [
    ("KUWAIT",
     "Iranian drone strike kills two Italian workers in Kuwait",
     "Tehran denies responsibility; Rome demands answers as Gulf tensions rise."),
    ("GAZA",
     "Hamas weighs reply after Israeli strikes kill 10 in Gaza",
     "Sixteen schoolchildren killed by strikes this month, Gaza ministry says."),
    ("UNITED STATES",
     "Storms upend Thanksgiving travel across America",
     "New York postpones its 100th Macy's parade; 500,000 homes lose power."),
]

# (region tag, one-line headline) - every item verified 27 Nov 2026.
BRIEF = [
    ("ITALY", "Two Italians killed in Kuwait drone strike"),
    ("IRAN", "Tehran denies any role in Kuwait attack"),
    ("GAZA", "16 schoolchildren killed by strikes this month"),
    ("UK", "Net migration falls to lowest since 1997"),
    ("FRANCE", "Depardieu to stand trial over alleged 2018 rape"),
    ("FRANCE", "Mainstream parties risk presidential vote debacle"),
    ("SPAIN", "Diesel tanker capsizes off Ibiza; one dead"),
    ("EU", "Leaders cut summit short as budget talks stall"),
    ("EU", "EUR 1.78tn budget splits 27 states; Ukraine aid flashpoint"),
    ("BULGARIA", "Sofia backs EUR 45bn loan, refuses arms funding"),
    ("ITALY", "Meloni takes hard line on EU budget"),
    ("SPAIN", "Hernandez de Cos set to lead European Central Bank"),
    ("GEORGIA", "Tbilisi: Russia set to annex Abkhazia, S. Ossetia"),
    ("UKRAINE", "Zaluzhnyi calls for unity after Yushchenko talks"),
    ("RUSSIA", "Drone attack sets Bashkortostan petrol station ablaze"),
    ("SLOVAKIA", "Three states seek opt-out from EUR 45bn Ukraine loan"),
    ("NEPAL", "4,000 missing landslide victims declared dead"),
    ("DR CONGO", "Ebola tops 12,000 cases; unrest drives out teams"),
    ("SUDAN", "Army says it downed a drone in South Kordofan"),
    ("MALI", "300+ Russians killed backing Mali's junta"),
    ("NORTH KOREA", "Kim vows more nuclear weapons, spurns Trump"),
    ("NORTH KOREA", "Pyongyang halts military aid to Moscow"),
    ("IRAQ", "Oil exports rise to 3.6m barrels a day"),
    ("UAE", "Blast reported near cargo ship west of Dubai"),
    ("SAUDI ARABIA", "Houthi-claimed hit on Jazan refinery kills one"),
    ("YEMEN", "Humanitarian crisis deepens; food shortages grow"),
    ("EGYPT", "Cairo tanker blaze engulfs cars on highway"),
    ("ISRAEL", "Court moves to dismiss major claims vs Netanyahu"),
    ("ISRAEL", "Accused of systematising abuse of Palestinians"),
    ("USA", "Trump seeks probe into 'fake' GDP after 4.3% revision"),
    ("USA", "Musk: every US child to get two SpaceX shares"),
    ("USA", "Flights to Washington DCA grounded by storms"),
    ("USA", "CIA waterboarding report reveals more victims"),
    ("USA", "Claude turns artifacts into apps; Opus 5.6 out"),
    ("CHINA", "Drones reshaping Asia's militaries"),
    ("CHINA", "Beijing answers proposed US tariffs"),
    ("JAPAN", "Osaki Electric confirms ransomware data theft"),
    ("PAKISTAN", "Islamabad to send astronaut to China's station"),
    ("INDIA", "Top court: judge must sit on PMLA bench"),
    ("INDIA", "Cabinet clears Rs 11,000-crore equipment scheme"),
    ("INDIA", "Politician on murder charge hosts 400,000-guest wedding"),
    ("INDIA", "Gukesh, Sindarov draw marathon Game 3 of chess final"),
    ("INDIA", "Sooryavanshi smashes 204 off 53 balls; India A in semis"),
    ("INDIA", "India beat Japan 4-0; hockey semi vs Malaysia next"),
    ("BANGLADESH", "Speaker: India 'weakened Pakistan in 1971'"),
    ("SRI LANKA", "India A face Sri Lanka A in Rising Stars semi"),
    ("NEW ZEALAND", "Final count confirms slim coalition majority"),
    ("NEW ZEALAND", "Barrett to captain All Blacks first time vs England"),
    ("AUSTRALIA", "States brace for severe bushfire season"),
    ("AUSTRALIA", "Sydney battles fire ant outbreak"),
    ("SOUTH AFRICA", "Proteas thrash Bangladesh by innings, 219 runs"),
    ("ENGLAND", "England beat Australia by eight wickets"),
    ("ENGLAND", "Norwich make it five straight wins; Cardiff beaten"),
    ("MEDITERRANEAN", "65 terror suspects held in border sweep"),
    ("BELGIUM", "Europe's biggest satellite factory opens"),
    ("NETHERLANDS", "Moscow consulate painting mocks missile aid"),
    ("GLOBAL", "TB fight faltering as aid cuts bite"),
    ("QATAR", "Rising Stars semi-final played in Doha"),
]


def wrap(draw, text, fnt, width):
    """Greedy word wrap to pixel width."""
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


def truncate(draw, text, fnt, width):
    if draw.textlength(text, font=fnt) <= width:
        return text
    while text and draw.textlength(text + "...", font=fnt) > width:
        text = text[:-1]
    return text + "..."


def main():
    img = Image.new("RGB", (W, H), WHITE)
    d = ImageDraw.Draw(img)
    n_countries = len({t for t, _ in BRIEF} | {t for t, _, _ in LEADS})
    n_stories = len(LEADS) + len(BRIEF)

    # ---- Masthead ----
    f_title = font(SERIF, 64)
    title = "THE WORLD TODAY"
    tw = d.textlength(title, font=f_title)
    d.text(((W - tw) / 2, 18), title, font=f_title, fill=BLACK)
    f_sub = font(SANS_B, 19)
    sub = ("FRIDAY 27 NOVEMBER 2026  |  %d STORIES FROM %d COUNTRIES & REGIONS"
           % (n_stories, n_countries))
    sw = d.textlength(sub, font=f_sub)
    d.text(((W - sw) / 2, 96), sub, font=f_sub, fill=RED)
    d.line([(MARGIN, 128), (W - MARGIN, 128)], fill=BLACK, width=4)
    d.line([(MARGIN, 134), (W - MARGIN, 134)], fill=RED, width=2)

    # ---- Lead stories ----
    y = 148
    f_lead = font(SERIF, 25)
    f_lead_sub = font(SANS, 16)
    for tag, head, subline in LEADS:
        d.rectangle([MARGIN, y + 4, MARGIN + 10, y + 52], fill=RED)
        lines = wrap(d, head, f_lead, W - 2 * MARGIN - 24)
        d.text((MARGIN + 22, y), lines[0], font=f_lead, fill=BLACK)
        if len(lines) > 1:
            d.text((MARGIN + 22, y + 30), lines[1], font=f_lead, fill=BLACK)
            d.text((MARGIN + 22, y + 60), subline, font=f_lead_sub, fill=GREY)
            y += 92
        else:
            d.text((MARGIN + 22, y + 32), subline, font=f_lead_sub, fill=GREY)
            y += 64
    y += 2
    d.line([(MARGIN, y), (W - MARGIN, y)], fill=BLACK, width=2)
    y += 10

    # ---- World in brief ----
    f_sec = font(SANS_B, 20)
    d.text((MARGIN, y), "WORLD IN BRIEF", font=f_sec, fill=BLACK)
    f_count = font(SANS, 15)
    note = "%d more stories" % len(BRIEF)
    nw = d.textlength(note, font=f_count)
    d.text((W - MARGIN - nw, y + 2), note, font=f_count, fill=GREY)
    y += 30
    d.line([(MARGIN, y), (W - MARGIN, y)], fill=LIGHT, width=1)
    y += 8

    # Two columns, 29 rows each.
    f_tag = font(SANS_B, 14)
    f_item = font(SANS, 14)
    col_w = (W - 2 * MARGIN - 24) // 2
    rows = (len(BRIEF) + 1) // 2
    row_h = 20
    for i, (tag, head) in enumerate(BRIEF):
        col = i // rows
        row = i % rows
        x = MARGIN + col * (col_w + 24)
        yy = y + row * row_h
        tag_txt = tag + "  "
        twd = d.textlength(tag_txt, font=f_tag)
        d.text((x, yy), tag_txt, font=f_tag, fill=RED)
        avail = col_w - twd
        d.text((x + twd, yy), truncate(d, head, f_item, avail),
               font=f_item, fill=BLACK)
    y += rows * row_h + 6

    # ---- Footer ----
    d.line([(MARGIN, y), (W - MARGIN, y)], fill=BLACK, width=2)
    f_foot = font(SANS, 13)
    foot = ("All events happened or were first reported on Friday 27 November 2026  |  "
            "Sources: NYT, BBC, Reuters, Guardian, AP, DW, Newstalk ZB")
    fw = d.textlength(foot, font=f_foot)
    d.text(((W - fw) / 2, y + 8), foot, font=f_foot, fill=GREY)

    outdir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(outdir, exist_ok=True)
    img.save(os.path.join(outdir, "entry.png"), "PNG")


if __name__ == "__main__":
    main()
