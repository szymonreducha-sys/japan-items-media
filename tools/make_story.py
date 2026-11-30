"""Render a Japan Items Instagram story (1080x1920) in the house style.

Usage:
  python3 make_story.py --image product.jpg --category guitars --name "Fender Stratocaster" --out story.jpg

Categories: guitars, cameras, gaming, bags, audio, music (others fall back to the English title).
Needs: pillow numpy scipy rembg[cpu] (pip install --break-system-packages ...).
"""
import argparse, os
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance
from scipy import ndimage

HERE = os.path.dirname(os.path.abspath(__file__))
A = os.path.join(HERE, 'assets')
W, H = 1080, 1920
INK = (22, 20, 19)
RED = (190, 30, 34)
MUTED = (92, 82, 72)
DARK = np.array([150, 136, 119], float)
LIGHT = np.array([216, 208, 198], float)
SH_DX, SH_DY = -34, 30

CATS = {
    'guitars': ('GUITARS', 'ギター'),
    'music': ('MUSIC', 'ミュージック'),
    'cameras': ('CAMERAS', 'カメラ'),
    'gaming': ('RETRO GAMING', 'レトロゲーム'),
    'bags': ('DESIGNER BAGS', 'バッグ'),
    'audio': ('AUDIO', 'オーディオ'),
    'watches': ('WATCHES', '時計'),
    'gadgets': ('VINTAGE GADGETS', 'ガジェット'),
}

def font(n, s): return ImageFont.truetype(os.path.join(A, 'fonts', n), s)
CINZEL = 'cinzel-latin-400-normal.ttf'
CINZEL5 = 'cinzel-latin-500-normal.ttf'
CORM = 'cormorant-garamond-latin-500-normal.ttf'
CORMI = 'cormorant-garamond-latin-500-italic.ttf'

def jp_font_path(bold=False):
    for p in ['/usr/share/fonts/opentype/noto/NotoSerifCJK-%s.ttc' % ('Bold' if bold else 'Medium'),
              '/usr/share/fonts/opentype/noto/NotoSerifCJK-Regular.ttc',
              '/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc']:
        if os.path.exists(p): return p
    return None

def jfont(size, bold=False):
    p = jp_font_path(bold)
    return ImageFont.truetype(p, size, index=0) if p else None

