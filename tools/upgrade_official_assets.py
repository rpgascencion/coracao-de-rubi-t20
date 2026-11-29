#!/usr/bin/env python3
"""
Atualiza os assets do coracao-de-rubi-t20 para v1.2.0 usando artes, capas, mapas e
tokens OFICIAIS da Jambô Editora (T20 - Coração de Rubi.pdf, Revista-T20-Extras e
pacote oficial de 331 tokens Tormenta20), preservando 100% de assets locais em .webp
com molduras oficiais T20 por tamanho.
"""
import os, glob, json
from PIL import Image, ImageDraw, ImageEnhance

REPO = "/home/antigravity/rpgascencion/coracao-de-rubi-t20"
SCRATCH_CDR = "/home/antigravity/.gemini/jetski/brain/v1/default/jetski_remote_agents_3p_devbox/a3cd2ffa-0bf3-4048-bca4-a3606c1b8a9d/scratch/cdr"
PDF_FIXED = f"{SCRATCH_CDR}/pdf_imgs_fixed"
PACK331 = f"{SCRATCH_CDR}/t20_pack331"
RT20_OFF = "/home/antigravity/.gemini/jetski/brain/v1/default/jetski_remote_agents_3p_devbox/a3cd2ffa-0bf3-4048-bca4-a3606c1b8a9d/scratch/ddd/official_extras"
FRAMES_DIR = f"{SCRATCH_CDR}/t20_frames"

COVERS_OUT = f"{REPO}/covers"
HANDOUTS_OUT = f"{REPO}/handouts"
TOKENS_OUT = f"{REPO}/tokens"
MAPS_OUT = f"{REPO}/maps"
for d in (COVERS_OUT, HANDOUTS_OUT, TOKENS_OUT):
    os.makedirs(d, exist_ok=True)

FRAME_SPECS = {
    "1q": ("ameaca_1q.png", 300, 0.89),
    "2q": ("ameaca_2q.png", 360, 0.92),
    "3q": ("ameaca_3q.png", 420, 0.925),
    "6q": ("ameaca_6q.png", 512, 0.958),
    "pj": ("pj_1q.png",     300, 0.885),
}
_FC = {}

def get_frame(fkey):
    if fkey not in _FC:
        fn, sz, mr = FRAME_SPECS[fkey]
        im = Image.open(os.path.join(FRAMES_DIR, fn)).convert("RGBA")
        if im.size != (sz, sz):
            im = im.resize((sz, sz), Image.Resampling.LANCZOS)
        _FC[fkey] = (im, sz, mr)
    return _FC[fkey]

def cdr_pdf(idx):
    hits = sorted(glob.glob(f"{PDF_FIXED}/cdr_{idx:03d}_*.jpg"))
    if not hits:
        raise FileNotFoundError(f"Missing cdr_{idx:03d}")
    return hits[0]

