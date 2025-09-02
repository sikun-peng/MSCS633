#!/usr/bin/env python3
"""
AI QR Code Generator (smart QR with options)
- Generates a QR code image from a URL or arbitrary text
- Lets you set error-correction, colors, size, and optional logo overlay
- Validates input and saves a PNG

Usage:
  python week2.py --url https://www.bioxsystems.com --outfile output.png
"""

from __future__ import annotations
import argparse
import os
import re
from typing import Optional

# External deps (see requirements.txt)
import qrcode
from qrcode.constants import ERROR_CORRECT_L, ERROR_CORRECT_M, ERROR_CORRECT_Q, ERROR_CORRECT_H
from PIL import Image


URL_REGEX = re.compile(
    r"^(https?://)"
    r"([A-Za-z0-9-]+\.)+[A-Za-z]{2,}"
    r"(:\d+)?"
    r"(/[^\s]*)?$"
)

EC_MAP = {
    "l": ERROR_CORRECT_L,  # 7% of codewords can be restored
    "m": ERROR_CORRECT_M,  # 15%
    "q": ERROR_CORRECT_Q,  # 25%
    "h": ERROR_CORRECT_H,  # 30%
}


def is_url(s: str) -> bool:
    """Best-effort HTTP/HTTPS URL validation."""
    return bool(URL_REGEX.match(s))


def make_qr(
    data: str,
    outfile: str,
    ec_level: str = "m",
    box_size: int = 10,
    border: int = 4,
    fill_color: str = "black",
    back_color: str = "white",
    logo_path: Optional[str] = None,
    logo_scale: float = 0.2,
) -> str:
    """
    Build and save a QR code.

    Args:
        data: URL or text to encode
        outfile: path to write PNG
        ec_level: 'l'|'m'|'q'|'h' (error correction)
        box_size: pixel size of each QR box
        border: border width in boxes
        fill_color: QR foreground color
        back_color: background color
        logo_path: optional image to overlay at center
        logo_scale: logo size as fraction of QR width (0<scale<0.5 recommended)

    Returns:
        outfile path
    """
    ec = EC_MAP.get(ec_level.lower())
    if ec is None:
        raise ValueError("Invalid ec_level. Use one of: l, m, q, h")

    qr = qrcode.QRCode(
        error_correction=ec,
        box_size=box_size,
        border=border,
    )
    qr.add_data(data)
    qr.make(fit=True)

    img = qr.make_image(fill_color=fill_color, back_color=back_color).convert("RGBA")

    if logo_path and os.path.exists(logo_path):
        logo = Image.open(logo_path).convert("RGBA")
        # Scale logo
        qr_w, qr_h = img.size
        target_w = int(qr_w * logo_scale)
        # keep aspect ratio
        ratio = target_w / float(logo.size[0])
        target_h = int(logo.size[1] * ratio)
        logo = logo.resize((target_w, target_h), Image.LANCZOS)
        # Paste centered with alpha
        pos = ((qr_w - target_w) // 2, (qr_h - target_h) // 2)
        img.alpha_composite(logo, dest=pos)

    # Ensure output directory exists
    os.makedirs(os.path.dirname(outfile) or ".", exist_ok=True)
    img.save(outfile, format="PNG")
    return outfile


def parse_args() -> argparse.Namespace:
    p = argparse.ArgumentParser(description="Generate a QR code from a URL or text.")
    g = p.add_mutually_exclusive_group(required=True)
    g.add_argument("--url", type=str, help="URL to encode (e.g., https://www.bioxsystems.com/)")
    g.add_argument("--text", type=str, help="Arbitrary text to encode instead of a URL.")
    p.add_argument("--outfile", type=str, default="output/biox_qr.png", help="Output PNG path.")
    p.add_argument("--ec", type=str, default="m", choices=["l", "m", "q", "h"], help="Error-correction level.")
    p.add_argument("--box-size", type=int, default=10, help="Pixel size of each QR box.")
    p.add_argument("--border", type=int, default=4, help="Border width (boxes).")
    p.add_argument("--fill", type=str, default="black", help="QR color.")
    p.add_argument("--back", type=str, default="white", help="Background color.")
    p.add_argument("--logo", type=str, default=None, help="Optional path to a logo to overlay at center (PNG recommended).")
    p.add_argument("--logo-scale", type=float, default=0.20, help="Logo width as fraction of QR width (0<scale<0.5).")
    return p.parse_args()


def main() -> None:
    args = parse_args()
    payload = args.text if args.text is not None else args.url

    # Gentle validation and tip
    if args.url and not is_url(args.url):
        raise SystemExit("Error: --url looks invalid. Did you include 'http://' or 'https://' ?")

    out = make_qr(
        data=payload,
        outfile=args.outfile,
        ec_level=args.ec,
        box_size=args.box_size,
        border=args.border,
        fill_color=args.fill,
        back_color=args.back,
        logo_path=args.logo,
        logo_scale=args.logo_scale,
    )
    print(f"QR code saved to: {out}")


if __name__ == "__main__":
    main()