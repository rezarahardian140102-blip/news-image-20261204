"""Render a deterministic newspaper PNG with only the Python standard library."""

import os
import pathlib
import struct
import zlib


WIDTH = 1024
HEIGHT = 1024
PAPER = (245, 241, 231)
INK = (24, 35, 44)
RED = (171, 53, 45)
BLUE = (82, 109, 125)
RULE = (201, 199, 189)

# Original seven-row bitmap glyphs. Each row is at most five bits wide.
# Lowercase uses a compact three-column alphabet, with wider m and w.
GLYPH_ROWS = (
    ('A', (14, 17, 17, 31, 17, 17, 17)),
    ('B', (30, 17, 17, 30, 17, 17, 30)),
    ('C', (14, 17, 16, 16, 16, 17, 14)),
    ('D', (30, 17, 17, 17, 17, 17, 30)),
    ('E', (31, 16, 16, 30, 16, 16, 31)),
    ('F', (31, 16, 16, 30, 16, 16, 16)),
    ('G', (14, 17, 16, 23, 17, 17, 15)),
    ('H', (17, 17, 17, 31, 17, 17, 17)),
    ('I', (7, 2, 2, 2, 2, 2, 7)),
    ('J', (7, 1, 1, 1, 1, 17, 14)),
    ('K', (17, 18, 20, 24, 20, 18, 17)),
    ('L', (16, 16, 16, 16, 16, 16, 31)),
    ('M', (17, 27, 21, 21, 17, 17, 17)),
    ('N', (17, 25, 25, 21, 19, 19, 17)),
    ('O', (14, 17, 17, 17, 17, 17, 14)),
    ('P', (30, 17, 17, 30, 16, 16, 16)),
    ('Q', (14, 17, 17, 17, 21, 18, 13)),
    ('R', (30, 17, 17, 30, 20, 18, 17)),
    ('S', (15, 16, 16, 14, 1, 1, 30)),
    ('T', (31, 4, 4, 4, 4, 4, 4)),
    ('U', (17, 17, 17, 17, 17, 17, 14)),
    ('V', (17, 17, 17, 17, 17, 10, 4)),
    ('W', (17, 17, 17, 21, 21, 21, 10)),
    ('X', (17, 17, 10, 4, 10, 17, 17)),
    ('Y', (17, 17, 10, 4, 4, 4, 4)),
    ('Z', (31, 1, 2, 4, 8, 16, 31)),
    ('a', (0, 0, 6, 1, 7, 5, 7)),
    ('b', (4, 4, 6, 5, 5, 5, 6)),
    ('c', (0, 0, 3, 4, 4, 4, 3)),
    ('d', (1, 1, 3, 5, 5, 5, 3)),
    ('e', (0, 0, 2, 5, 7, 4, 3)),
    ('f', (1, 2, 7, 2, 2, 2, 2)),
    ('g', (0, 3, 5, 3, 4, 5, 2)),
    ('h', (4, 4, 6, 5, 5, 5, 5)),
    ('i', (1, 0, 1, 1, 1, 1, 1)),
    ('j', (1, 0, 1, 1, 1, 5, 2)),
    ('k', (4, 4, 5, 6, 6, 5, 5)),
    ('l', (1, 1, 1, 1, 1, 1, 1)),
    ('m', (0, 0, 26, 21, 21, 21, 21)),
    ('n', (0, 0, 6, 5, 5, 5, 5)),
    ('o', (0, 0, 2, 5, 5, 5, 2)),
    ('p', (0, 6, 5, 5, 6, 4, 4)),
    ('q', (0, 3, 5, 5, 3, 1, 1)),
    ('r', (0, 0, 5, 6, 4, 4, 4)),
    ('s', (0, 0, 3, 4, 2, 1, 6)),
    ('t', (2, 2, 7, 2, 2, 2, 1)),
    ('u', (0, 0, 5, 5, 5, 5, 3)),
    ('v', (0, 0, 5, 5, 5, 5, 2)),
    ('w', (0, 0, 17, 17, 21, 21, 10)),
    ('x', (0, 0, 5, 5, 2, 5, 5)),
    ('y', (0, 5, 5, 5, 3, 1, 6)),
    ('z', (0, 0, 7, 1, 2, 4, 7)),
    ('0', (14, 17, 19, 21, 25, 17, 14)),
    ('1', (2, 6, 2, 2, 2, 2, 7)),
    ('2', (14, 17, 1, 2, 4, 8, 31)),
    ('3', (30, 1, 1, 14, 1, 1, 30)),
    ('4', (2, 6, 10, 18, 31, 2, 2)),
    ('5', (31, 16, 16, 30, 1, 1, 30)),
    ('6', (14, 16, 16, 30, 17, 17, 14)),
    ('7', (31, 1, 2, 4, 8, 8, 8)),
    ('8', (14, 17, 17, 14, 17, 17, 14)),
    ('9', (14, 17, 17, 15, 1, 1, 14)),
    (' ', (0, 0, 0, 0, 0, 0, 0)),
    ('.', (0, 0, 0, 0, 0, 1, 1)),
    (',', (0, 0, 0, 0, 0, 1, 2)),
    (';', (0, 1, 1, 0, 0, 1, 2)),
    (':', (0, 1, 1, 0, 1, 1, 0)),
    ("'", (1, 1, 2, 0, 0, 0, 0)),
    ('-', (0, 0, 0, 7, 0, 0, 0)),
    ('+', (0, 4, 4, 31, 4, 4, 0)),
    ('/', (1, 1, 2, 4, 8, 16, 16)),
    ('%', (25, 25, 2, 4, 8, 19, 19)),
    ('$', (4, 15, 20, 14, 5, 30, 4)),
    ('(', (1, 2, 4, 4, 4, 2, 1)),
    (')', (4, 2, 1, 1, 1, 2, 4)),
    ('&', (12, 18, 20, 8, 21, 18, 13)),
    ('!', (1, 1, 1, 1, 1, 0, 1)),
    ('?', (14, 17, 1, 2, 4, 0, 4)),
)
FONT = {}
for character, rows in GLYPH_ROWS:
    occupied = 0
    for bits in rows:
        occupied |= bits
    width = occupied.bit_length() if occupied else 3
    FONT[character] = (rows, width)

