"""Décodage du texte : **repris tel quel d'IE1** (ROM française YEEF rév. 0), à revérifier sur IE2 avant de s'y fier.

Le texte est en ASCII, avec :
- les lettres accentuées sur un octet, de 0xB1 à 0xCF : c'est le Latin-1 minuscule décalé (0xB1–0xC7 = à…ö,
  0xC8–0xCF = ø…ÿ ; le signe ÷ est sauté). Vues dans les textes : à â ç è é ê ë î ï ô ù û. Les autres codes de la
  plage sont déduits, pas encore vus. Aucune majuscule accentuée trouvée (« Etrange machine », « Equipe ») ;
- quelques symboles sur deux octets en Shift-JIS (ex. 0x8169 / 0x816A « （ » « ） », 0x8168 « ” »), et les textes
  restés en japonais, en Shift-JIS.
"""
from __future__ import annotations

ACCENTS: dict[int, str] = {0xB1 + i: chr(0xE0 + i) for i in range(0x17)} | {0xC8 + i: chr(0xF8 + i) for i in range(8)}
SEEN_ACCENTS = "àâçèéêëîïôùû"


def _is_sjis_lead(byte: int) -> bool:
    return 0x81 <= byte <= 0x9F or 0xE0 <= byte <= 0xEF


def decode(raw: bytes) -> str:
    """Décode un texte du jeu jusqu'au premier octet nul. Un octet inconnu est rendu par « \\xNN »."""
    out: list[str] = []
    i = 0
    while i < len(raw):
        byte = raw[i]
        if byte == 0:
            break
        if _is_sjis_lead(byte) and i + 1 < len(raw):
            try:
                out.append(raw[i:i + 2].decode("shift_jis"))
                i += 2
                continue
            except UnicodeDecodeError:
                pass
        if byte in ACCENTS:
            out.append(ACCENTS[byte])
        elif byte < 0x80:
            out.append(chr(byte))
        else:
            out.append(f"\\x{byte:02x}")
        i += 1
    return "".join(out)


def cstring(data: bytes, offset: int, size: int) -> str:
    """Texte d'un champ de taille fixe (complété par des octets nuls)."""
    return decode(data[offset:offset + size])
