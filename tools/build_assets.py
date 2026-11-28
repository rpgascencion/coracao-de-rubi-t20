#!/usr/bin/env python3
"""
Gera todos os tokens (.webp 256x256 circulares com borda metálica T20) e ícones de itens
(.webp 128x128) locais do módulo coracao-de-rubi-t20.
Nenhuma URL externa é usada — 100% dos assets ficam empacotados no módulo.
"""
import os, glob, math
from PIL import Image, ImageDraw, ImageFilter, ImageEnhance, ImageOps, ImageChops

REPO = "/home/antigravity/rpgascencion/coracao-de-rubi-t20"
DRIVE_DIR = "/home/antigravity/.gemini/jetski/brain/v1/default/jetski_remote_agents_3p_devbox/a3cd2ffa-0bf3-4048-bca4-a3606c1b8a9d/scratch/cdr/drive_tokens"
GEN_DIR = "/home/antigravity/.gemini/jetski/brain/v1/default/jetski_remote_agents_3p_devbox/a3cd2ffa-0bf3-4048-bca4-a3606c1b8a9d"

TOKENS_OUT = os.path.join(REPO, "tokens")
ICONS_OUT = os.path.join(REPO, "icons")
os.makedirs(TOKENS_OUT, exist_ok=True)
os.makedirs(ICONS_OUT, exist_ok=True)


def find_gen(prefix):
    hits = sorted(glob.glob(os.path.join(GEN_DIR, prefix + "_*.jpg")))
    if not hits:
        hits = sorted(glob.glob(os.path.join(GEN_DIR, prefix + "_*.png")))
    return hits[-1] if hits else None


def load_img(path):
    im = Image.open(path)
    if im.mode != "RGBA":
        im = im.convert("RGBA")
    return im


FRAMES_DIR = "/home/antigravity/.gemini/jetski/brain/v1/default/jetski_remote_agents_3p_devbox/a3cd2ffa-0bf3-4048-bca4-a3606c1b8a9d/scratch/cdr/t20_frames"
_FRAME_CACHE = {}

# (filename, output_px, inner_mask_ratio)
FRAME_SPECS = {
    "1q":     ("ameaca_1q.png", 300, 0.89),
    "2q":     ("ameaca_2q.png", 360, 0.92),
    "3q":     ("ameaca_3q.png", 420, 0.925),
    "6q":     ("ameaca_6q.png", 512, 0.958),
    "pj":     ("pj_1q.png",     300, 0.885),
}


def get_frame(frame_key):
    if frame_key not in _FRAME_CACHE:
        fname, sz, mask_r = FRAME_SPECS.get(frame_key, FRAME_SPECS["1q"])
        fim = Image.open(os.path.join(FRAMES_DIR, fname)).convert("RGBA")
        if fim.size != (sz, sz):
            fim = fim.resize((sz, sz), Image.Resampling.LANCZOS)
        _FRAME_CACHE[frame_key] = (fim, sz, mask_r)
    return _FRAME_CACHE[frame_key]