STORIES = (
    ('UN HUNGER APPEAL',
     'UN chief Antonio Guterres seeks $2.8bn to tackle growing famine and malnutrition risk in the Horn of Africa.'),
    ('KYIV UNDER FIRE',
     'Russian strikes hit a Kyiv shopping centre; 25+ killed across Ukraine. Germany summons Russian envoy over embassy damage.'),
    ('NVIDIA HEARING',
     'Nvidia chief Jensen Huang faces public US Senate hearing on chips reaching China; Nvidia lawyer says purported Chinese spy sought a job.'),
    ('TURKEY QUAKE',
     "Disaster agency reports a magnitude 5.5 earthquake in Turkey's Corum province."),
    ('NEPAL TOLL',
     'Nearly 4,000 missing since August floods declared legally dead; death toll nearly doubles to 5,366.'),
    ('NOBEL SHAKE-UP',
     "Norway's governing Labour party removes Peace Prize committee chair Jorgen Watne Frydnes."),
    ('EL NINO RECORD',
     'WMO: strongest El Nino on record will run into 2027, peaking in December-January.'),
    ('ISRAEL COALITION',
     'PM-elect Gadi Eisenkot back on track to form coalition to unseat Netanyahu as allied lawmakers break ranks.'),
)
BRIEFS = (
    "India Parliament passes women's reservation and delimitation bills.",
    'Gukesh draws game 7 against Sindarov in Geneva at the World Chess Championship.',
    'Bitcoin tumbles nearly 14 percent on a security warning.',
    'Billionaires pass 3,000 with wealth near $20 trillion.',
    "Spain's Pedro Sanchez faces his first direct graft probe.",
    'Hezbollah supporters protest in Lebanon after court refers a smuggling case.',
    'Zelenskyy says the Pentagon is still stalling on Patriot missiles.',
    'Ex-Syrian commander extradited to France over chemical weapons.',
)
LEAD_BODY = (
    'The United Arab Emirates announces its withdrawal from the international '
    "grouping working on Sudan's conflict, citing differences over the approach to achieving peace."
)
PIXELS = bytearray(bytes(PAPER) * (WIDTH * HEIGHT))


def fill_rect(x, y, w, h, colour):
    """Fill the visible part of a rectangle without changing buffer length."""
    left = max(0, x)
    right = min(WIDTH, x + w)
    top = max(0, y)
    bottom = min(HEIGHT, y + h)
    if left >= right or top >= bottom:
        return
    scan = bytes(colour) * (right - left)
    for row in range(top, bottom):
        start = (row * WIDTH + left) * 3
        PIXELS[start:start + len(scan)] = scan


def glyph(character):
    return FONT.get(character, FONT['?'])


