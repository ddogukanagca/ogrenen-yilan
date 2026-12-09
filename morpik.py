"""Morpik: mor piksel uzaylı, projenin imzası (16x13 ızgara). Yalnız çizer."""

import pygame

# Harf -> renk. Noktalar boş.
RENKLER = {
    "k": (0x2A, 0x12, 0x40),   # dış çizgi
    "m": (0x8A, 0x4F, 0xD6),   # gövde
    "a": (0xB9, 0x8A, 0xF0),   # parlama
    "g": (0x6A, 0x35, 0xA8),   # gölge
    "d": (0x1A, 0x0E, 0x2B),   # göz ve ağız
    "w": (0xFF, 0xFF, 0xFF),   # göz ışıltısı
}

DESEN = [
    "...kk......kk...",
    "...kmk....kmk...",
    "...kmkkkkkkmk...",
    "...kaammmmmmk...",
    "..kammmmmmmmmk..",
    "..kmwddmmwddmk..",
    ".kmmdddmmdddmmk.",
    "kmkmdddmmdddmkmk",
    "kmkmmdmmmmdmmkmk",
    "kkkggmddddmggkkk",
    "..kggggggggggk..",
    "..kgkgk..kgkgk..",
    "..kkkkk..kkkkk..",
]


def morpik_ciz(ekran, konum, piksel=3):
    """Morpik'i konum (sol üst köşe) noktasına çizer. piksel: her kare kaç ekran pikseli."""
    x0, y0 = konum
    for y, satir in enumerate(DESEN):
        for x, harf in enumerate(satir):
            if harf in RENKLER:
                ekran.fill(RENKLER[harf], (x0 + x * piksel, y0 + y * piksel, piksel, piksel))


def morpik_boyutu(piksel=3):
    return (len(DESEN[0]) * piksel, len(DESEN) * piksel)
