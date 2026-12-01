"""Build the CTF presentation (.pptx) from the screenshots in ./screenshots.

    pip install python-pptx pillow
    python presentation/build_deck.py [out.pptx]

Burp screenshots expected (missing ones render as a labeled placeholder):
    burp_1_proxy.png      Proxy > HTTP history with the POST /api/v1/order selected
    burp_2_admin_v1.png   Repeater: role "admin" on /api/v1/order -> 403 "use the v2 API"
    burp_3_v2.png         Repeater: /api/v2/order, role admin, order 1001 -> admin_note
    burp_4_vault.png      Repeater: /api/v2/order, role admin, order 0000 -> secret
"""
import os
import sys

from PIL import Image
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.util import Inches, Pt

HERE = os.path.dirname(os.path.abspath(__file__))
SHOTS = os.path.join(HERE, "screenshots")
OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "Panther_Order_Tracker_CTF.pptx")

CRIMSON = RGBColor(0x77, 0x00, 0x00)
CRIMSON_LT = RGBColor(0xF4, 0xE6, 0xE6)
INK = RGBColor(0x1F, 0x1F, 0x1F)
MUTED = RGBColor(0x5F, 0x5F, 0x5F)
BG = RGBColor(0xFA, 0xFA, 0xFA)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)
PINK = RGBColor(0xF0, 0xD8, 0xD8)
CODE_BG = RGBColor(0x1E, 0x1E, 0x1E)
CODE_FG = RGBColor(0xD4, 0xD4, 0xD4)
GOLD = RGBColor(0xE8, 0xB9, 0x4A)
FRAME = RGBColor(0xD0, 0xD0, 0xD0)
FONT = "Arial"
MONO = "Courier New"

prs = Presentation()
prs.slide_width = Inches(10)
prs.slide_height = Inches(5.625)
BLANK = prs.slide_layouts[6]
missing = []


def bg(slide, color):
    slide.background.fill.solid()
    slide.background.fill.fore_color.rgb = color


def text(slide, x, y, w, h, runs, size=16, color=INK, bold=False, align=PP_ALIGN.LEFT,
         font=FONT, anchor=MSO_ANCHOR.TOP, space_after=0):
    tb = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = anchor
    for side in ("left", "right", "top", "bottom"):
        setattr(tf, f"margin_{side}", 0)
    paras = runs if isinstance(runs, list) else [runs]
    for i, p in enumerate(paras):
        para = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        para.alignment = align
        para.space_after = Pt(space_after)
        for seg, opts in (p if isinstance(p, list) else [(p, {})]):
            r = para.add_run()
            r.text = seg
            r.font.name = opts.get("font", font)
            r.font.size = Pt(opts.get("size", size))
            r.font.bold = opts.get("bold", bold)
            r.font.color.rgb = opts.get("color", color)
    return tb


def box(slide, x, y, w, h, fill, shape=MSO_SHAPE.ROUNDED_RECTANGLE, line=None):
    s = slide.shapes.add_shape(shape, Inches(x), Inches(y), Inches(w), Inches(h))
    s.fill.solid()
    s.fill.fore_color.rgb = fill
    if line is None:
        s.line.fill.background()
    else:
        s.line.color.rgb = line
        s.line.width = Pt(0.75)
    s.shadow.inherit = False
    if shape == MSO_SHAPE.ROUNDED_RECTANGLE:
        s.adjustments[0] = 0.08
    return s


def badge(slide, x, y, label, d=0.5, fill=CRIMSON, fg=WHITE, size=16):
    c = box(slide, x, y, d, d, fill, MSO_SHAPE.OVAL)
    tf = c.text_frame
    for side in ("left", "right", "top", "bottom"):
        setattr(tf, f"margin_{side}", 0)
    tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    p = tf.paragraphs[0]
    p.alignment = PP_ALIGN.CENTER
    r = p.add_run()
    r.text = label
    r.font.name, r.font.size, r.font.bold, r.font.color.rgb = FONT, Pt(size), True, fg


