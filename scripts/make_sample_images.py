"""Generate SYNTHETIC test images (drawn, not photographed). CC0."""
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

OUT = Path(__file__).resolve().parents[1] / "sample_data"


def text_sign(name: str, lines: list[str], background: str) -> None:
    image = Image.new("RGB", (900, 420), "#cfd6dd")
    draw = ImageDraw.Draw(image)
    draw.rounded_rectangle((40, 60, 860, 360), 24, fill=background, outline="white", width=8)
    font = ImageFont.load_default(size=82)
    for index, line in enumerate(lines):
        draw.text((450, 160 + index * 110), line, font=font, fill="white", anchor="mm")
    image.save(OUT / name)


def traffic_light(state: str) -> None:
    image = Image.new("RGB", (480, 640), "#9fb8cc")
    draw = ImageDraw.Draw(image)
    draw.rectangle((228, 440, 252, 640), fill="#333333")
    draw.rounded_rectangle((170, 80, 310, 450), 28, fill="#151515")
    for index, (name, on, off) in enumerate((("red", "#ff2a1a", "#3a1512"),
                                             ("yellow", "#ffcc00", "#38300f"),
                                             ("green", "#00e676", "#0f3320"))):
        top = 100 + index * 115
        draw.ellipse((192, top, 288, top + 96), fill=on if name == state else off)
    image.save(OUT / f"synthetic_light_{state}.png")


if __name__ == "__main__":
    OUT.mkdir(exist_ok=True)
    text_sign("synthetic_sign_station.png", ["RAILWAY", "STATION"], "#14407a")
    text_sign("synthetic_sign_hospital.png", ["CITY", "HOSPITAL"], "#9b1c1c")
    for colour in ("red", "green"):
        traffic_light(colour)
