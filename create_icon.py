"""
Script di utilità per generare l'icona dell'app MusicDown.
Esegui una volta: python create_icon.py
Richiede: pip install pillow
"""
from PIL import Image, ImageDraw, ImageFont
import os

SIZES = [16, 32, 48, 256]
OUTPUT_PATH = os.path.join("assets", "icon.ico")


def create_icon():
    images = []
    for size in SIZES:
        img = Image.new("RGBA", (size, size), (0, 0, 0, 0))
        draw = ImageDraw.Draw(img)

        # Sfondo cerchio blu
        margin = max(1, size // 16)
        draw.ellipse(
            [margin, margin, size - margin - 1, size - margin - 1],
            fill="#2196F3"
        )

        # Nota musicale (♪) + freccia giù
        # Su dimensioni piccole usiamo simboli semplici
        text = "♪"
        font_size = int(size * 0.45)
        try:
            font = ImageFont.truetype("C:/Windows/Fonts/seguiemj.ttf", font_size)
        except Exception:
            try:
                font = ImageFont.truetype("C:/Windows/Fonts/arial.ttf", font_size)
            except Exception:
                font = ImageFont.load_default()

        # Centra il testo
        try:
            bbox = draw.textbbox((0, 0), text, font=font)
            tw = bbox[2] - bbox[0]
            th = bbox[3] - bbox[1]
        except Exception:
            tw, th = font_size, font_size

        x = (size - tw) // 2 - (bbox[0] if 'bbox' in dir() else 0)
        y = (size - th) // 2 - (bbox[1] if 'bbox' in dir() else 0)
        draw.text((x, y), text, fill="white", font=font)

        # Piccola freccia verso il basso nell'angolo in basso a destra (solo per size >= 48)
        if size >= 48:
            arrow_size = size // 4
            ax = size - arrow_size - margin * 2
            ay = size - arrow_size - margin * 2
            # Triangolo freccia
            draw.polygon(
                [
                    (ax, ay),
                    (ax + arrow_size, ay),
                    (ax + arrow_size // 2, ay + arrow_size),
                ],
                fill="white"
            )

        images.append(img)

    os.makedirs("assets", exist_ok=True)
    images[0].save(
        OUTPUT_PATH,
        format="ICO",
        sizes=[(s, s) for s in SIZES],
        append_images=images[1:]
    )
    print(f"Icona creata: {OUTPUT_PATH}")


if __name__ == "__main__":
    create_icon()