def make_framed_token(src_path, slug, fkey="1q", trim=0.05, top_bias=0.14, tint=None):
    frame_im, size, mask_r = get_frame(fkey)
    im = Image.open(src_path).convert("RGBA")
    w, h = im.size
    side = min(w, h)
    crop_side = max(16, int(side * (1.0 - trim * 2)))
    cx = w // 2
    if h > w * 1.08:
        top = int((h - crop_side) * top_bias)
        cy = top + crop_side // 2
    else:
        cy = h // 2
    x0 = max(0, min(w - crop_side, cx - crop_side // 2))
    y0 = max(0, min(h - crop_side, cy - crop_side // 2))
    sq = im.crop((x0, y0, x0 + crop_side, y0 + crop_side)).resize((size, size), Image.Resampling.LANCZOS)

    if tint:
        rm, gm, bm = tint
        r, g, b, a = sq.split()
        r = r.point(lambda x: min(255, int(x * rm)))
        g = g.point(lambda x: min(255, int(x * gm)))
        b = b.point(lambda x: min(255, int(x * bm)))
        sq = Image.merge("RGBA", (r, g, b, a))

    rgb = ImageEnhance.Sharpness(ImageEnhance.Contrast(sq.convert("RGB")).enhance(1.06)).enhance(1.08)
    sq = rgb.convert("RGBA")

    mask = Image.new("L", (size, size), 0)
    rad = int((size / 2.0) * mask_r)
    c = size // 2
    ImageDraw.Draw(mask).ellipse((c - rad, c - rad, c + rad, c + rad), fill=255)
    canvas = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    canvas.paste(sq, (0, 0), mask)
    canvas = Image.alpha_composite(canvas, frame_im)
    canvas.save(f"{TOKENS_OUT}/{slug}.webp", "WEBP", quality=86, method=3)

def save_native_jambo_token(rel_path, slug):
    im = Image.open(os.path.join(RT20_OFF, rel_path)).convert("RGBA")
    w, h = im.size
    target = 512 if max(w, h) >= 1200 else (440 if max(w, h) >= 800 else (380 if max(w, h) >= 500 else 300))
    if max(w, h) > target:
        im = im.resize((target, target), Image.Resampling.LANCZOS)
    im.save(f"{TOKENS_OUT}/{slug}.webp", "WEBP", quality=86, method=3)

# 1. ALL 6 OFFICIAL ADVENTURE COVERS from T20 - Coração de Rubi.pdf
COVERS = {
    "av1": 4,   # Yuvalin splash
    "av2": 8,   # Minas Heldret splash
    "av3": 16,  # Bac Arat / Aslothia splash
    "av4": 20,  # Vectora / Dirigibles splash
    "av5": 24,  # Purist Siege of Yuvalin splash
    "av6": 1,   # Coração de Rubi / Ahar'kadhan cover
}
for av, idx in COVERS.items():
    im = Image.open(cdr_pdf(idx)).convert("RGB")
    im.thumbnail((600, 820), Image.Resampling.LANCZOS)
    im.save(f"{COVERS_OUT}/{av}.webp", "WEBP", quality=84, method=3)
print(f"Built {len(COVERS)} official book Adventure covers.")

# 2. 5 OFFICIAL BOOK MAPS added to maps/av1 & maps/av2 + update maps_manifest.json
OFFICIAL_BOOK_MAPS = [
    ("av1", "yuvalin-mapa-oficial-livro.webp",               2,  "Mapa Oficial da Cidade de Yuvalin (Livro Oficial)", 24),
    ("av2", "minas-heldret-1o-andar-oficial-livro.webp",     10, "Minas Heldret — 1º Andar: Mineradores Perdidos (Livro Oficial)", 20),
    ("av2", "minas-heldret-2o-andar-oficial-livro.webp",     11, "Minas Heldret — 2º Andar: A Sede de Vingança (Livro Oficial)", 20),
    ("av2", "minas-heldret-3o-andar-oficial-livro.webp",     13, "Minas Heldret — 3º Andar: As Sobras da Guerra (Livro Oficial)", 20),
    ("av2", "minas-heldret-4o-andar-oficial-livro.webp",     15, "Minas Heldret — 4º Andar: Os Segredos de Tallaka (Livro Oficial)", 20),
]
manifest_path = f"{SCRATCH_CDR}/maps_manifest.json"
manifest = json.load(open(manifest_path))
existing_paths = {m["path"] for m in manifest}
added_maps = 0
for av, fname, idx, title, cols in OFFICIAL_BOOK_MAPS:
    im = Image.open(cdr_pdf(idx)).convert("RGB")
    im.thumbnail((1800, 1800), Image.Resampling.LANCZOS)
    outp = f"{MAPS_OUT}/{av}/{fname}"
    im.save(outp, "WEBP", quality=82, method=3)
    mpath = f"modules/coracao-de-rubi-t20/maps/{av}/{fname}"
    if mpath not in existing_paths:
        manifest.insert(0 if av == "av1" else len(manifest), {
            "folder": av, "name": title, "orig_name": fname, "path": mpath,
            "width": im.width, "height": im.height,
            "grid_hint": cols, "size_kb": os.path.getsize(outp) // 1024,
        })
        added_maps += 1
json.dump(manifest, open(manifest_path, "w"), ensure_ascii=False, indent=2)
print(f"Saved {len(OFFICIAL_BOOK_MAPS)} official book maps ({added_maps} newly added to manifest; total={len(manifest)}).")

# 3. OFFICIAL BOOK HANDOUTS (for packs/diarios!)
HANDOUTS = [
    ("01_yuvalin_mapa_oficial.webp", 2),
    ("01_yuvalin_vista.webp",        3),
    ("01_mural_aventuras.webp",      6),
    ("02_laboratorio_tallaka.webp",  14),
    ("03_ra_cassino.webp",           19),
    ("04_masaru_raisenzan.webp",     22),
    ("04_bhalorg_uivantes.webp",     23),
    ("05_conrad_kor_kovith.webp",    26),
    ("05_arquemis_b.webp",           27),
    ("06_cardeais_tormenta.webp",    30),
    ("06_coracao_tormenta.webp",     31),
    ("06_horizonte_sangue.webp",     32),
]
for fn, idx in HANDOUTS:
    im = Image.open(cdr_pdf(idx)).convert("RGB")
    im.thumbnail((1400, 1400), Image.Resampling.LANCZOS)
    im.save(f"{HANDOUTS_OUT}/{fn}", "WEBP", quality=84, method=3)
print(f"Built {len(HANDOUTS)} official book handouts.")

# 4. UPGRADE TOKENS TO OFFICIAL JAMBÔ BOOK ART, REVISTA EXTRAS, & OFFICIAL T20 331-PACK
# 4a. Official Coração de Rubi PDF illustrations
PDF_TOKENS = [
    ("ezequias-humano",   7,  "pj", 0.04, 0.08, None),
    ("zelin-alexevich",   12, "1q", 0.04, 0.06, None),
    ("ra",                19, "1q", 0.04, 0.10, None),
    ("conrad-kor-kovith", 26, "1q", 0.04, 0.10, None),
    ("arquemis-b",        27, "6q", 0.04, 0.25, None),
    ("adramalek",         30, "2q", 0.04, 0.20, None),
    ("reator-de-tormenta",31, "3q", 0.04, 0.25, None),
    ("queklain",          32, "2q", 0.04, 0.20, None),
]
for slug, idx, fkey, trim, tb, tint in PDF_TOKENS:
    make_framed_token(cdr_pdf(idx), slug, fkey=fkey, trim=trim, top_bias=tb, tint=tint)

# 4b. Native 100% Official Jambô pop-out tokens from Revista-T20-Extras
NATIVE_JAMBO = [
    ("ginete-de-serpe",      "ed_11/tokens/RT20 11 - Ginete de serpe (1).png"),
    ("revoada-de-serpes",    "ed_11/tokens/RT20 11 - Revoada de serpes.png"),
    ("verme-gelo-larva",     "ed_17/unpacked/Extras/Tokens/RT20 17 - Verme do Gelo Larva.png"),
    ("verme-do-pantano",     "ed_19/tokens/RT20 19 - Verme do Pântano.png"),
    ("turba-zumbi",          "ed_04/tokens/RT20 4 - Zumbi Turba.png"),
    ("turba-zumbi-pantano",  "ed_19/tokens/RT20 19 - Horda de Lacedons.png"),
    ("golem-reconhecimento", "ed_13/tokens/RT20 13 - Golem de Bronze.png"),
    ("grupo-assalto-elite",  "ed_18/tokens/RT20 18 - Soldado Superior.png"),
    ("bateria-artilharia",   "ed_18/tokens/RT20 18 - Colosso Supremo.png"),
]
for slug, rel in NATIVE_JAMBO:
    save_native_jambo_token(rel, slug)

# 4c. Official Tormenta20 331-pack tokens (trim=0.075 removes thin orange ring, stamped with official T20 size frame!)
PACK331_TOKENS = [
    ("aparicao",                   "aparicao.png",             "1q", None),
    ("aranha-gigante",             "aranha_gigante.png",       "2q", None),
    ("reynard-arquimago",          "arcanista.png",            "pj", None),
    ("mago-matador",               "arcanista_batalha.png",    "1q", None),
    ("bandido-comum",              "bandido.png",              "1q", None),
    ("chefe-bandido",              "bandido_chefe.png",        "1q", None),
    ("bando-pirata",               "bucaneiro.png",            "1q", None),
    ("eridibus-centopeia",         "centopeia_dragao.png",     "3q", None),
    ("eridibus-bisao",             "centopeia_dragao_2.png",   "3q", None),
    ("cultista-sszzaas",           "cultista_sszzaas.png",     "1q", None),
    ("esqueleto-de-elite",         "esqueleto_elite.png",      "1q", None),
    ("esqueleto-de-elite-arqueiro","esqueleto_elite_2.png",    "1q", None),
    ("lefeu-sarektril",            "geraktril.png",            "2q", None),
    ("lefeu-ezzayn-hurobakk",      "geraktril_2.png",          "3q", None),
    ("glop",                       "glop.png",                 "1q", None),
    ("mamae-glop",                 "glop_2.png",               "2q", None),
    ("goblin",                     "goblin_salteador.png",     "1q", None),
    ("guardiao-de-aco",            "golem_ferro.png",          "1q", None),
    ("gorlogg",                    "gorlogg.png",              "2q", None),
    ("hidra",                      "hidra.png",                "3q", None),
    ("berbaram",                   "minotauro_nobre.png",      "2q", (1.15, 0.85, 0.78)),
    ("manada-berbaram",            "minotauro_nobre.png",      "3q", (1.22, 0.78, 0.72)),
    ("lefeu-zirradak",             "reishid.png",              "1q", None),
    ("hashmalan",                  "sacerdote_aharadak.png",   "1q", None),
    ("ezequias-heldret",           "sacerdote_aharadak_2.png", "2q", None),
    ("humano-matador",             "sargento_mercenario.png",  "1q", None),
    ("anao-capanga",               "soldado_anao.png",         "1q", None),
    ("humano-mercenario",          "soldado_mercenario.png",   "1q", None),
    ("esmagador-coletivo",         "thuwarokk.png",            "3q", None),
    ("lefeu-ezzayn-veridak",       "tirano_terceiro.png",      "3q", None),
    ("lefeu-ezzayn",               "uktril.png",               "3q", None),
    ("lefeu-ezzayn-burodron",      "uktril_2.png",             "3q", None),
    ("dazan",                      "vampiro.png",              "1q", None),
]
for slug, fn, fkey, tint in PACK331_TOKENS:
    make_framed_token(f"{PACK331}/{fn}", slug, fkey=fkey, trim=0.078, top_bias=0.5, tint=tint)

print(f"Upgraded {len(PDF_TOKENS) + len(NATIVE_JAMBO) + len(PACK331_TOKENS)} tokens to OFFICIAL Jambô / Tormenta20 artwork!")