def make_circular_token(im, out_path, frame_key="1q", trim=0.06, tint=None):
    """Recorta a arte em círculo e aplica a moldura oficial do Tormenta20 pelo tamanho da criatura."""
    frame_im, size, mask_r = get_frame(frame_key)
    w, h = im.size
    side = min(w, h)
    crop_side = max(16, int(side * (1.0 - trim * 2)))
    cx, cy = w // 2, h // 2
    box = (cx - crop_side // 2, cy - crop_side // 2, cx + crop_side // 2, cy + crop_side // 2)
    sq = im.crop(box).resize((size, size), Image.Resampling.LANCZOS)

    if tint:
        r_m, g_m, b_m = tint
        r, g, b, a = sq.split()
        r = r.point(lambda x: min(255, int(x * r_m)))
        g = g.point(lambda x: min(255, int(x * g_m)))
        b = b.point(lambda x: min(255, int(x * b_m)))
        sq = Image.merge("RGBA", (r, g, b, a))

    # Subtle contrast boost for VTT grid clarity
    rgb = sq.convert("RGB")
    rgb = ImageEnhance.Contrast(rgb).enhance(1.05)
    rgb = ImageEnhance.Sharpness(rgb).enhance(1.08)
    sq = rgb.convert("RGBA")

    # Circular alpha mask matching official T20 frame interior (no corner bleed, no inner gap)
    mask = Image.new("L", (size, size), 0)
    md = ImageDraw.Draw(mask)
    rad = int((size / 2.0) * mask_r)
    c = size // 2
    md.ellipse((c - rad, c - rad, c + rad, c + rad), fill=255)

    canvas = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    canvas.paste(sq, (0, 0), mask)
    canvas = Image.alpha_composite(canvas, frame_im)

    canvas.save(out_path, "WEBP", quality=86, method=6)


def make_emblem_token(out_path, bg1, bg2, accent, shape="hazard", frame_key="1q"):
    """Cria um token circular ilustrativo de alta nitidez com a moldura oficial do Tormenta20."""
    size = 360
    img = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    bg = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    cx = cy = size / 2.0
    max_r = size / 2.0
    px = bg.load()
    for y in range(size):
        for x in range(size):
            d = math.hypot(x - cx, y - cy)
            t = min(1.0, d / max_r)
            r = int(bg1[0] * (1 - t) + bg2[0] * t)
            g = int(bg1[1] * (1 - t) + bg2[1] * t)
            b = int(bg1[2] * (1 - t) + bg2[2] * t)
            px[x, y] = (r, g, b, 255)
    img = Image.alpha_composite(img, bg)
    d = ImageDraw.Draw(img)

    # Decorative inner runes / rings
    d.ellipse((46, 46, size - 46, size - 46), outline=(*accent, 95), width=3)
    d.ellipse((64, 64, size - 64, size - 64), outline=(*accent, 55), width=2)
    for ang in range(0, 360, 30):
        rad = math.radians(ang)
        x1, y1 = cx + math.cos(rad) * 114, cy + math.sin(rad) * 114
        x2, y2 = cx + math.cos(rad) * 134, cy + math.sin(rad) * 134
        d.line((x1, y1, x2, y2), fill=(*accent, 130), width=3)

    c = int(cx)
    if shape == "hazard":
        pts = [(c, 84), (c + 96, 250), (c - 96, 250)]
        d.polygon(pts, fill=(*accent, 45), outline=(*accent, 255))
        d.line(pts + [pts[0]], fill=(*accent, 255), width=10)
        d.rounded_rectangle((c - 11, 136, c + 11, 202), radius=5, fill=(*accent, 255))
        d.ellipse((c - 12, 214, c + 12, 238), fill=(*accent, 255))
    elif shape == "rotor":
        d.ellipse((c - 30, c - 30, c + 30, c + 30), fill=(*accent, 230), outline=(255, 255, 255, 200), width=4)
        for ang in [0, 60, 120, 180, 240, 300]:
            rad = math.radians(ang)
            x2, y2 = c + math.cos(rad) * 112, c + math.sin(rad) * 112
            d.line((c, c, x2, y2), fill=(*accent, 235), width=16)
            d.line((c, c, x2, y2), fill=(220, 245, 255, 220), width=6)
    elif shape == "bull":
        d.arc((78, 72, 282, 214), 170, 370, fill=(255, 210, 80, 255), width=22)
        d.polygon([(c, 274), (c - 66, 152), (c + 66, 152)], fill=(*accent, 235), outline=(255, 220, 120, 255))
        d.ellipse((c - 32, 180, c - 10, 198), fill=(255, 245, 160, 255))
        d.ellipse((c + 10, 180, c + 32, 198), fill=(255, 245, 160, 255))
    elif shape == "wyvern":
        d.polygon([(c, 108), (c - 110, 174), (c - 72, 244), (c, 198), (c + 72, 244), (c + 110, 174)], fill=(*accent, 225), outline=(255, 225, 160, 240))
        d.polygon([(c, 78), (c - 24, 146), (c, 270), (c + 24, 146)], fill=(255, 230, 170, 230))
    elif shape == "undead":
        d.ellipse((c - 62, 92, c + 62, 212), fill=(*accent, 230))
        d.rectangle((c - 38, 192, c + 38, 246), fill=(*accent, 230))
        d.ellipse((c - 38, 134, c - 10, 170), fill=(18, 14, 24, 255))
        d.ellipse((c + 10, 134, c + 38, 170), fill=(18, 14, 24, 255))
        d.polygon([(c, 174), (c - 10, 196), (c + 10, 196)], fill=(18, 14, 24, 255))
        for tx in [-22, -8, 8, 22]:
            d.line((c + tx, 218, c + tx, 246), fill=(18, 14, 24, 255), width=4)
    elif shape == "ritual":
        d.line((c, 68, c, 290), fill=(255, 190, 90, 255), width=13)
        d.polygon([(c, 54), (c - 26, 114), (c + 26, 114)], fill=(255, 70, 80, 255))
        for px0, py0 in [(104, 180), (256, 180), (180, 108), (180, 252)]:
            d.ellipse((px0 - 18, py0 - 18, px0 + 18, py0 + 18), fill=(*accent, 230), outline=(255, 230, 150, 255), width=4)
    elif shape == "lefeu_blade":
        for dx, dy in [(-84, -56), (84, -56), (-94, 32), (94, 32), (-62, 100), (62, 100)]:
            d.line((c, c, c + dx, c + dy), fill=(*accent, 230), width=14)
        d.ellipse((c - 46, c - 56, c + 46, c + 56), fill=(140, 18, 30, 255), outline=(255, 120, 90, 255), width=5)
        d.ellipse((c - 24, c - 18, c - 6, c), fill=(255, 210, 60, 255))
        d.ellipse((c + 6, c - 18, c + 24, c), fill=(255, 210, 60, 255))

    make_circular_token(img, out_path, frame_key=frame_key, trim=0.0)


def make_item_icon(out_path, kind, bg1, bg2, accent, subaccent=(245, 225, 175), badge=None, size=128):
    """Cria um ícone 128x128 .webp nítido e temático de Tormenta20 para armas, itens, artefatos e poderes."""
    img = Image.new("RGBA", (size, size), (0, 0, 0, 255))
    px = img.load()
    cx = cy = size / 2.0
    max_d = math.hypot(cx, cy)
    for y in range(size):
        for x in range(size):
            t = min(1.0, math.hypot(x - cx, y - cy) / max_d)
            r = int(bg1[0] * (1 - t) + bg2[0] * t)
            g = int(bg1[1] * (1 - t) + bg2[1] * t)
            b = int(bg1[2] * (1 - t) + bg2[2] * t)
            px[x, y] = (r, g, b, 255)

    d = ImageDraw.Draw(img)
    # Soft central radial glow
    glow = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    gd = ImageDraw.Draw(glow)
    gd.ellipse((24, 24, size - 24, size - 24), fill=(*accent, 75))
    glow = glow.filter(ImageFilter.GaussianBlur(12))
    img = Image.alpha_composite(img, glow)
    d = ImageDraw.Draw(img)

    c = size // 2
    if kind == "sword":
        d.line((28, 100, 98, 28), fill=(*subaccent, 255), width=10)
        d.line((32, 96, 98, 28), fill=(*accent, 255), width=4)
        d.polygon([(98, 28), (86, 30), (96, 40)], fill=(255, 255, 255, 255))
        d.line((32, 74, 54, 96), fill=(215, 170, 75, 255), width=7)
        d.ellipse((20, 94, 34, 108), fill=(*accent, 255), outline=(245, 210, 120, 255), width=2)
    elif kind == "dagger":
        d.polygon([(92, 32), (52, 66), (62, 76)], fill=(*subaccent, 255), outline=(*accent, 255))
        d.line((44, 62, 66, 84), fill=(215, 175, 85, 255), width=6)
        d.line((34, 94, 54, 74), fill=(70, 40, 45, 255), width=7)
        d.ellipse((55, 63, 67, 75), fill=(220, 25, 45, 255))
    elif kind == "spear":
        d.line((24, 104, 88, 40), fill=(170, 125, 75, 255), width=6)
        d.polygon([(106, 20), (74, 36), (92, 54)], fill=(*accent, 255), outline=(255, 235, 180, 255))
        d.polygon([(104, 22), (83, 39), (89, 45)], fill=(255, 240, 220, 230))
        d.ellipse((74, 42, 86, 54), fill=(255, 190, 70, 255))
    elif kind == "axe":
        d.line((30, 100, 92, 34), fill=(155, 105, 60, 255), width=7)
        d.pieslice((48, 16, 114, 82), 200, 350, fill=(*accent, 255), outline=(*subaccent, 255), width=3)
        d.pieslice((54, 22, 108, 76), 210, 340, fill=(*subaccent, 210))
    elif kind == "hammer":
        d.line((28, 100, 82, 46), fill=(155, 105, 60, 255), width=8)
        d.polygon([(62, 22), (104, 64), (88, 80), (46, 38)], fill=(*accent, 255), outline=(*subaccent, 255))
        d.line((62, 22, 104, 64), fill=(*subaccent, 255), width=3)
    elif kind == "flail":
        d.line((24, 102, 56, 70), fill=(155, 105, 60, 255), width=7)
        d.line((56, 70, 84, 44), fill=(195, 205, 215, 255), width=4)
        d.ellipse((68, 26, 104, 62), fill=(*accent, 255), outline=(*subaccent, 255), width=3)
        for ang in range(0, 360, 45):
            rad = math.radians(ang)
            d.line((86, 44, 86 + math.cos(rad) * 26, 44 + math.sin(rad) * 26), fill=(*subaccent, 255), width=3)
    elif kind == "mace":
        d.line((26, 102, 74, 54), fill=(155, 105, 60, 255), width=7)
        d.polygon([(74, 22), (106, 54), (74, 86), (42, 54)], fill=(*accent, 255), outline=(*subaccent, 255))
        d.ellipse((62, 42, 86, 66), fill=(*subaccent, 255))
    elif kind == "gun":
        d.polygon([(22, 74), (82, 46), (106, 34), (110, 52), (82, 62), (38, 88)], fill=(*accent, 255), outline=(*subaccent, 255))
        d.polygon([(18, 76), (44, 86), (34, 102), (16, 94)], fill=(135, 82, 44, 255))
    elif kind == "armor":
        d.polygon([(34, 30), (94, 30), (102, 58), (86, 98), (64, 106), (42, 98), (26, 58)], fill=(*accent, 255), outline=(*subaccent, 255))
        d.line((64, 34, 64, 102), fill=(*subaccent, 220), width=3)
        d.line((36, 56, 92, 56), fill=(*subaccent, 220), width=3)
    elif kind == "gauntlet":
        d.rounded_rectangle((38, 42, 90, 98), radius=12, fill=(*accent, 255), outline=(*subaccent, 255), width=3)
        for fx in [42, 54, 66, 78]:
            d.rounded_rectangle((fx, 24, fx + 10, 52), radius=4, fill=(*subaccent, 255), outline=(*accent, 255), width=2)
    elif kind == "ring":
        d.ellipse((32, 40, 96, 102), outline=(*subaccent, 255), width=11)
        d.polygon([(64, 22), (78, 38), (64, 52), (50, 38)], fill=(*accent, 255), outline=(255, 255, 255, 240))
    elif kind == "pendant":
        d.arc((36, 16, 92, 68), 180, 360, fill=(*subaccent, 255), width=4)
        d.ellipse((42, 46, 86, 98), fill=(*accent, 255), outline=(*subaccent, 255), width=4)
        d.ellipse((52, 56, 68, 72), fill=(255, 255, 255, 190))
    elif kind == "chalice":
        for ox in [-18, 18]:
            d.polygon([(c + ox - 16, 32), (c + ox + 16, 32), (c + ox + 8, 66), (c + ox - 8, 66)], fill=(*accent, 255), outline=(*subaccent, 255))
            d.line((c + ox, 66, c + ox, 92), fill=(*subaccent, 255), width=5)
            d.line((c + ox - 12, 92, c + ox + 12, 92), fill=(*subaccent, 255), width=5)
    elif kind == "bellows":
        # Parvathar elemental bellows
        d.polygon([(26, 36), (82, 48), (104, 64), (82, 80), (26, 92)], fill=(*accent, 255), outline=(*subaccent, 255))
        for y0 in [48, 64, 80]:
            d.line((34, y0, 78, y0), fill=(*subaccent, 200), width=3)
        d.ellipse((88, 52, 110, 76), fill=(255, 120, 40, 255), outline=(255, 240, 140, 255), width=3)
    elif kind == "potion":
        d.rectangle((54, 24, 74, 42), fill=(*subaccent, 255))
        d.ellipse((34, 40, 94, 102), fill=(*accent, 255), outline=(*subaccent, 255), width=4)
        d.ellipse((46, 52, 62, 68), fill=(255, 255, 255, 165))
    elif kind == "bomb":
        d.ellipse((30, 42, 94, 104), fill=(*accent, 255), outline=(*subaccent, 255), width=4)
        d.arc((62, 20, 104, 52), 180, 320, fill=(*subaccent, 255), width=5)
        d.ellipse((90, 20, 106, 36), fill=(255, 220, 80, 255))
    elif kind == "seed":
        d.ellipse((38, 28, 90, 100), fill=(*accent, 255), outline=(*subaccent, 255), width=4)
        d.line((64, 34, 64, 94), fill=(*subaccent, 200), width=3)
    elif kind == "gear":
        d.ellipse((34, 34, 94, 94), outline=(*accent, 255), width=14)
        for ang in range(0, 360, 45):
            rad = math.radians(ang)
            x2, y2 = c + math.cos(rad) * 44, c + math.sin(rad) * 44
            d.line((c + math.cos(rad) * 28, c + math.sin(rad) * 28, x2, y2), fill=(*subaccent, 255), width=9)
        d.ellipse((50, 50, 78, 78), fill=(*bg2, 255), outline=(*subaccent, 255), width=3)
    elif kind == "book":
        d.rounded_rectangle((30, 24, 98, 104), radius=6, fill=(*accent, 255), outline=(*subaccent, 255), width=4)
        d.line((42, 24, 42, 104), fill=(*subaccent, 220), width=3)
        d.polygon([(70, 44), (82, 64), (70, 84), (58, 64)], fill=(*subaccent, 235))
    elif kind == "gem":
        d.polygon([(64, 20), (96, 52), (82, 104), (46, 104), (32, 52)], fill=(*accent, 255), outline=(*subaccent, 255))
        d.polygon([(64, 24), (82, 54), (64, 96), (46, 54)], fill=(*subaccent, 145))
    elif kind == "power":
        # Radiant 8-point star / fist burst
        pts = []
        for i in range(16):
            rad = math.radians(i * 22.5 - 90)
            rr = 42 if i % 2 == 0 else 20
            pts.append((c + math.cos(rad) * rr, c + math.sin(rad) * rr))
        d.polygon(pts, fill=(*accent, 245), outline=(*subaccent, 255))
        d.ellipse((c - 15, c - 15, c + 15, c + 15), fill=(*subaccent, 255))
    elif kind == "rhond_prop":
        # Forged ruby-steel anvil crest + diamond spark
        d.polygon([(64, 18), (104, 64), (64, 110), (24, 64)], fill=(*accent, 215), outline=(*subaccent, 255))
        d.polygon([(64, 32), (88, 64), (64, 96), (40, 64)], fill=(*bg1, 220), outline=(*subaccent, 255))
        d.ellipse((c - 12, c - 12, c + 12, c + 12), fill=(*subaccent, 255))
    elif kind == "crown":
        d.polygon([(24, 86), (24, 44), (46, 62), (64, 34), (82, 62), (104, 44), (104, 86)], fill=(*accent, 255), outline=(*subaccent, 255))
    elif kind == "arrow":
        d.line((26, 102, 98, 30), fill=(*subaccent, 255), width=6)
        d.polygon([(104, 24), (80, 32), (96, 48)], fill=(*accent, 255))
        d.line((26, 102, 22, 86), fill=(*accent, 255), width=4)
        d.line((26, 102, 42, 106), fill=(*accent, 255), width=4)

    # Ornate RPG frame
    d.rectangle((2, 2, size - 3, size - 3), outline=(*subaccent, 235), width=3)
    d.rectangle((6, 6, size - 7, size - 7), outline=(*accent, 140), width=1)
    # Corner rivets
    for rx, ry in [(8, 8), (size - 12, 8), (8, size - 12), (size - 12, size - 12)]:
        d.ellipse((rx, ry, rx + 4, ry + 4), fill=(*subaccent, 255))

    img.save(out_path, "WEBP", quality=88, method=6)


def main():
    count_t = 0
    # 1. Process all 62 Drive source images with the OFFICIAL Tormenta20 frame by creature size
    # Sizes verified against Coração de Rubi 2ª Edição (JdA):
    # 1q = Médio/Pequeno, 2q = Grande, 3q = Enorme, 6q = Colossal, pj = Aliado/Parceiro
    drive_frames = {
        # Aliados / Parceiros (Moldura PJ 1q)
        "artemis": "pj", "galix": "pj", "goro-okazaki": "pj", "penellope": "pj",
        "masaru-yuudai": "pj", "k-golem": "pj", "lonien": "pj", "raisenzan": "pj",
        "vectorius": "pj", "ezequias-humano": "pj",
        # Ameaças Grandes (2q)
        "aranha-gigante": "2q", "mamae-glop": "2q", "gorlogg": "2q", "turba-zumbi": "2q",
        "abominacao-rubi": "2q", "guardiao-de-rubi": "2q", "troll-rubi": "2q",
        "enxame-de-papa-dim": "2q", "turba-zumbi-pantano": "2q",
        "bateria-artilharia": "2q", "golem-reconhecimento": "2q", "grupo-assalto-elite": "2q",
        # Ameaças Enormes (3q)
        "hidra": "3q", "bhalorg": "3q", "verme-do-pantano": "3q", "verme-gelo-larva": "3q",
        "thalliathos-dragao": "3q",
        # Ameaças Colossais (6q)
        "pudim-alvinegro": "6q",
    }
    for fname in sorted(os.listdir(DRIVE_DIR)):
        if not fname.endswith(".img"):
            continue
        slug = fname[:-4]
        if slug == "tormenta-bg":
            continue
        im = load_img(os.path.join(DRIVE_DIR, fname))
        fkey = drive_frames.get(slug, "1q")
        # Trim slightly more for Drive PNGs that already had thin community rings
        trim = 0.085 if fkey in ("1q", "pj") else 0.065
        make_circular_token(im, os.path.join(TOKENS_OUT, slug + ".webp"), frame_key=fkey, trim=trim)
        count_t += 1

    # 2. Process all 13 AI-generated AAA boss artworks with the OFFICIAL Tormenta20 frame by size
    gen_map = [
        ("token_arquemis_b", "arquemis-b", "6q", 0.06, None),
        ("token_reator_tormenta", "reator-de-tormenta", "3q", 0.08, None),
        ("token_rhond_deus_armas", "rhond-deus-das-armas", "2q", 0.12, None),
        ("token_ezequias_heldret", "ezequias-heldret", "2q", 0.05, None),
        ("token_cardeal_adramalek", "adramalek", "2q", 0.13, None),
        ("token_cardeal_eridibus", "eridibus-centopeia", "3q", 0.05, None),
        ("token_cardeal_eridibus", "eridibus-bisao", "3q", 0.05, (0.72, 0.92, 1.35)),
        ("token_cardeal_eridibus", "eridibus-lula", "3q", 0.05, (0.95, 0.65, 1.35)),
        ("token_cardeal_hashmalan", "hashmalan", "1q", 0.03, None),
        ("token_cardeal_queklain", "queklain", "2q", 0.05, None),
        ("token_conrad_kor_kovith", "conrad-kor-kovith", "1q", 0.13, None),
        ("token_espectros_corvo_hidra", "corvo-de-krauser", "6q", 0.12, None),
        ("token_diligencia_dracocerbera", "diligencia-dracocerbera", "6q", 0.12, None),
        ("token_elemental_corrompido", "elemental-corrompido", "6q", 0.12, None),
        ("token_lefeu_ezzayn", "lefeu-ezzayn", "3q", 0.07, None),
        ("token_lefeu_ezzayn", "lefeu-ezzayn-burodron", "3q", 0.07, (1.15, 0.95, 0.72)),
        ("token_lefeu_ezzayn", "lefeu-ezzayn-hurobakk", "3q", 0.07, (1.15, 0.80, 0.80)),
        ("token_lefeu_ezzayn", "lefeu-ezzayn-veridak", "3q", 0.07, (1.05, 0.78, 1.25)),
        ("token_espectros_corvo_hidra", "mariposa-aliado", "pj", 0.12, (0.78, 1.02, 1.22)),
    ]
    for prefix, slug, fkey, trim, tint in gen_map:
        src = find_gen(prefix)
        if src:
            make_circular_token(load_img(src), os.path.join(TOKENS_OUT, slug + ".webp"), frame_key=fkey, trim=trim, tint=tint)
            count_t += 1
        else:
            print("MISSING GEN:", prefix)

    # 3. Bespoke stylized circular tokens with OFFICIAL T20 frames for remaining creatures & ALL 7 Perigos Complexos
    emblem_tokens = [
        ("hidra-helicoide", (24, 48, 72), (8, 16, 28), (110, 210, 255), "rotor", "6q"),
        ("berbaram", (92, 22, 14), (28, 8, 6), (255, 118, 42), "bull", "2q"),
        ("manada-berbaram", (118, 18, 14), (36, 6, 6), (255, 168, 48), "bull", "3q"),
        ("lefeu-sarektril", (90, 12, 24), (24, 4, 10), (245, 70, 82), "lefeu_blade", "2q"),
        ("lefeu-zirradak", (72, 18, 56), (22, 6, 20), (225, 84, 156), "lefeu_blade", "1q"),
        ("esmagador-coletivo", (105, 16, 20), (30, 5, 8), (235, 62, 62), "lefeu_blade", "3q"),
        ("aparicao", (26, 36, 58), (10, 14, 26), (146, 210, 248), "undead", "1q"),
        ("esqueleto-de-elite", (48, 42, 36), (18, 16, 14), (225, 212, 182), "undead", "1q"),
        ("esqueleto-de-elite-arqueiro", (38, 46, 36), (14, 18, 14), (195, 225, 165), "undead", "1q"),
        ("ginete-de-serpe", (82, 34, 18), (28, 12, 8), (235, 142, 64), "wyvern", "1q"),
        ("revoada-de-serpes", (68, 22, 18), (24, 8, 8), (220, 92, 54), "wyvern", "3q"),
        ("reynard-arquimago", (36, 26, 78), (12, 10, 32), (168, 192, 255), "ritual", "pj"),
        # 7 Perigos Complexos (moldura oficial Ameaça 1q)
        ("perigo-fuga-papa-dim", (92, 68, 18), (28, 20, 6), (250, 198, 68), "hazard", "1q"),
        ("perigo-burocracia-arcana", (38, 42, 88), (14, 16, 34), (145, 178, 255), "hazard", "1q"),
        ("perigo-jogo-influencias", (96, 24, 24), (32, 8, 10), (245, 178, 72), "hazard", "1q"),
        ("perigo-desmoronamento", (28, 62, 88), (10, 24, 38), (156, 222, 255), "hazard", "1q"),
        ("perigo-perseguicao-celeste", (34, 28, 64), (12, 10, 24), (182, 152, 255), "hazard", "1q"),
        ("perigo-codigo-lefeu", (98, 14, 28), (30, 5, 10), (255, 86, 98), "hazard", "1q"),
        ("perigo-ritual-essencia", (112, 12, 26), (26, 4, 10), (255, 92, 92), "ritual", "2q"),
    ]
    for slug, c1, c2, acc, shp, fkey in emblem_tokens:
        make_emblem_token(os.path.join(TOKENS_OUT, slug + ".webp"), c1, c2, acc, shape=shp, frame_key=fkey)
        count_t += 1

    # 4. Generate ALL bespoke 128x128 .webp Item Icons
    RUBY_BG = ((84, 14, 22), (26, 5, 10))
    STEEL_BG = ((38, 46, 60), (14, 18, 26))
    GOLD_BG = ((72, 52, 20), (26, 18, 8))
    ALCH_BG = ((22, 62, 48), (8, 24, 20))
    ARC_BG = ((42, 24, 76), (14, 10, 30))
    FROST_BG = ((20, 54, 78), (8, 20, 34))

    icons = [
        # Armas
        ("arma-adaga-ultimo-suspiro", "dagger", *RUBY_BG, (220, 36, 54), (235, 235, 245)),
        ("arma-bacamarte", "gun", *STEEL_BG, (195, 165, 110), (240, 225, 190)),
        ("arma-presa-tempestade", "sword", *FROST_BG, (125, 212, 255), (235, 248, 255)),
        ("arma-espada-tormenta", "sword", *RUBY_BG, (245, 58, 72), (255, 195, 140)),
        ("arma-lamina-carmesim", "sword", *RUBY_BG, (255, 88, 48), (255, 228, 175)),
        ("arma-de-rhond", "sword", *GOLD_BG, (230, 56, 68), (250, 218, 130)),
        ("arma-lanca-rasgaceus", "spear", *FROST_BG, (95, 210, 255), (255, 242, 168)),
        ("arma-mangual-punicao", "flail", *RUBY_BG, (215, 55, 72), (230, 205, 155)),
        ("arma-martelo-implacavel", "hammer", *STEEL_BG, (235, 155, 58), (240, 230, 210)),
        ("arma-espada-vitoria", "sword", *GOLD_BG, (255, 215, 82), (255, 250, 220)),
        ("arma-maca-estilhacadora", "mace", *STEEL_BG, (180, 205, 230), (255, 210, 120)),
        ("arma-espada-devoradora", "sword", *ARC_BG, (196, 68, 225), (255, 195, 245)),
        ("arma-machado-aco-rubi", "axe", *RUBY_BG, (225, 64, 72), (245, 218, 160)),
        # Armaduras e Acessórios
        ("equip-manopla-anoes", "gauntlet", *RUBY_BG, (212, 62, 68), (238, 198, 118)),
        ("equip-pingente-sereia", "pendant", *FROST_BG, (152, 232, 248), (242, 248, 255)),
        ("equip-calices-mulk", "chalice", *ARC_BG, (186, 98, 225), (235, 220, 170)),
        ("equip-manoplas-moldador", "gauntlet", *GOLD_BG, (205, 128, 62), (245, 215, 160)),
        ("equip-anel-escudo-mental", "ring", *ARC_BG, (118, 178, 255), (232, 238, 255)),
        ("equip-couraca-caustica", "armor", *ALCH_BG, (124, 215, 78), (220, 240, 200)),
        ("equip-trajes-kirima", "armor", *FROST_BG, (162, 205, 235), (242, 246, 252)),
        ("equip-armadura-rubra", "armor", *RUBY_BG, (225, 42, 58), (250, 195, 110)),
        # Artefatos
        ("artefato-parvathar", "bellows", *GOLD_BG, (225, 92, 42), (255, 218, 125)),
        ("artefato-coracao-rubi", "spear", *RUBY_BG, (255, 36, 56), (255, 220, 120)),
        # Alquímicos e Consumíveis
        ("cons-antidoto-universal", "potion", *ALCH_BG, (74, 215, 112), (225, 245, 225)),
        ("cons-elixir-vida", "potion", *RUBY_BG, (242, 68, 86), (255, 225, 225)),
        ("cons-lancador-alquimico", "gun", *ALCH_BG, (92, 205, 148), (235, 220, 170)),
        ("cons-pomada-protetora", "potion", *STEEL_BG, (168, 185, 202), (232, 238, 245)),
        ("cons-tonico-revigorante", "potion", *GOLD_BG, (245, 188, 64), (255, 242, 200)),
        ("cons-licor-kraken", "potion", *ARC_BG, (74, 205, 152), (210, 245, 230)),
        ("cons-granada-uivantes", "bomb", *FROST_BG, (112, 208, 255), (238, 248, 255)),
        ("cons-granada-dissipar", "bomb", *ARC_BG, (172, 112, 255), (240, 225, 255)),
        ("cons-bomba-yuvalin", "bomb", *RUBY_BG, (245, 108, 42), (255, 225, 130)),
        ("cons-seiva-rubra", "potion", *RUBY_BG, (235, 42, 92), (255, 185, 210)),
        ("cons-sementes-carmesim", "seed", *RUBY_BG, (232, 48, 56), (255, 208, 142)),
        # Tesouros e História
        ("tes-tabuletas-aco-rubi", "book", *GOLD_BG, (198, 142, 74), (245, 218, 162)),
        ("tes-circulo-tallaka", "ring", *GOLD_BG, (235, 168, 58), (255, 232, 168)),
        ("tes-estudos-trolls", "book", *ALCH_BG, (132, 188, 96), (238, 235, 205)),
        ("tes-apito-raisenzan", "pendant", *FROST_BG, (148, 212, 255), (242, 248, 255)),
        ("tes-tiara-beluhga", "crown", *FROST_BG, (175, 230, 255), (255, 255, 255)),
        ("tes-engrenagem-yuvalin", "gear", *GOLD_BG, (224, 168, 68), (250, 228, 168)),
        ("tes-caderno-ezequias", "book", *RUBY_BG, (215, 58, 74), (245, 205, 150)),
        ("tes-essencia-cardeal", "gem", *RUBY_BG, (255, 62, 78), (255, 225, 155)),
        ("tes-flecha-aco-rubi", "arrow", *RUBY_BG, (232, 56, 68), (245, 225, 195)),
        # Poderes
        ("poder-mahou-jutsu", "power", *ARC_BG, (245, 152, 58), (255, 238, 180)),
        ("poder-rhond-arcanista", "rhond_prop", *ARC_BG, (158, 118, 255), (238, 228, 255)),
        ("poder-rhond-barbaro", "rhond_prop", *RUBY_BG, (235, 72, 48), (255, 218, 165)),
        ("poder-rhond-bardo", "rhond_prop", *ARC_BG, (235, 108, 192), (255, 228, 242)),
        ("poder-rhond-bucaneiro", "rhond_prop", *FROST_BG, (78, 198, 225), (238, 248, 255)),
        ("poder-rhond-cacador", "rhond_prop", *ALCH_BG, (92, 205, 108), (232, 252, 228)),
        ("poder-rhond-cavaleiro", "rhond_prop", *STEEL_BG, (186, 208, 232), (255, 235, 175)),
        ("poder-rhond-clerigo", "rhond_prop", *GOLD_BG, (250, 208, 92), (255, 248, 218)),
        ("poder-rhond-druida", "rhond_prop", *ALCH_BG, (124, 215, 82), (242, 248, 198)),
        ("poder-rhond-guerreiro", "rhond_prop", *RUBY_BG, (225, 58, 62), (250, 220, 165)),
        ("poder-rhond-inventor", "rhond_prop", *GOLD_BG, (232, 162, 58), (255, 238, 188)),
        ("poder-rhond-ladino", "rhond_prop", *STEEL_BG, (132, 146, 172), (235, 220, 185)),
        ("poder-rhond-lutador", "rhond_prop", *RUBY_BG, (242, 116, 48), (255, 228, 175)),
        ("poder-rhond-nobre", "rhond_prop", *GOLD_BG, (242, 194, 68), (255, 245, 205)),
        ("poder-rhond-paladino", "rhond_prop", *GOLD_BG, (255, 228, 112), (255, 255, 242)),
    ]
    count_i = 0
    for slug, kind, bg1, bg2, acc, sub in icons:
        make_item_icon(os.path.join(ICONS_OUT, slug + ".webp"), kind, bg1, bg2, acc, sub)
        count_i += 1

    print(f"Generated {count_t} local circular tokens in {TOKENS_OUT}")
    print(f"Generated {count_i} local item icons in {ICONS_OUT}")


if __name__ == "__main__":
    main()
