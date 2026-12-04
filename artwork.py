from language import tr
from functools import lru_cache
from math import ceil

from PIL import Image, ImageDraw, ImageFont
from reportlab.graphics.barcode import qrencoder as qr
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import mm
from reportlab.lib.utils import ImageReader
from reportlab.pdfgen.canvas import Canvas


@lru_cache(maxsize=4)
def matrix(text, correction="M", fixed_version=0):
    if not text.strip():
        raise ValueError(tr("URLまたは文字を入力してください。"))
    data = text.encode("utf-8")
    # UTF-8 ECI (12 bits), byte segment header, and payload.
    level = getattr(qr.QRErrorCorrectLevel, correction)
    versions = [fixed_version] if fixed_version else range(1, 41)
    for version in versions:
        blocks = qr.QRRSBlock.getRSBlocks(version, level)
        required = 12 + 4 + (8 if version < 10 else 16) + len(data) * 8
        if required <= sum(b.dataCount for b in blocks) * 8:
            break
    else:
        raise ValueError(tr("選択した設定の容量を超えました。型番を自動にするか、内容を短くしてください。"))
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


def compose(text, show, font_path, size, alignment, gap, correction="M", border=4, fixed_version=0, line_gap=None):
    cells = matrix(text, correction, fixed_version)
    scale = 960 // (len(cells) + 2 * border)
    side = scale * (len(cells) + 2 * border)
    height = side
    if show:
        font = ImageFont.truetype(font_path, size)
        lines = wrap(text, font, side - 64)
        default_gap = ceil(size * 0.15)
        step = sum(font.getmetrics()) + (default_gap if line_gap is None else line_gap)
        height += gap + step * (len(lines) - 1) + sum(font.getmetrics()) + default_gap + 24
        if height > 16000:
            raise ValueError(tr("画像が縦に長すぎます。改行や文字サイズを減らすか、文字の併記をオフにしてください。"))
    image = Image.new("RGB", (side, height), "white")
    draw = ImageDraw.Draw(image)
    for row, values in enumerate(cells):
        for col, dark in enumerate(values):
            if dark:
                x, y = (border + col) * scale, (border + row) * scale
                draw.rectangle((x, y, x + scale - 1, y + scale - 1), fill="black")
    if show:
        x, anchor = {"左揃え": (32, "la"), "中央": (side // 2, "ma"),
                     "右揃え": (side - 32, "ra")}[alignment]
        for i, line in enumerate(lines):
            draw.text((x, side + gap + i * step), line, font=font, anchor=anchor, fill="#172536")
    return image


def save_pdf(image, path):
    save_pages([image], path)


def save_pages(images, path):
    pdf = Canvas(str(path))
    pdf.setTitle("QR Code Studio")
    for image in images:
        width, height = (value * 72 / 300 for value in image.size)
        pdf.setPageSize((width, height))
        pdf.drawImage(ImageReader(image), 0, 0, width=width, height=height)
        pdf.showPage()
    pdf.save()

def save_a4(images, path, columns, rows):
    width, height = A4
    margin, gutter = 10 * mm, 2 * mm
    cell_w = (width - 2 * margin - (columns - 1) * gutter) / columns
    cell_h = (height - 2 * margin - (rows - 1) * gutter) / rows
    capacity = columns * rows
    pdf = Canvas(str(path), pagesize=A4)
    pdf.setTitle("QR Code Studio - A4")
    for index, image in enumerate(images):
        slot = index % capacity
        if index and slot == 0:
            pdf.showPage()
        row, col = divmod(slot, columns)
        scale = min(cell_w / image.width, cell_h / image.height)
        w, h = image.width * scale, image.height * scale
        x = margin + col * (cell_w + gutter) + (cell_w - w) / 2
        y = height - margin - row * (cell_h + gutter) - (cell_h + h) / 2
        pdf.drawImage(ImageReader(image), x, y, width=w, height=h)
    pdf.save()
