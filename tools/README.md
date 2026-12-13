# tools/

Code that generates the animated assets in `../assets`. Nothing here runs on GitHub; it's for regenerating locally.

| Script | Output |
|---|---|
| `hero.py` | `hero.gif` — banner with grid floor, glitch name, rotating HUD ring |
| `terminal.py` | `terminal.gif` — `whoami.go` typing animation |
| `svgs.py` | section headers, `hud.svg`, `timeline.svg`, project cards, `footer.svg` |
| `../scripts/telemetry.py` | `telemetry.svg` (runs daily in GitHub Actions) |

Setup:

```bash
pip install cairocffi numpy opencv-python fonttools brotli
# needs ffmpeg on PATH, and Orbitron, JetBrains Mono and Rajdhani installed as system fonts
python tools/hero.py && python tools/terminal.py && python tools/svgs.py
```

Edit the text constants at the top of each script (name, tagline, Go struct, timeline entries) and rerun.
