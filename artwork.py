from functools import lru_cache
from math import ceil

from PIL import Image, ImageDraw, ImageFont
from reportlab.graphics.barcode import qrencoder as qr
from reportlab.lib.utils import ImageReader
from reportlab.pdfgen.canvas import Canvas


@lru_cache(maxsize=1)
def matrix(text):
    if not text.strip():
        raise ValueError("URLまたは文字を入力してください。")
    data = text.encode("utf-8")
    # UTF-8 ECI (12 bits), byte segment header, and payload.
    level = qr.QRErrorCorrectLevel.M
    for version in range(1, 41):
        blocks = qr.QRRSBlock.getRSBlocks(version, level)
        required = 12 + 4 + (8 if version < 10 else 16) + len(data) * 8
        if required <= sum(b.dataCount for b in blocks) * 8:
            break
    else:
        raise ValueError("文字量がQRコードの容量を超えました。内容を短くしてください。")
    code = qr.QRCode(version, level)
    code.addData(qr.QRECI(26))
    code.addData(qr.QR8bitByte(data))
    code.make()
    return code.modules


def wrap(text, font, width):
    lines = []
    for paragraph in text.expandtabs(4).split("\n"):
        if not paragraph:
            lines.append("")
        while paragraph:
            lo, hi = 1, len(paragraph)
            while lo < hi:
                mid = (lo + hi + 1) // 2
                if font.getlength(paragraph[:mid]) <= width:
                    lo = mid
                else:
                    hi = mid - 1
            lines.append(paragraph[:lo])
            paragraph = paragraph[lo:]
    return lines


def compose(text, show, font_path, size, alignment, gap):
    cells = matrix(text)
    scale = 960 // (len(cells) + 8)
    side = scale * (len(cells) + 8)
    height = side
    if show:
        font = ImageFont.truetype(font_path, size)
        lines = wrap(text, font, side - 64)
        step = sum(font.getmetrics()) + ceil(size * 0.15)
        height += gap + step * len(lines) + 24
        if height > 16000:
            raise ValueError("画像が縦に長すぎます。改行や文字サイズを減らすか、文字の併記をオフにしてください。")
    image = Image.new("RGB", (side, height), "white")
    draw = ImageDraw.Draw(image)
    for row, values in enumerate(cells):
        for col, dark in enumerate(values):
            if dark:
                x, y = (4 + col) * scale, (4 + row) * scale
                draw.rectangle((x, y, x + scale - 1, y + scale - 1), fill="black")
    if show:
        x, anchor = {"左揃え": (32, "la"), "中央": (side // 2, "ma"),
                     "右揃え": (side - 32, "ra")}[alignment]
        for i, line in enumerate(lines):
            draw.text((x, side + gap + i * step), line, font=font, anchor=anchor, fill="#172536")
    return image


def save_pdf(image, path):
    width, height = (value * 72 / 300 for value in image.size)
    pdf = Canvas(str(path), pagesize=(width, height))
    pdf.setTitle("QR Code Studio")
    pdf.drawImage(ImageReader(image), 0, 0, width=width, height=height)
    pdf.showPage()
    pdf.save()
