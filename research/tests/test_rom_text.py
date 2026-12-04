"""Tests du décodage du texte (sans la ROM : octets recopiés des tables, voir research/rom_names.md)."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))

from rom_text import ACCENTS, SEEN_ACCENTS, cstring, decode


def test_accents_seen_in_the_rom() -> None:
    assert decode(b"Eau min\xbarale") == "Eau minérale"
    assert decode(b"fra\xbfche") == "fraîche"
    assert decode(b"coll\xb9ge") == "collège"
    assert decode(b"Voyage \xb1 la Royal Academy!") == "Voyage à la Royal Academy!"
    assert decode(b"rue commer\xb8ante") == "rue commerçante"
    assert decode(b"h\xc5pital") == "hôpital"
    assert decode(b"gr\xb3ce") == "grâce"
    assert decode(b"m\xbbl\xbae") == "mêlée"
    assert decode(b"No\xbcl") == "Noël"
    assert decode(b"Samoura\xc0") == "Samouraï"
    assert decode(b"O\xc9 est-il") == "Où est-il"
    assert decode(b"co\xcbte") == "coûte"


def test_every_seen_accent_is_in_the_table() -> None:
    assert set(SEEN_ACCENTS) <= set(ACCENTS.values())


def test_shift_jis_symbols_and_japanese() -> None:
    assert decode(b"D\xbafi \x81iclasse\x81j") == "Défi （classe）"
    assert decode(b"\x96\xa2\x92\xe8") == "未定"


def test_stops_at_nul_and_marks_unknown_bytes() -> None:
    assert cstring(b"Lait\x00\x00junk", 0, 10) == "Lait"
    assert decode(b"a\xa5b") == "a\\xa5b"
