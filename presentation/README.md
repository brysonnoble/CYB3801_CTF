# Presentation

Source for the ~7 minute class presentation on this challenge.

- Google Slides deck: <https://docs.google.com/presentation/d/13Bi6pfptbjCHXVjX587TKGqIuZPYGN5g-Dk8ASpuBTQ/edit>
- `build_deck.py` builds the .pptx from `screenshots/` (speaker notes included).
- `capture_screenshots.py` re-captures the site, page source, robots.txt and CyberChef shots
  with headless Edge (run the app first).

## Burp screenshots still needed

Run the app, open it in Burp's browser, then save these into `screenshots/`:

| File | What it shows |
|---|---|
| `burp_1_proxy.png` | Proxy > HTTP history, `POST /api/v1/order` selected, request + response visible |
| `burp_2_admin_v1.png` | Repeater: `"role":"admin"` on `/api/v1/order` → 403 "Use the v2 API" |
| `burp_3_v2.png` | Repeater: `/api/v2/order`, role admin, order `1001` → `admin_note` |
| `burp_4_vault.png` | Repeater: `/api/v2/order`, role admin, order `0000` → `secret` |

```bash
pip install python-pptx pillow
python presentation/build_deck.py
```
