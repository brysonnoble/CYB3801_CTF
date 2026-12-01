# Presentation

Source for the ~7 minute class presentation on this challenge.

- Google Slides deck: <https://docs.google.com/presentation/d/13Bi6pfptbjCHXVjX587TKGqIuZPYGN5g-Dk8ASpuBTQ/edit>
- `build_deck.py` builds the .pptx from `screenshots/` (speaker notes included).
- `capture_screenshots.py` re-captures the site, page source, robots.txt and CyberChef shots
  with headless Edge (run the app first).

## Screenshots

All shots are in `screenshots/`. The Burp ones (`burp_1_proxy.png` to `burp_4_vault.png`) were captured
from Burp Suite Community (Proxy > HTTP history, then Repeater) with the message editor font set to
Consolas 18pt so they stay readable on a slide.

```bash
pip install python-pptx pillow
python presentation/build_deck.py
```