def arrow(slide, x, y, w=0.25, h=0.3):
    a = slide.shapes.add_shape(MSO_SHAPE.RIGHT_ARROW, Inches(x), Inches(y), Inches(w), Inches(h))
    a.fill.solid()
    a.fill.fore_color.rgb = MUTED
    a.line.fill.background()
    a.shadow.inherit = False


def title(slide, t, kicker=None):
    if kicker:
        text(slide, 0.5, 0.3, 9, 0.3, kicker.upper(), size=12, bold=True, color=CRIMSON)
    text(slide, 0.5, 0.55 if kicker else 0.35, 9, 0.9, t, size=26, bold=True)


def image(slide, name, x, y, max_w, max_h):
    """Place a screenshot scaled to fit the frame, centered, with a thin border."""
    path = os.path.join(SHOTS, name)
    if not os.path.exists(path):
        missing.append(name)
        box(slide, x, y, max_w, max_h, CRIMSON_LT)
        text(slide, x, y, max_w, max_h, f"Screenshot pending: {name}", size=16, bold=True, color=CRIMSON,
             align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)
        return
    with Image.open(path) as im:
        iw, ih = im.size
    scale = min(max_w / iw, max_h / ih)
    w, h = iw * scale, ih * scale
    px, py = x + (max_w - w) / 2, y + (max_h - h) / 2
    pic = slide.shapes.add_picture(path, Inches(px), Inches(py), Inches(w), Inches(h))
    pic.line.color.rgb = FRAME
    pic.line.width = Pt(0.75)


def side_notes(slide, x, y, w, h, items):
    text(slide, x, y, w, h, [[(head + " ", {"bold": True}), (body, {})] for head, body in items],
         size=14, space_after=12)


def shot_slide(kicker, ttl, img, notes_items, speaker, wide=False):
    s = prs.slides.add_slide(BLANK)
    bg(s, BG)
    title(s, ttl, kicker)
    if wide:
        # Full-width screenshot so Burp's text stays readable; notes become a one-line caption.
        image(s, img, 0.5, 1.15, 9.0, 3.75)
        cap = []
        for i, (head, body) in enumerate(notes_items):
            if i:
                cap.append(("   ·   ", {"color": MUTED}))
            cap += [(head + " ", {"bold": True, "color": CRIMSON}), (body, {})]
        text(s, 0.5, 5.0, 9.0, 0.4, [cap], size=13, align=PP_ALIGN.CENTER)
    else:
        image(s, img, 0.5, 1.5, 6.0, 3.65)
        side_notes(s, 6.8, 1.5, 2.7, 3.65, notes_items)
    s.notes_slide.notes_text_frame.text = speaker
    return s


def code(slide, x, y, w, h, lines, size=13):
    box(slide, x, y, w, h, CODE_BG)
    paras = []
    for ln in lines:
        segs = ln if isinstance(ln, list) else [(ln, {"color": CODE_FG})]
        paras.append([(t, dict(o, font=MONO)) for t, o in segs])
    text(slide, x + 0.2, y + 0.18, w - 0.4, h - 0.36, paras, size=size, color=CODE_FG, font=MONO)


# 1. Title ------------------------------------------------------------------
s = prs.slides.add_slide(BLANK)
bg(s, CRIMSON)
text(s, 0.8, 1.35, 8.4, 0.4, "CYB3801  |  CTF CHALLENGE", size=14, bold=True, color=GOLD)
text(s, 0.8, 1.8, 8.4, 1.0, "Panther Order Tracker", size=44, bold=True, color=WHITE)
text(s, 0.8, 2.75, 8.4, 0.9, "A web challenge solved by tampering with an API call in Burp Suite\n"
     "and decoding the flag in CyberChef", size=18, color=PINK)
text(s, 0.8, 4.4, 8.4, 0.4, "Bryson Noble  ·  Florida Tech  ·  github.com/brysonnoble/CYB3801_CTF", size=14, color=PINK)
s.notes_slide.notes_text_frame.text = (
    "Hi, I'm Bryson. For my CTF I built a web challenge called the Panther Order Tracker. A normal-looking "
    "order lookup page hides an admin API. Players use Burp Suite to make the right modified request, then "
    "decode the response with CyberChef. I'll walk through how it's built and then solve it live in screenshots.")

