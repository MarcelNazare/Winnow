from __future__ import annotations

from dataclasses import dataclass

from winnow_engine.config import BrandKitConfig


def hex_to_ass_color(hex_color: str, alpha: int = 0) -> str:
    """Convert #RRGGBB (or RRGGBB) to ASS &HAABBGGRR format."""
    cleaned = hex_color.strip().lstrip("#")
    if len(cleaned) != 6:
        cleaned = "FFFFFF"
    r = cleaned[0:2].upper()
    g = cleaned[2:4].upper()
    b = cleaned[4:6].upper()
    a = f"{max(0, min(255, alpha)):02X}"
    return f"&H{a}{b}{g}{r}"


@dataclass(frozen=True)
class CaptionStyleSpec:
    name: str
    font_name: str
    font_size: int
    bold: int
    primary_ass: str
    accent_ass: str
    outline_ass: str
    back_ass: str
    outline: float
    shadow: float
    alignment: int
    margin_v: int
    uppercase: bool = False


def resolve_caption_style(style_name: str, brand_kit: BrandKitConfig | None = None) -> CaptionStyleSpec:
    bk = brand_kit or BrandKitConfig()
    primary = hex_to_ass_color(bk.primary_color)
    accent = hex_to_ass_color(bk.accent_color)
    margin_v = 260 if bk.position == "bottom" else 760
    alignment = 2 if bk.position == "bottom" else 5

    if style_name == "minimal":
        return CaptionStyleSpec(
            name="minimal",
            font_name=bk.font_family or "Inter",
            font_size=max(42, bk.font_size - 8),
            bold=0,
            primary_ass=primary,
            accent_ass=accent,
            outline_ass="&H000A0A0B",
            back_ass="&H800A0A0B",
            outline=2.0,
            shadow=1.0,
            alignment=alignment,
            margin_v=margin_v,
            uppercase=False,
        )
    if style_name == "bold":
        return CaptionStyleSpec(
            name="bold",
            font_name=bk.font_family or "Inter",
            font_size=bk.font_size + 8,
            bold=-1,
            primary_ass=primary,
            accent_ass=accent,
            outline_ass="&H000A0A0B",
            back_ass="&HA00A0A0B",
            outline=4.0,
            shadow=2.0,
            alignment=alignment,
            margin_v=margin_v,
            uppercase=True,
        )
    # Default: "founder"
    return CaptionStyleSpec(
        name="founder",
        font_name=bk.font_family or "Inter",
        font_size=bk.font_size,
        bold=-1,
        primary_ass=primary,
        accent_ass=accent,
        outline_ass="&H000A0A0B",
        back_ass="&H900A0A0B",
        outline=3.0,
        shadow=1.5,
        alignment=alignment,
        margin_v=margin_v,
        uppercase=False,
    )
