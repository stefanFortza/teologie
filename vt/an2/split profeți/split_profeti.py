import re
from pathlib import Path

import fitz  # PyMuPDF

# 1. Configurare căi
PDF_PATH = "biblia.pdf"  # Pune aici numele fișierului tău PDF
OUTPUT_DIR = Path("profeti_txt")
OUTPUT_DIR.mkdir(exist_ok=True)

# 2. Lista cărților în ordinea exactă din Biblia Ortodoxă (Sinodală)
# Verifică în PDF dacă titlurile sunt scrise cu majuscule sau diacritice diferite (ex: IEZECHIEL vs EZECHIEL)
CARTI = [
    "ISAIA",
    "IEREMIA",
    "PLÂNGERILE LUI IEREMIA",  # Opțional: o separă ca să nu intre la finalul lui Ieremia
    "IEZECHIEL",
    "DANIEL",  # Folosit doar ca bornă de oprire pentru Iezechiel
    "OSEA",
    "IOIL",
    "AMOS",
    "AVDIE",
    "IONA",
    "MIHEIA",
    "NAUM",
    "AVACUM",
    "SOFONIE",
    "AGHEU",
    "ZAHARIA",
    "MALEAHI",
    "TOBIT",  # Bornă de oprire după Maleahi (sau prima carte care urmează în PDF-ul tău)
]


def extract_and_split(pdf_path: str):
    doc = fitz.open(pdf_path)
    full_text = "\n".join(page.get_text("text") for page in doc)

    # Curățare de bază: elimină cratimele de despărțire în silabe la capăt de rând
    full_text = re.sub(r"-\n\s*", "", full_text)

    # Caută titlurile cărților când apar singure pe un rând
    pattern = r"(?m)^\s*(" + "|".join(re.escape(c) for c in CARTI) + r")\s*$"
    matches = list(re.finditer(pattern, full_text))

    if not matches:
        print(
            "Nu s-au găsit titlurile. Verifică cum sunt scrise în PDF (ex. cu/fără diacritice)."
        )
        return

    for i in range(len(matches) - 1):
        nume_carte = matches[i].group(1).strip()
        # Sărim peste cărțile care nu te interesează, folosite doar ca delimitatori
        if nume_carte in {"PLÂNGERILE LUI IEREMIA", "TOBIT"}:
            continue

        start = matches[i].start()
        end = matches[i + 1].start()
        continut = full_text[start:end].strip()

        # Salvare fișier individual
        filename = f"{i + 1:02d}_{nume_carte.lower().replace(' ', '_')}.txt"
        out_file = OUTPUT_DIR / filename
        out_file.write_text(continut, encoding="utf-8")
        print(f"Salvat: {out_file} ({len(continut)} caractere)")


if __name__ == "__main__":
    extract_and_split(PDF_PATH)