# 2. Concept + tools -----------------------------------------------------------
s = prs.slides.add_slide(BLANK)
bg(s, BG)
title(s, "Players must make an API call the website never makes on its own")
cards = [
    ("1", "The site", "A Flask order lookup form. Submit an order number and the page calls a JSON API."),
    ("2", "Burp Suite", "Intercept the API call, then edit and replay it in Repeater until the server leaks the flag."),
    ("3", "CyberChef", "The flag comes back hex, Base64 and ROT13 encoded. Peel the layers to read it."),
]
for i, (n, head, body) in enumerate(cards):
    x = 0.5 + i * 3.1
    box(s, x, 1.55, 2.8, 3.4, WHITE)
    badge(s, x + 0.25, 1.85, n)
    text(s, x + 0.25, 2.55, 2.3, 0.45, head, size=20, bold=True, color=CRIMSON)
    text(s, x + 0.25, 3.1, 2.3, 1.7, body, size=15)
s.notes_slide.notes_text_frame.text = (
    "Three tools. Python and Flask host the site. Burp Suite lets the player see and modify the API call. "
    "CyberChef turns the encoded response into the flag. The browser never makes the winning request, so "
    "the player has to work it out.")

# 3. The site ------------------------------------------------------------------
shot_slide("Before Burp · The target", "To a normal user, the site only looks up order status",
           "02_site_result.png",
           [("One input.", "An order number; 1001 to 1003 are valid."),
            ("JSON back.", "The page prints whatever the API returns."),
            ("Nothing hints at admin features", "in the visible UI.")],
           "This is what a player sees. Type an order number, click Check status, and the page shows the JSON "
           "the API sent back. Nothing on screen suggests there's more to it.")

# 4. Recon --------------------------------------------------------------------
s = prs.slides.add_slide(BLANK)
bg(s, BG)
title(s, "Recon: the page source and robots.txt both point at a v2 API", "Before Burp · Recon")
image(s, "03_source.png", 0.5, 1.5, 5.6, 3.2)
image(s, "04_robots.png", 6.4, 1.5, 3.1, 1.0)
side_notes(s, 6.4, 2.8, 3.1, 2.2, [
    ("JS comment:", '"admin tooling moved to the v2 API."'),
    ("The form hard-codes", 'role: "customer" in the request body.'),
    ("robots.txt", "disallows /api/v2/."),
])
s.notes_slide.notes_text_frame.text = (
    "Recon first. View source and you see the form's JavaScript builds a body with order_id and a hard-coded "
    "role of customer, plus a leftover comment saying admin tooling moved to the v2 API. robots.txt confirms "
    "a /api/v2/ path exists. That gives the player everything they need to start guessing.")

# 5-8. Burp ---------------------------------------------------------------------
shot_slide("Step 1 · Capture (Burp Proxy)", "HTTP history shows the API call behind the form",
           "burp_1_proxy.png",
           [("Request:", "POST /api/v1/order"),
            ("Body:", '{"order_id":"1001", "role":"customer"}'),
            ("Next:", "send it to Repeater.")],
           "With Burp's browser, submit order 1001 and open Proxy, HTTP history. There's the POST to /api/v1/order "
           "with our JSON body. The role field is what we're after, so right-click and send it to Repeater.", wide=True)
shot_slide("Step 2 · Escalate (Repeater)", 'role "admin" on v1 gets a 403 that names the v2 API',
           "burp_2_admin_v1.png",
           [("Edit:", 'role "customer" to "admin".'),
            ("Response:", "403, admins must use the v2 API.")],
           "In Repeater, change role to admin and send. v1 refuses, but the error message says admin requests "
           "belong on the v2 API. That's the nudge.", wide=True)
shot_slide("Step 3 · Switch API (Repeater)", "On /api/v2 the server accepts admin and leaks a hint",
           "burp_3_v2.png",
           [("Edit:", "path to /api/v2/order."),
            ("Response:", "adds an admin_note."),
            ("Hint:", '"Internal orders start at 0000."')],
           "Change the path to /api/v2/order, keep role admin. Now the server happily answers, and the admin "
           "version of the order includes a note: internal orders start at 0000.", wide=True)
