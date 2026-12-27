#!/usr/bin/env python3
"""Save one PNG per slide of a rendered RevealJS deck, for review of layout.

    python tools/capture.py _site/2027-01/sessions/gpu/07-attention-kernels/slides.html out/
"""
import sys
from pathlib import Path

from playwright.sync_api import sync_playwright


def main(deck: str, out: str) -> None:
    out_dir = Path(out)
    out_dir.mkdir(parents=True, exist_ok=True)
    with sync_playwright() as p:
        page = p.chromium.launch().new_page(viewport={"width": 1280, "height": 720})
        page.goto(Path(deck).resolve().as_uri())
        page.wait_for_function("window.Reveal && Reveal.isReady()")
        page.evaluate("Reveal.configure({transition: 'none', fragments: false})")
        n = page.evaluate("Reveal.getTotalSlides()")
        for i in range(n):
            page.wait_for_timeout(150)
            page.screenshot(path=str(out_dir / f"slide-{i + 1:02d}.png"))
            page.evaluate("Reveal.next()")
    print(f"{n} slides written to {out_dir}")


if __name__ == "__main__":
    main(*sys.argv[1:3])
