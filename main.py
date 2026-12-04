"""Draw a deterministic newspaper digest using Pillow and the standard library."""

import os
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont


PAPER = "#F5F1E7"
INK = "#18232C"
RED = "#AB352D"
BLUE = "#526D7D"
RULE = "#C9C7BD"


def font(size, bold=False):
    path = (
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
        if bold
        else "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
    )
    try:
        return ImageFont.truetype(path, size)
    except (OSError, IOError):
        return ImageFont.load_default()


def wrapped(draw, text, xy, width, face, fill=INK, spacing=21):
    """Wrap at word boundaries using actual glyph widths; return the bottom."""
    assert text.isascii()
    x, y = xy
    line = ""
    for word in text.split():
        candidate = (line + " " + word).strip()
        if line and draw.textbbox((0, 0), candidate, font=face)[2] > width:
            draw.text((x, y), line, font=face, fill=fill)
            y += spacing
            line = word
        else:
            line = candidate
    if line:
        draw.text((x, y), line, font=face, fill=fill)
        y += spacing
    return y


STORIES = (
    ("UN HUNGER APPEAL",
     "UN chief Antonio Guterres seeks $2.8bn to tackle growing famine and "
     "malnutrition risk in the Horn of Africa."),
    ("KYIV UNDER FIRE",
     "Russian strikes hit a Kyiv shopping centre; 25+ killed across Ukraine. "
     "Germany summons Russian envoy over embassy damage."),
    ("NVIDIA HEARING",
     "Nvidia chief Jensen Huang faces public US Senate hearing on chips reaching China; Nvidia "
     "lawyer says purported Chinese spy sought a job."),
    ("TURKEY QUAKE",
     "Disaster agency reports a magnitude 5.5 earthquake in Turkey's Corum province."),
    ("NEPAL TOLL",
     "Nearly 4,000 missing since August floods declared legally dead; "
     "death toll nearly doubles to 5,366."),
    ("NOBEL SHAKE-UP",
     "Norway's governing Labour party removes Peace Prize committee chair "
     "Jorgen Watne Frydnes."),
    ("EL NINO RECORD",
     "WMO: strongest El Nino on record will run into 2027, peaking in December-January."),
    ("ISRAEL COALITION",
     "PM-elect Gadi Eisenkot back on track to form coalition to unseat "
     "Netanyahu as allied lawmakers break ranks."),
)

BRIEFS = (
    "India Parliament passes women's reservation and delimitation bills.",
    "Gukesh draws game 7 against Sindarov in Geneva at the World Chess Championship.",
    "Bitcoin tumbles nearly 14 percent on a security warning.",
    "Billionaires pass 3,000 with wealth near $20 trillion.",
    "Spain's Pedro Sanchez faces his first direct graft probe.",
    "Hezbollah supporters protest in Lebanon after court refers a smuggling case.",
    "Zelenskyy says the Pentagon is still stalling on Patriot missiles.",
    "Ex-Syrian commander extradited to France over chemical weapons.",
)


def render():
    image = Image.new("RGB", (1024, 1024), PAPER)
    draw = ImageDraw.Draw(image)

    draw.rectangle((28, 23, 996, 29), fill=INK)
    draw.text((28, 33), "THE WORLD", font=font(70, True), fill=INK)
    draw.text((655, 58), "The world in one image", font=font(23), fill=BLUE)
    draw.line((28, 119, 996, 119), fill=INK, width=2)
    draw.text((28, 126), "FRIDAY 4 DECEMBER 2026", font=font(18, True), fill=INK)
    draw.text((790, 126), "WORLD NEWS", font=font(18, True), fill=BLUE)
    draw.line((28, 156, 996, 156), fill=INK, width=1)

    draw.rectangle((28, 173, 34, 311), fill=RED)
    draw.text((49, 170), "LEAD STORY / SUDAN", font=font(16, True), fill=RED)
    draw.text((46, 193), "UAE QUITS SUDAN QUAD", font=font(49, True), fill=INK)
    wrapped(
        draw,
        "The United Arab Emirates announces its withdrawal from the international "
        "grouping working on Sudan's conflict, citing differences over the approach "
        "to achieving peace.",
        (49, 258), 937, font(20), spacing=25,
    )
    draw.line((28, 318, 996, 318), fill=RULE, width=1)

    # Two columns, four rows, with a shared baseline and ample inner margins.
    for index, (headline, summary) in enumerate(STORIES):
        col = index % 2
        row = index // 2
        x = 28 + col * 494
        y = 332 + row * 117
        draw.line((x, y, x + 474, y), fill=RULE, width=1)
        draw.rectangle((x, y + 13, x + 4, y + 34), fill=BLUE)
        draw.text((x + 14, y + 9), headline, font=font(24, True), fill=INK)
        bottom = wrapped(draw, summary, (x, y + 42), 474, font(17), spacing=19)
        if bottom > y + 119:
            raise ValueError("Story text exceeds its card")
    draw.line((510, 332, 510, 792), fill=RULE, width=1)

    draw.rectangle((28, 809, 996, 812), fill=INK)
    draw.text((28, 819), "ALSO IN THE NEWS", font=font(16, True), fill=RED)
    for index, brief in enumerate(BRIEFS):
        assert brief.isascii()
        y = 846 + index * 19
        draw.rectangle((29, y + 6, 33, y + 10), fill=RED)
        draw.text((43, y), brief, font=font(15), fill=INK)
    return image


def main():
    output_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(output_dir, exist_ok=True)
    output_file = Path(output_dir) / "entry.png"
    render().save(output_file, format="PNG", optimize=True, compress_level=9)
    try:
        os.chmod(output_file, 0o644)
    except OSError:
        pass


if __name__ == "__main__":
    main()
