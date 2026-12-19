"""The motion GIF of the live demo, rendered frame by frame: renderAt(t) in build/index.html draws any moment of the
5-second tour, so the GIF is smooth even where headless Chrome renders slowly. Uses the capture tool's browser and encoder.

    PYTHONPATH=/home/autopilot/automated-freelancer .venv/bin/python gif.py ../index.html ../entry-shots/motion.gif
"""
import asyncio
import base64
import io
import sys
from pathlib import Path

from PIL import Image

from autopilot.site_capture import _browser, _open_page, make_gif


async def frames_of(html: Path, seconds: float, fps: float, width: int, height: int) -> list:
    out = []
    async with _browser(width, height) as cdp:
        await _open_page(cdp, html, width, height, settle=2.0)
        for k in range(int(round(seconds * fps))):
            await cdp.js(f"renderAt({k / fps:.4f})")
            await asyncio.sleep(0.04)
            shot = await cdp.call("Page.captureScreenshot", {"format": "png"})
            out.append(Image.open(io.BytesIO(base64.b64decode(shot["data"]))).convert("RGB"))
    return out


if __name__ == "__main__":
    html, gif = Path(sys.argv[1]).resolve(), Path(sys.argv[2]).resolve()
    fps = 12.0
    frames = asyncio.run(frames_of(html, 5.0, fps, 1200, 750))
    res = make_gif(frames, gif, fps)
    print("wrote", res, len(frames), "frames", round(res.stat().st_size / 1024), "KB")