shot_slide("Step 4 · Hit vault (Repeater)", "Order 0000 as admin returns the encoded flag",
           "burp_4_vault.png",
           [("Edit:", 'order_id to "0000".'),
            ("Response:", 'a hex "secret".'),
            ("Hint:", '"Layered encoding."')],
           "Ask for order 0000 and we hit the vault. The response has a long hex secret and a hint that it's "
           "layered encoding. Copy the secret over to CyberChef.", wide=True)

# 9. CyberChef -------------------------------------------------------------------
shot_slide("Decode · CyberChef", "From Hex, From Base64 and ROT13 recover the flag",
           "05_cyberchef.png",
           [("Recipe:", "From Hex, From Base64, ROT13."),
            ("Magic", "finds the first two layers automatically."),
            ("Flag:", "FIT{burp_r3p34t3r_m33ts_cyb3rch3f}")],
           "Paste the secret into CyberChef and build the recipe: From Hex, From Base64, then ROT13. Magic will "
           "spot the hex and Base64 on its own; ROT13 is the last step. Out comes the flag.")

# 10. Why it works ------------------------------------------------------------------
s = prs.slides.add_slide(BLANK)
bg(s, BG)
title(s, "The root cause is one line: the server trusts the request's role")
code(s, 0.5, 1.5, 5.4, 2.6, [
    "def read_body():",
    "    data = request.get_json()",
    [("    role = data.get(", {"color": CODE_FG}), ('"role"', {"color": GOLD, "bold": True}),
     (")", {"color": CODE_FG})],
    "",
    "@app.route('/api/v2/order')",
    "def order_v2():",
    [("    if role != ", {"color": CODE_FG}), ('"admin"', {"color": GOLD, "bold": True}),
     (": return 403", {"color": CODE_FG})],
], size=13)
text(s, 0.5, 4.25, 5.4, 0.4, "Simplified from app.py", size=12, color=MUTED)
side_notes(s, 6.3, 1.5, 3.2, 3.4, [
    ("The fix:", "derive the role from a server-side session after login, never from the request body."),
    ("Hiding v2", "from the UI didn't protect it; checking who is calling would have."),
])
s.notes_slide.notes_text_frame.text = (
    "Why does this work? The server reads role straight out of the JSON body and uses it to authorize v2. "
    "Anything in the request is under the player's control. The fix is to tie the role to an authenticated "
    "server-side session.")

# 11. Takeaways ----------------------------------------------------------------------
s = prs.slides.add_slide(BLANK)
bg(s, CRIMSON)
text(s, 0.5, 0.45, 9, 0.7, "What the challenge teaches", size=30, bold=True, color=WHITE)
lessons = [
    ("Never trust the client", "Roles and permissions belong on the server, tied to a session, not in a request body."),
    ("Hidden is not secured", "An endpoint the UI doesn't call is still reachable by anyone with a proxy."),
    ("Encoding is not encryption", "Hex, Base64 and ROT13 only slow an attacker down; they protect nothing."),
]
for i, (h, b) in enumerate(lessons):
    y = 1.45 + i * 1.05
    badge(s, 0.5, y, str(i + 1), d=0.55, fill=WHITE, fg=CRIMSON, size=18)
    text(s, 1.3, y - 0.05, 8.2, 0.4, h, size=20, bold=True, color=WHITE)
    text(s, 1.3, y + 0.35, 8.2, 0.5, b, size=15, color=PINK)
text(s, 0.5, 4.75, 9, 0.4, "Run it: docker compose up   ·   github.com/brysonnoble/CYB3801_CTF",
     size=14, color=GOLD, bold=True)
s.notes_slide.notes_text_frame.text = (
    "Three lessons: never trust the client, hiding an endpoint doesn't secure it, and encoding isn't "
    "encryption. The repo runs with one docker compose command and includes a solver script and writeup. "
    "Thanks, happy to take questions.")

prs.save(OUT)
print("saved", OUT)
if missing:
    print("MISSING screenshots:", ", ".join(missing))