def wall():
    yy, xx = np.mgrid[0:H, 0:W].astype(float)
    d = np.sqrt(((xx - W * 1.05) / W) ** 2 + ((yy + H * 0.05) / H) ** 2)
    t = np.clip(1.15 - d * 0.95, 0, 1) ** 1.3
    band = np.exp(-(((xx / W) + (yy / H) - 1.0) ** 2) / 0.35) * 0.25
    t = np.clip(t + band, 0, 1)
    arr = DARK[None, None] + (LIGHT - DARK)[None, None] * t[..., None]
    rng = np.random.default_rng(11)
    paper = rng.normal(0, 1, (H // 2, W // 2)).astype('float32')
    paper = np.array(Image.fromarray(((paper * 40) + 128).clip(0, 255).astype('uint8')).resize((W, H), Image.BICUBIC).filter(ImageFilter.GaussianBlur(1.2)), float) - 128
    arr += paper[..., None] * 0.09 + rng.normal(0, 1.3, (H, W, 1))
    return Image.fromarray(arr.clip(0, 255).astype('uint8'), 'RGB')

def cast(canvas, layer, depth=1.0, opacity=0.55, blur=14):
    a = layer.split()[3]
    for (dx, dy, bl, op) in [(SH_DX * depth, SH_DY * depth, blur, opacity), (SH_DX * depth * 0.25, SH_DY * depth * 0.25, 3, opacity * 0.55)]:
        s = Image.new('L', (W, H), 0)
        s.paste(a, (round(dx), round(dy)))
        s = s.filter(ImageFilter.GaussianBlur(bl)).point(lambda v, op=op: int(v * op))
        canvas.paste(Image.new('RGB', (W, H), (58, 46, 36)), (0, 0), s)
    canvas.paste(layer, (0, 0), layer)

def layer():
    L = Image.new('RGBA', (W, H), (0, 0, 0, 0)); return L, ImageDraw.Draw(L)

def tracked(d, cx, y, text, fnt, fill, track):
    ws = [d.textlength(ch, font=fnt) for ch in text]
    x = cx - (sum(ws) + track * (len(text) - 1)) / 2
    for ch, w in zip(text, ws):
        d.text((x, y), ch, font=fnt, fill=fill); x += w + track

def centered(d, cx, y, text, fnt, fill):
    d.text((cx - d.textlength(text, font=fnt) / 2, y), text, font=fnt, fill=fill)

def fit_text(d, text, name, size, maxw):
    while size > 24 and d.textlength(text, font=font(name, size)) > maxw: size -= 2
    return font(name, size)

def logo_on(L, key, width, cx, top):
    lg = Image.open(os.path.join(A, 'logo', key + '.png')).convert('RGBA')
    h = round(lg.height * width / lg.width)
    L.alpha_composite(lg.resize((width, h), Image.LANCZOS), (round(cx - width / 2), round(top)))

def jp_vertical(L, cx, top, text, size, fill):
    fnt = jfont(size)
    if not fnt: return
    y = top
    for ch in text:
        g = Image.new('RGBA', (size * 2, size * 2), (0, 0, 0, 0)); gd = ImageDraw.Draw(g)
        w = gd.textlength(ch, font=fnt)
        gd.text((size - w / 2, size * 0.45), ch, font=fnt, fill=fill)
        if ch in 'ー〜': g = g.rotate(-90, resample=Image.BICUBIC, center=(size, size * 0.45 + size * 0.6))
        L.alpha_composite(g, (round(cx - size), round(y - size * 0.45)))
        y += size * 1.12

def hanko(L, cx, cy, size=96):
    fnt = jfont(int(size * 4 * 0.40), bold=True)
    if not fnt: return
    S = size * 4
    m = Image.new('L', (S, S), 0); md = ImageDraw.Draw(m)
    md.rounded_rectangle((0, 0, S - 1, S - 1), radius=S // 10, fill=255)
    for k, ch in enumerate('厳選'):
        w = md.textlength(ch, font=fnt)
        md.text(((S - w) / 2, S * 0.04 + k * S * 0.45), ch, font=fnt, fill=0)
    rng = np.random.default_rng(5)
    holes = rng.random((S // 8, S // 8)) > 0.86
    holes = np.array(Image.fromarray((holes * 255).astype('uint8')).resize((S, S), Image.BILINEAR).filter(ImageFilter.GaussianBlur(3)), float) / 255
    m = Image.fromarray((np.array(m, float) * (1 - 0.55 * holes)).clip(0, 255).astype('uint8')).resize((size, size), Image.LANCZOS).rotate(-4, resample=Image.BICUBIC, expand=True)
    col = Image.new('RGBA', m.size, (178, 28, 32, 255)); col.putalpha(m.point(lambda v: int(v * 0.92)))
    L.alpha_composite(col, (round(cx - m.width / 2), round(cy - m.height / 2)))

def cutout(path):
    from rembg import remove, new_session
    im = Image.open(path).convert('RGB')
    o = remove(im, session=new_session('isnet-general-use'), post_process_mask=True)
    a = np.array(o); m = a[:, :, 3] > 20
    lab, n = ndimage.label(m)
    if n > 1:
        sz = ndimage.sum(m, lab, range(1, n + 1))
        keep = np.isin(lab, [i + 1 for i, v in enumerate(sz) if v >= 0.02 * sz.max()])
        a[:, :, 3] = np.where(ndimage.binary_dilation(keep, iterations=2), a[:, :, 3], 0)
        o = Image.fromarray(a)
    return o.crop(o.getbbox())

def render(product_rgba, category, name, out, label='NEW ARRIVAL'):
    title, kana = CATS.get(category, (category.upper(), ''))
    c = wall()
    L, d = layer()
    logo_on(L, 'wordmark', 330, W / 2, 270)
    tracked(d, W / 2, 340, title, fit_text(d, title, CINZEL5, 66, 860), INK, 12)
    d.line((W / 2 - 36, 442, W / 2 + 36, 442), fill=RED, width=3)
    cast(c, L, depth=0.6, blur=8)
    im = product_rgba
    sc = min(700 / im.width, 700 / im.height)
    im = im.resize((round(im.width * sc), round(im.height * sc)), Image.LANCZOS)
    P = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    P.alpha_composite(im, (round(W / 2 - im.width / 2), round(920 - im.height / 2)))
    cast(c, P, depth=1.5, opacity=0.72, blur=20)
    J = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    if kana: jp_vertical(J, 112, 560, kana, 58, INK + (205,))
    hanko(J, 948, 1452, 96)
    cast(c, J, depth=0.45, opacity=0.4, blur=6)
    L, d = layer()
    lf = font(CINZEL5, 28)
    d.text((990 - d.textlength(label, font=lf), 520), label, font=lf, fill=MUTED)
    if name:
        centered(d, W / 2, 1360, name, fit_text(d, name, CORM, 50, 760), INK)
    centered(d, W / 2, 1430, 'Hand-picked in Japan', font(CORMI, 44), MUTED)
    tracked(d, W / 2, 1560, 'JAPAN-ITEMS.COM', font(CINZEL5, 30), INK, 8)
    tracked(d, W / 2, 1625, 'SHIPS TO THE USA  ·  DUTIES INCLUDED', font(CINZEL5, 28), MUTED, 5)
    cast(c, L, depth=0.18, opacity=0.28, blur=3)
    c.save(out, quality=88, optimize=True, progressive=True)

if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('--image', required=True)
    ap.add_argument('--category', required=True)
    ap.add_argument('--name', default='')
    ap.add_argument('--label', default='NEW ARRIVAL')
    ap.add_argument('--out', required=True)
    a = ap.parse_args()
    render(cutout(a.image), a.category, a.name, a.out, a.label)
    print('saved', a.out)