def text_width(text, scale):
    if not text or scale < 1:
        return 0
    gap = max(1, scale // 2)
    return sum(glyph(character)[1] * scale + gap for character in text) - gap


def fit_line(text, max_width_px, scale):
    """Truncate safely if a caller supplies a line wider than its box."""
    used = 0
    gap = max(1, scale // 2)
    fitted = []
    for character in text:
        width = glyph(character)[1] * scale
        if used + width > max_width_px:
            break
        fitted.append(character)
        used += width + gap
    return ''.join(fitted)


def draw_text(text, x, y, scale, colour, max_width_px=None):
    """Stamp bitmap pixels, keeping every glyph within its horizontal box."""
    if scale < 1:
        return
    limit = WIDTH - x if max_width_px is None else min(max_width_px, WIDTH - x)
    cursor = x
    for character in fit_line(text, limit, scale):
        rows, width = glyph(character)
        for row, bits in enumerate(rows):
            for column in range(width):
                if bits & (1 << (width - 1 - column)):
                    fill_rect(cursor + column * scale, y + row * scale,
                              scale, scale, colour)
        cursor += width * scale + max(1, scale // 2)


def word_wrap(text, max_width_px, scale):
    """Wrap at spaces; oversized individual words are gracefully truncated."""
    lines = []
    line = ''
    for word in text.split():
        candidate = line + ' ' + word if line else word
        if text_width(candidate, scale) <= max_width_px:
            line = candidate
        else:
            if line:
                lines.append(line)
            line = fit_line(word, max_width_px, scale)
    if line:
        lines.append(line)
    # Avoid a stranded final word: borrow words without adding another line.
    if len(lines) > 1:
        previous = lines[-2].split()
        last = lines[-1]
        while len(previous) > 1 and text_width(last, scale) < max_width_px // 4:
            candidate = previous[-1] + ' ' + last
            if text_width(candidate, scale) > max_width_px:
                break
            last = candidate
            previous.pop()
        lines[-2] = ' '.join(previous)
        lines[-1] = last
    return lines


def draw_wrapped(text, x, y, width, scale, colour, line_height, max_lines):
    for index, line in enumerate(word_wrap(text, width, scale)[:max_lines]):
        draw_text(line, x, y + index * line_height, scale, colour, width)


def render():
    fill_rect(0, 0, WIDTH, HEIGHT, PAPER)
    fill_rect(28, 26, 968, 3, INK)
    draw_text('THE WORLD', 28, 46, 11, INK, 968)
    draw_text('FRIDAY 4 DECEMBER 2026', 28, 139, 2, INK, 650)
    tagline = 'The world in one image'
    draw_text(tagline, 996 - text_width(tagline, 2), 139, 2, BLUE)
    fill_rect(28, 169, 968, 4, RED)

    draw_text('LEAD STORY / SUDAN', 28, 189, 2, RED, 968)
    draw_text('UAE QUITS SUDAN QUAD', 28, 219, 7, INK, 968)
    draw_wrapped(LEAD_BODY, 28, 287, 968, 3, INK, 27, 3)

    # Eight cards in reading order: two columns and four rows.
    fill_rect(511, 380, 1, 400, RULE)
    for index, (headline, summary) in enumerate(STORIES):
        x = 28 + (index % 2) * 496
        y = 380 + (index // 2) * 100
        fill_rect(x, y, 472, 1, RULE)
        draw_text(headline, x, y + 11, 3, BLUE, 460)
        draw_wrapped(summary, x, y + 43, 460, 2, INK, 19, 3)

    fill_rect(28, 786, 968, 3, INK)
    draw_text('ALSO IN THE NEWS', 28, 802, 2, RED, 968)
    for index, brief in enumerate(BRIEFS):
        draw_text(brief, 28, 832 + index * 20, 2, INK, 968)
    fill_rect(28, 1003, 968, 1, RULE)


def png_chunk(kind, payload):
    checksum = zlib.crc32(kind + payload) & 0xffffffff
    return struct.pack('>I', len(payload)) + kind + payload + struct.pack('>I', checksum)


def encode_png():
    stride = WIDTH * 3
    scanlines = bytearray()
    for row in range(HEIGHT):
        scanlines.append(0)
        scanlines.extend(PIXELS[row * stride:(row + 1) * stride])
    header = struct.pack('>IIBBBBB', WIDTH, HEIGHT, 8, 2, 0, 0, 0)
    return (b'\x89PNG\r\n\x1a\n' + png_chunk(b'IHDR', header)
            + png_chunk(b'IDAT', zlib.compress(scanlines, 9))
            + png_chunk(b'IEND', b''))


def main():
    render()
    output_dir = os.environ.get('MAKEFUN_OUTPUT_DIR', '/output')
    os.makedirs(output_dir, exist_ok=True)
    destination = pathlib.Path(output_dir) / 'entry.png'
    destination.write_bytes(encode_png())
    try:
        os.chmod(destination, 0o644)
    except OSError:
        pass


if __name__ == '__main__':
    main()
