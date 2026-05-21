"""
Renders papka strukturasini yaratuvchi skript.

Ishlatish:
    python setup_renders.py

Keyin renders/ ichiga har bir kombinatsiya uchun .jpg rasmlarni joylashtiring.
"""

from pathlib import Path

CATEGORIES = ["oshxona", "shkaf", "garderob"]
MODELS     = ["model1", "model2", "model3"]
COLORS     = [
    "yongoq", "oq", "grafit", "qora_mat", "eman",
    "kulrang", "krem", "tabiiy_yogoch", "oltin_eman", "antrasit",
]

BASE = Path("renders")


def main() -> None:
    created = 0
    for cat in CATEGORIES:
        for mdl in MODELS:
            folder = BASE / cat / mdl
            folder.mkdir(parents=True, exist_ok=True)
            gitkeep = folder / ".gitkeep"
            if not gitkeep.exists():
                gitkeep.touch()
            created += 1
            print(f"  ✓  renders/{cat}/{mdl}/")

    print(f"\n{created} papka tayyor.")
    print("\nHar bir papkaga quyidagi ranglar uchun .jpg fayllar qo'ying:")
    print("  " + " | ".join(COLORS))
    print("\nMisol: renders/oshxona/model1/yongoq.jpg")


if __name__ == "__main__":
    main()
