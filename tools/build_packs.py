#!/usr/bin/env python3
"""
Compila todos os 3 compêndios LevelDB de Jornada Heroica: Coração de Rubi (T20):
  1. packs/ameacas (Actor) — 86 atores (79 ameaças/NPCs das Aventuras 1–6 + 7 Perigos Complexos)
  2. packs/itens   (Item)  — 81 itens (Armas, Armaduras/Acessórios, Artefatos, Alquímicos, Tesouros, Poderes/Parceiros, 28 Propriedades de Rhond)
  3. packs/cenas   (Scene) — 71 mapas táticos das Aventuras 1–6 prontos para Foundry VTT v13/v14

Gera arquivos LevelDB limpos (000003.log, CURRENT, MANIFEST-000002, LOCK) via ldb.py
e valida 100% dos caminhos de imagens locais (zero URLs externas quebradas).
"""
import os, sys, json, copy, hashlib, shutil, math

REPO = "/home/antigravity/rpgascencion/coracao-de-rubi-t20"
SCRATCH = "/home/antigravity/.gemini/jetski/brain/v1/default/jetski_remote_agents_3p_devbox/a3cd2ffa-0bf3-4048-bca4-a3606c1b8a9d/scratch/cdr"
MOD_PREFIX = "modules/coracao-de-rubi-t20"

sys.path.insert(0, os.path.join(REPO, "tools"))
import ldb
from data_av5_av6 import NEW_NPCS, HAZARDS
from data_itens import ARMAS, EQUIPAMENTOS, ARTEFATOS, CONSUMIVEIS, TESOUROS, PODERES_PARCEIROS, RHOND_PROPS

ALNUM = "0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz"


def det_id(seed: str) -> str:
    """ID determinístico de 16 caracteres alfanuméricos compatível com Foundry VTT."""
    h = hashlib.sha256(seed.encode("utf-8")).digest()
    return "".join(ALNUM[b % len(ALNUM)] for b in h[:16])


def write_leveldb_pack(folder_path: str, kv_pairs: list):
    """Escreve um pack LevelDB limpo (000003.log + CURRENT + MANIFEST-000002 + LOCK)."""
    if os.path.exists(folder_path):
        shutil.rmtree(folder_path)
    os.makedirs(folder_path, exist_ok=True)
    # Sort keys lexicographically just in case
    kv_sorted = sorted(kv_pairs, key=lambda x: x[0])
    ldb.write_log(os.path.join(folder_path, "000003.log"), kv_sorted, seq=1)
    # Minimal valid MANIFEST-000002 + CURRENT + LOCK (same format used in Reliquias-do-Apocalipse)
    ref_manifest = "/home/antigravity/rpgascencion/Reliquias-do-Apocalipse/packs/reliquias/MANIFEST-000002"
    if os.path.exists(ref_manifest):
        shutil.copyfile(ref_manifest, os.path.join(folder_path, "MANIFEST-000002"))
    else:
        open(os.path.join(folder_path, "MANIFEST-000002"), "wb").write(b"")
    open(os.path.join(folder_path, "CURRENT"), "w").write("MANIFEST-000002\n")
    open(os.path.join(folder_path, "LOCK"), "wb").write(b"")


def make_folder_doc(seed: str, name: str, doc_type: str, sort: int, color: str):
    fid = det_id("folder:" + seed)
    return {
        "_id": fid,
        "name": name,
        "type": doc_type,
        "folder": None,
        "sorting": "a",
        "sort": sort,
        "color": color,
        "description": "",
        "flags": {},
        "_stats": {"systemId": "tormenta20", "systemVersion": "1.5.025", "coreVersion": "13.341"},
    }


def nd_to_num(nd_str):
    s = str(nd_str).strip()
    if "/" in s:
        a, b = s.split("/", 1)
        return float(a) / float(b)
    try:
        return float(s)
    except ValueError:
        return 1.0


def size_to_grid(tam):
    return {"min": 1, "peq": 1, "med": 1, "gra": 2, "eno": 3, "col": 6}.get(tam, 1)


def default_pericias_template(nd_num, atrib_map):
    """Monta todas as perícias T20 padrão com cálculo exato para NPC."""
    half_nd = int(math.floor(nd_num / 2.0)) if nd_num >= 1 else 0
    treino = 6 if nd_num >= 15 else (4 if nd_num >= 7 else 2)
    DEFS = [
        ("acro", "des"), ("ades", "car"), ("atle", "for"), ("atua", "car"),
        ("cava", "des"), ("conh", "int"), ("cura", "sab"), ("dipl", "car"),
        ("enga", "car"), ("fort", "con"), ("furt", "des"), ("guer", "int"),
        ("inic", "des"), ("inti", "car"), ("intu", "sab"), ("inve", "int"),
        ("joga", "car"), ("ladi", "des"), ("luta", "for"), ("mist", "int"),
        ("nobr", "int"), ("perc", "sab"), ("pilo", "des"), ("pont", "des"),
        ("refl", "des"), ("reli", "sab"), ("sobr", "sab"), ("vont", "sab"),
    ]
    out = {}
    for code, attr in DEFS:
        av = atrib_map.get(attr, 0) or 0
        out[code] = {
            "atributo": attr, "treinado": False, "st": False, "pda": False,
            "size": False, "value": half_nd + av, "outros": 0, "condi": 0,
            "bonus": [], "custom": False, "label": ""
        }
    return out, half_nd, treino


def set_skill_total(pericias, code, target_val, half_nd, treino, atrib_map):
    if code not in pericias:
        return
    p = pericias[code]
    av = atrib_map.get(p["atributo"], 0) or 0
    base = half_nd + treino + av
    p["treinado"] = True
    p["value"] = target_val
    p["outros"] = target_val - base


def build_npc_from_spec(spec, folder_id):
    nd_str = str(spec["nd"])
    nd_num = nd_to_num(nd_str)
    f_v, d_v, c_v, i_v, s_v, ca_v = spec["atrib"]
    atrib_map = {"for": f_v or 0, "des": d_v or 0, "con": c_v or 0, "int": i_v or 0, "sab": s_v or 0, "car": ca_v or 0}

    def attr_obj(val):
        v = 0 if val is None else val
        return {"value": v, "base": v, "racial": 0, "bonus": 0}

    pericias, half_nd, treino = default_pericias_template(nd_num, atrib_map)
    set_skill_total(pericias, "inic", spec["ini"], half_nd, treino, atrib_map)
    set_skill_total(pericias, "perc", spec["perc"], half_nd, treino, atrib_map)
    set_skill_total(pericias, "fort", spec["fort"], half_nd, treino, atrib_map)
    set_skill_total(pericias, "refl", spec["ref"], half_nd, treino, atrib_map)
    set_skill_total(pericias, "vont", spec["von"], half_nd, treino, atrib_map)
    for k, v in spec.get("pericias", {}).items():
        set_skill_total(pericias, k, v, half_nd, treino, atrib_map)

    # Set luta / pont to match primary attacks
    melee_atks = [a for a in spec.get("ataques", []) if a[7] == "melee"]
    ranged_atks = [a for a in spec.get("ataques", []) if a[7] != "melee"]
    if melee_atks:
        set_skill_total(pericias, "luta", melee_atks[0][1], half_nd, treino, atrib_map)
    if ranged_atks:
        set_skill_total(pericias, "pont", ranged_atks[0][1], half_nd, treino, atrib_map)

    # Resistências
    res_types = ["dano", "perda", "acido", "corte", "eletricidade", "essencia", "fogo", "frio", "impacto", "luz", "psiquico", "perfuracao", "trevas"]
    resistencias = {}
    for rt in res_types:
        val = spec.get("rd", 0) if rt == "dano" else spec.get("rd_espec", {}).get(rt, 0)
        resistencias[rt] = {
            "value": val, "base": val, "bonus": [], "excecao": 0,
            "imunidade": rt in spec.get("imunidades", []),
            "vulnerabilidade": rt in spec.get("vulnerabilidades", []),
            "danoPorDado": False,
        }

    # Build embedded items (attacks + abilities)
    embedded_items = []
    actor_id = det_id("actor:" + spec["name"])

    for idx, atk in enumerate(spec.get("ataques", [])):
        aname, abonus, admg, atype, crit_m, crit_x, extras, alcance, adesc = atk
        skill_key = "luta" if alcance == "melee" else "pont"
        skill_val = pericias[skill_key]["value"]
        atk_diff = abonus - skill_val
        dmg_parts = [[admg, atype, ""]] + [[ex_d, ex_t, ""] for ex_d, ex_t in extras]
        embedded_items.append({
            "_id": det_id(f"actitem:{actor_id}:atk:{idx}:{aname}"),
            "name": aname,
            "type": "arma",
            "img": f"{MOD_PREFIX}/icons/arma-espada-tormenta.webp" if spec["folder"] == "av6" else f"{MOD_PREFIX}/icons/arma-de-rhond.webp",
            "effects": [],
            "folder": None,
            "sort": (idx + 1) * 100000,
            "flags": {},
            "system": {
                "description": {"value": f"<p>{adesc}</p>", "unidentified": ""},
                "source": spec.get("source", ""),
                "equipado": 1,
                "equipado2": {"slot": 1, "type": "hand"},
                "carregado": True, "peso": 0, "espacos": 0, "qtd": 1, "preco": 0,
                "pv": {"value": 0, "max": 0}, "rd": 0,
                "rolls": [
                    {"name": "Ataque", "key": "ataque0", "type": "ataque", "parts": [["1d20", "", ""], [skill_key, "", ""], [str(atk_diff), "", ""]], "adaptavel": "", "versatil": ""},
                    {"name": "Dano", "key": "dano1", "type": "dano", "parts": dmg_parts, "adaptavel": "", "versatil": ""},
                ],
                "criticoM": crit_m, "criticoX": crit_x,
                "alcance": "" if alcance == "melee" else alcance,
                "tipoUso": "sim", "proficiencia": "simples",
                "proposito": "corpo-a-corpo" if alcance == "melee" else "disparo",
                "empunhadura": "uma", "ataques": 1,
            },
        })

    for idx, hab in enumerate(spec.get("habilidades", [])):
        hname, hexec, hcusto, hdesc, hrolls = hab
        rolls_arr = []
        for ridx, (rname, rexpr, rtype) in enumerate(hrolls):
            rolls_arr.append({"name": rname, "key": f"dano{ridx}", "type": "dano", "parts": [[rexpr, rtype, ""]], "adaptavel": "", "versatil": ""})
        embedded_items.append({
            "_id": det_id(f"actitem:{actor_id}:hab:{idx}:{hname}"),
            "name": hname,
            "type": "poder",
            "img": f"{MOD_PREFIX}/icons/poder-mahou-jutsu.webp",
            "effects": [],
            "folder": None,
            "sort": (idx + 20) * 100000,
            "flags": {},
            "system": {
                "description": {"value": hdesc if hdesc.startswith("<") else f"<p>{hdesc}</p>", "unidentified": ""},
                "source": spec.get("source", ""),
                "ativacao": {"execucao": hexec, "custo": hcusto, "qtd": "", "condicao": "", "special": ""},
                "duracao": {"value": 0, "units": "inst", "special": ""},
                "range": {"value": None, "units": ""},
                "efeito": "", "alcance": "none", "area": "",
                "resistencia": {"pericia": "", "atributo": "", "bonus": 0, "txt": ""},
                "rolls": rolls_arr,
                "tipo": "ability", "subtipo": "", "origin": "", "tags": [], "chatFlavor": "",
            },
        })

    # Extras in biography (cura acelerada, RM, fortificação, sentidos, equipamento, tesouro)
    extras_html = []
    if spec.get("cura_acel"):
        extras_html.append(f"<li><strong>Cura Acelerada:</strong> {spec['cura_acel']}</li>")
    if spec.get("res_magia"):
        extras_html.append(f"<li><strong>Resistência a Magia:</strong> +{spec['res_magia']}</li>")
    if spec.get("fortif"):
        extras_html.append(f"<li><strong>Fortificação:</strong> {spec['fortif']}%</li>")
    if spec.get("sentidos"):
        extras_html.append(f"<li><strong>Sentidos:</strong> {', '.join(spec['sentidos'])}</li>")
    if spec.get("imun_cond"):
        extras_html.append(f"<li><strong>Imunidades Especiais:</strong> {spec['imun_cond']}</li>")
    if spec.get("equipamento"):
        extras_html.append(f"<li><strong>Equipamento:</strong> {spec['equipamento']}</li>")
    if spec.get("tesouro"):
        extras_html.append(f"<li><strong>Tesouro:</strong> {spec['tesouro']}</li>")
    bio_html = f"<p>{spec['bio']}</p>"
    if extras_html:
        bio_html += "<ul>" + "".join(extras_html) + "</ul>"
    bio_html += f"<p><em>Fonte: {spec.get('source', 'Coração de Rubi (JdA)')}.</em></p>"

    desl = spec.get("desl", {"walk": 9})
    tok_path = f"{MOD_PREFIX}/tokens/{spec['token']}.webp"
    grid_sz = size_to_grid(spec["tamanho"])
    def_base = spec["def_val"] - atrib_map["des"]

    return {
        "_id": actor_id,
        "name": spec["name"],
        "type": "npc",
        "img": tok_path,
        "folder": folder_id,
        "sort": 100000,
        "flags": {},
        "effects": [],
        "items": embedded_items,
        "system": {
            "atributos": {
                "for": attr_obj(f_v), "des": attr_obj(d_v), "con": attr_obj(c_v),
                "int": attr_obj(i_v), "sab": attr_obj(s_v), "car": attr_obj(ca_v),
            },
            "attributes": {
                "carga": {"value": 0, "atributo": "for", "base": 10, "bonus": [], "limit": 0, "max": 0, "pct": 0, "encumbered": False},
                "cd": 10 + half_nd,
                "conjuracao": "int",
                "defesa": {"atributo": "des", "pda": 0, "value": spec["def_val"], "base": def_base, "outros": 0, "condi": 0, "bonus": []},
                "movement": {
                    "burrow": {"base": desl.get("burrow", 0), "bonus": []},
                    "climb": {"base": desl.get("climb", 0), "bonus": []},
                    "fly": {"base": desl.get("fly", 0), "bonus": []},
                    "swim": {"base": desl.get("swim", 0), "bonus": []},
                    "walk": {"base": desl.get("walk", 0), "bonus": []},
                    "hover": False, "unit": "m", "tags": [],
                },
                "nivel": {"value": 0, "xp": {"value": 0, "pct": 0, "proximo": 0}},
                "pv": {"value": spec["pv"], "temp": 0, "min": 0, "max": spec["pv"]},
                "pm": {"value": spec.get("pm", 0), "temp": 0, "min": 0, "max": spec.get("pm", 0)},
                "sentidos": {"value": [], "custom": ", ".join(spec.get("sentidos", []))},
                "treino": treino,
                "nd": nd_str,
            },
            "detalhes": {
                "origem": "", "divindade": "", "raca": spec.get("raca", ""),
                "tipo": spec["tipo"],
                "biography": {"value": bio_html, "public": ""},
                "equipamento": spec.get("equipamento", ""),
                "tesouro": spec.get("tesouro", ""),
                "resistencias": f"RM +{spec['res_magia']}" if spec.get("res_magia") else "",
                "source": spec.get("source", ""),
            },
            "pericias": pericias,
            "tracos": {
                "ic": {"value": [], "custom": spec.get("imun_cond", "")},
                "idiomas": {"value": []},
                "profArmaduras": {"value": []},
                "profArmas": {"value": []},
                "resistencias": resistencias,
                "tamanho": spec["tamanho"],
            },
        },
        "prototypeToken": {
            "name": spec["name"],
            "displayName": 20,
            "actorLink": False,
            "width": grid_sz,
            "height": grid_sz,
            "texture": {"src": tok_path, "anchorX": 0.5, "anchorY": 0.5, "offsetX": 0, "offsetY": 0, "fit": "contain", "scaleX": 1, "scaleY": 1, "rotation": 0, "tint": "#ffffff", "alphaThreshold": 0.75},
            "lockRotation": False, "rotation": 0, "alpha": 1, "disposition": -1,
            "displayBars": 20, "bar1": {"attribute": "attributes.pv"}, "bar2": {"attribute": "attributes.pm"},
        },
    }


def build_hazard_doc(spec, folder_id):
    hid = det_id("hazard:" + spec["name"])
    tok_path = f"{MOD_PREFIX}/tokens/{spec['token']}.webp"
    return {
        "_id": hid,
        "name": spec["name"],
        "type": "hazard",
        "img": tok_path,
        "folder": folder_id,
        "sort": 100000,
        "flags": {},
        "effects": [],
        "items": [],
        "system": {
            "attributes": {"nd": str(spec["nd"])},
            "detalhes": {
                "goal": spec["goal"],
                "effects": spec["effects"],
                "actions": spec["actions"],
            },
        },
        "prototypeToken": {
            "name": spec["name"],
            "displayName": 20,
            "actorLink": False,
            "width": 1,
            "height": 1,
            "texture": {"src": tok_path, "anchorX": 0.5, "anchorY": 0.5, "offsetX": 0, "offsetY": 0, "fit": "contain", "scaleX": 1, "scaleY": 1, "rotation": 0, "tint": "#ffffff", "alphaThreshold": 0.75},
            "lockRotation": False, "rotation": 0, "alpha": 1, "disposition": -1,
            "displayBars": 0, "bar1": {"attribute": ""}, "bar2": {"attribute": ""},
        },
    }


def build_ameacas_pack():
    folders_meta = [
        ("av1", "Aventura 1 — Forja de Heróis", "#a12b2b", 100000),
        ("av2", "Aventura 2 — O Segredo das Minas", "#8f3224", 200000),
        ("av3", "Aventura 3 — Blefe Fatal", "#6d2966", 300000),
        ("av4", "Aventura 4 — Caravana Cartesiana", "#275e78", 400000),
        ("av5", "Aventura 5 — Mentes Malignas", "#3f4c5e", 500000),
        ("av6", "Aventura 6 — Horizonte de Sangue", "#7a0e1b", 600000),
        ("hazards", "Perigos Complexos", "#b56a18", 700000),
    ]
    folders = {}
    kv = []
    for key, label, color, srt in folders_meta:
        fdoc = make_folder_doc("ameacas:" + key, label, "Actor", srt, color)
        folders[key] = fdoc["_id"]
        kv.append((f"!folders!{fdoc['_id']}", json.dumps(fdoc, ensure_ascii=False)))

    # Map mobguilherme Av 1–4 actors to our local official T20-framed .webp tokens
    MOB_TOKEN_MAP = {
        "Aranha Gigante": ("aranha-gigante", 2),
        "Bandido Comum": ("bandido-comum", 1),
        "Chefe Bandido": ("chefe-bandido", 1),
        "Estátua Animada": ("estatua-animada", 1),
        "Glop": ("glop", 1),
        "Gorlogg": ("gorlogg", 2),
        "Stagh": ("stagh", 1),
        "Turba Zumbi": ("turba-zumbi", 2),
        "Igor Raitter": ("igor-raitter", 1),
        "Milla Hofforva": ("milla-hofforva", 1),
        "Ruschel Vodorov": ("ruschel-vodorov", 1),
        "Zelin alexevich": ("zelin-alexevich", 1),
        '"K"': ("k-golem", 2),
        "Abominação Rubi": ("abominacao-rubi", 2),
        "Guardião de Aço": ("guardiao-de-aco", 1),
        "Guardião de Rubi": ("guardiao-de-rubi", 2),
        "Lonien": ("lonien", 1),
        "Troll rubi": ("troll-rubi", 2),
        "Anão Capanga": ("anao-capanga", 1),
        "Anão veterano": ("anao-veterano", 1),
        "Humano Mercenário": ("humano-mercenario", 1),
        "Stoka": ("stoka", 1),
        "Zhura": ("zhura", 1),
        "Humano matador": ("humano-matador", 1),
        "Jaren": ("jaren", 1),
        "Aparição": ("aparicao", 1),
        "Esqueleto de Elite": ("esqueleto-de-elite", 1),
        "Esqueleto de Elite Arqueiros": ("esqueleto-de-elite-arqueiro", 1),
        "Hidra": ("hidra", 3),
        "Cultista de Sszzaas": ("cultista-sszzaas", 1),
        "Assassino Putrefato": ("assassino-putrefato", 1),
        "Dazan": ("dazan", 1),
        "Enxame de Papa-dim": ("enxame-de-papa-dim", 2),
        "Rà": ("ra", 1),
        "Sihnion & Sillion": ("sihnion-e-sillion", 1),
        "Siora": ("siora", 1),
        "Aaron Sauer": ("aaron-sauer", 1),
        "Bando Pirata": ("bando-pirata", 1),
        "Bhalorg": ("bhalorg", 3),
        "Capitã Alurra": ("capita-alurra", 1),
        "Ginete de Serpe": ("ginete-de-serpe", 1),
        "Goblin": ("goblin", 1),
        "Kaminari & Raijin": ("kaminari-e-raijin", 1),
        "Pudim Alvinegro": ("pudim-alvinegro", 6),
        "Revoada de Serpes": ("revoada-de-serpes", 3),
        "Thalliathos": ("thalliathos", 1),
        "Thalliathos(dragão)": ("thalliathos-dragao", 3),
        "Turba de Zumbis do Pântano": ("turba-zumbi-pantano", 2),
        "Verme do Gelo Larva": ("verme-gelo-larva", 3),
        "Verme do Pantano": ("verme-do-pantano", 3),
    }

    NAME_NORMALIZE = {
        "Zelin alexevich": "Zelin Alexevich",
        "Troll rubi": "Troll Rubi",
        "Anão veterano": "Anão Veterano",
        "Humano matador": "Humano Matador",
        "Dazan": "Dazan, o Vampiro Falido",
        "Thalliathos(dragão)": "Thalliathos (Forma Dracônica)",
        "Verme do Pantano": "Verme do Pântano",
        "Esqueleto de Elite Arqueiros": "Esqueleto de Elite Arqueiro",
    }

    actors_out = []

    # 1. Import & upgrade all 50 Av 1–4 Actors from mob_extracted.json (fixing external URLs, NDs, Lonien, sizes)
    mob_advs = json.load(open(os.path.join(SCRATCH, "mob_extracted.json")))
    for adv in sorted(mob_advs, key=lambda x: x["name"]):
        adv_num = adv["name"][-1]
        fkey = f"av{adv_num}"
        for raw_act in adv.get("actors", []):
            orig_name = raw_act["name"]
            if orig_name == "Lonien":
                # Convert broken "simple" actor into a clean friendly NPC/ally record
                lonien_spec = {
                    "name": "Lonien (Aliada)", "folder": "av2", "token": "lonien", "nd": "1",
                    "tipo": "hum", "raca": "Humano", "tamanho": "med",
                    "pv": 20, "pm": 10, "def_val": 12, "fort": 4, "ref": 4, "von": 6, "ini": 2, "perc": 4,
                    "desl": {"walk": 9}, "atrib": (0, 1, 1, 3, 2, 2),
                    "pericias": {"cura": 8, "dipl": 6},
                    "ataques": [],
                    "habilidades": [
                        ("Parceira Veterana", "passive", 0,
                         "O personagem ajudado por Lonien recebe +2 em testes de resistência e, uma vez por cena, se for reduzido a 0 PV ou menos, cura 4d8+4 PV. Em sua loja em Yuvalin oferece 30% de desconto em poções e itens alquímicos.",
                         [("Cura de Emergência", "4d8+4", "curapv")]),
                    ],
                    "bio": "Irmã mais nova de Jaren e prodígio em alquimia e cura em Yuvalin.",
                    "source": "Coração de Rubi (JdA), p. 44",
                }
                doc = build_npc_from_spec(lonien_spec, folders[fkey])
                doc["prototypeToken"]["disposition"] = 1
                actors_out.append(doc)
                continue

            act = copy.deepcopy(raw_act)
            tok_slug, grid_sz = MOB_TOKEN_MAP.get(orig_name, ("bandido-comum", 1))
            tok_path = f"{MOD_PREFIX}/tokens/{tok_slug}.webp"
            clean_name = NAME_NORMALIZE.get(orig_name, orig_name)
            act["_id"] = det_id(f"actor:{fkey}:{clean_name}")
            act["name"] = clean_name
            act["folder"] = folders[fkey]
            act["img"] = tok_path
            if "prototypeToken" not in act:
                act["prototypeToken"] = {}
            act["prototypeToken"]["name"] = clean_name
            act["prototypeToken"]["width"] = grid_sz
            act["prototypeToken"]["height"] = grid_sz
            act["prototypeToken"].setdefault("texture", {})["src"] = tok_path
            if orig_name == '"K"':
                act["prototypeToken"]["disposition"] = 1

            # Fix known ND discrepancies against 2ª Edição JdA PDF
            if orig_name == "Anão Capanga":
                act["system"]["attributes"]["nd"] = "1/2"
            elif orig_name == "Dazan":
                act["system"]["attributes"]["nd"] = "11"

            # Ensure all embedded items have clean deterministic IDs and local/system icons (no external URLs)
            new_items = []
            for idx, it in enumerate(act.get("items", [])):
                it2 = copy.deepcopy(it)
                it2["_id"] = det_id(f"mobitem:{act['_id']}:{idx}:{it2.get('name','')}")
                it2["folder"] = None
                im_path = str(it2.get("img", ""))
                if im_path.startswith("http://") or im_path.startswith("https://") or im_path.startswith("modules/coracao-de-rubi/"):
                    it2["img"] = f"{MOD_PREFIX}/icons/poder-mahou-jutsu.webp"
                new_items.append(it2)
            act["items"] = new_items
            actors_out.append(act)

    # 2. Add ALL NEW NPCs (Mamãe Glop, Mago Matador, ALL 11 Av 5 + ALL 16 Av 6)
    for spec in NEW_NPCS:
        actors_out.append(build_npc_from_spec(spec, folders[spec["folder"]]))

    # 3. Add ALL 7 Perigos Complexos (type: hazard)
    for hspec in HAZARDS:
        actors_out.append(build_hazard_doc(hspec, folders["hazards"]))

    # Emit LevelDB entries (actors + sub-collections actors.items & actors.effects as required by Foundry v11–v14!)
    for act in actors_out:
        aid = act["_id"]
        sub_items = act.get("items", [])
        sub_effects = act.get("effects", [])
        act_doc = copy.deepcopy(act)
        act_doc["items"] = [it["_id"] for it in sub_items]
        act_doc["effects"] = [ef["_id"] for ef in sub_effects if "_id" in ef]
        kv.append((f"!actors!{aid}", json.dumps(act_doc, ensure_ascii=False)))
        for it in sub_items:
            it_effects = it.get("effects", [])
            it_clean = copy.deepcopy(it)
            it_clean["effects"] = []
            kv.append((f"!actors.items!{aid}.{it['_id']}", json.dumps(it_clean, ensure_ascii=False)))
        for ef in sub_effects:
            if "_id" in ef:
                kv.append((f"!actors.effects!{aid}.{ef['_id']}", json.dumps(ef, ensure_ascii=False)))

    write_leveldb_pack(os.path.join(REPO, "packs", "ameacas"), kv)
    return actors_out


def attach_effect_ids(item_id, effects_list):
    out = []
    for idx, ef in enumerate(effects_list or []):
        e = copy.deepcopy(ef)
        e["_id"] = det_id(f"fx:{item_id}:{idx}:{e['name']}")
        out.append(e)
    return out


def make_arma_doc(spec, folder_id):
    iid = det_id("item:arma:" + spec["name"])
    extra = spec.get("extra_dano", [])
    dmg_parts = [[spec["dano"], spec["tipo_dano"], ""]] + [[d, t, ""] for d, t in extra]
    skill = "pont" if spec["proposito"] == "disparo" else "luta"
    return {
        "_id": iid,
        "name": spec["name"],
        "type": "arma",
        "img": spec["img"],
        "folder": folder_id,
        "sort": 100000,
        "flags": {},
        "effects": attach_effect_ids(iid, spec.get("effects", [])),
        "system": {
            "description": {"value": spec["desc"], "unidentified": ""},
            "source": spec["source"],
            "equipado": 0,
            "equipado2": {"slot": 0, "type": "hand"},
            "carregado": True, "peso": 0, "espacos": spec["espacos"], "qtd": 1, "preco": spec["preco"],
            "pv": {"value": 0, "max": 0}, "rd": 0,
            "rolls": [
                {"name": "Ataque", "key": "ataque0", "type": "ataque", "parts": [["1d20", "", ""], [skill, "", ""], [str(spec.get("atk_bonus", 0)), "", ""]], "adaptavel": "", "versatil": ""},
                {"name": "Dano", "key": "dano1", "type": "dano", "parts": dmg_parts, "adaptavel": "", "versatil": ""},
            ],
            "criticoM": spec["crit_m"], "criticoX": spec["crit_x"],
            "alcance": spec.get("alcance", ""),
            "tipoUso": "sim", "proficiencia": spec["proficiencia"],
            "proposito": spec["proposito"], "empunhadura": spec["empunhadura"],
            "ataques": 1,
        },
    }


def make_equip_doc(spec, folder_id):
    iid = det_id("item:equip:" + spec["name"])
    return {
        "_id": iid,
        "name": spec["name"],
        "type": "equipamento",
        "img": spec["img"],
        "folder": folder_id,
        "sort": 100000,
        "flags": {},
        "effects": attach_effect_ids(iid, spec.get("effects", [])),
        "system": {
            "description": {"value": spec["desc"], "unidentified": ""},
            "source": spec["source"],
            "equipado": False,
            "equipado2": {"slot": 0, "type": "body"},
            "carregado": True, "peso": 0, "espacos": spec["espacos"], "qtd": 1, "preco": spec["preco"],
            "pv": {"value": 0, "max": 0}, "rd": 0,
            "armadura": {"value": spec.get("defesa", 0), "penalidade": spec.get("penalidade", 0), "maxAtr": 0},
            "tipo": spec["tipo"],
            "origin": "", "tags": [], "rolls": [],
        },
    }


def make_consumivel_doc(spec, folder_id):
    iid = det_id("item:cons:" + spec["name"])
    if spec["tipo"] == "equipamento_adv":
        return make_equip_doc({
            "name": spec["name"], "img": spec["img"], "tipo": "geral",
            "preco": spec["preco"], "espacos": spec["espacos"], "defesa": 0, "penalidade": 0,
            "source": spec["source"], "desc": spec["desc"], "effects": spec.get("effects", []),
        }, folder_id)
    rolls_arr = []
    for idx, (rname, rtype, rexpr, rdmgtype) in enumerate(spec.get("rolls", [])):
        rolls_arr.append({"name": rname, "key": f"dano{idx}", "type": rtype, "parts": [[rexpr, rdmgtype, ""]], "adaptavel": "", "versatil": ""})
    return {
        "_id": iid,
        "name": spec["name"],
        "type": "consumivel",
        "img": spec["img"],
        "folder": folder_id,
        "sort": 100000,
        "flags": {},
        "effects": attach_effect_ids(iid, spec.get("effects", [])),
        "system": {
            "description": {"value": spec["desc"], "unidentified": ""},
            "source": spec["source"],
            "equipado": False, "carregado": True, "peso": 0, "espacos": spec["espacos"],
            "qtd": 1, "preco": spec["preco"], "pv": {"value": 0, "max": 0}, "rd": 0,
            "ativacao": {"execucao": spec.get("execucao", "action"), "custo": 0, "qtd": "", "condicao": "", "special": ""},
            "duracao": {"value": 0, "units": "inst", "special": ""},
            "tipo": spec["tipo"], "subtipo": "", "rolls": rolls_arr,
        },
    }


def make_tesouro_doc(name, icon_slug, preco, espacos, source, desc, folder_id):
    iid = det_id("item:tes:" + name)
    return {
        "_id": iid,
        "name": name,
        "type": "tesouro",
        "img": f"{MOD_PREFIX}/icons/{icon_slug}.webp",
        "folder": folder_id,
        "sort": 100000,
        "flags": {},
        "effects": [],
        "system": {
            "description": {"value": desc, "unidentified": ""},
            "source": source,
            "carregado": True, "peso": 0, "espacos": espacos, "qtd": 1, "preco": preco,
            "pv": {"value": 0, "max": 0}, "rd": 0,
            "container": False,
        },
    }


def make_poder_doc(name, img, tipo, execucao, custo, source, desc, effects, folder_id):
    iid = det_id("item:poder:" + name)
    return {
        "_id": iid,
        "name": name,
        "type": "poder",
        "img": img,
        "folder": folder_id,
        "sort": 100000,
        "flags": {},
        "effects": attach_effect_ids(iid, effects),
        "system": {
            "description": {"value": desc, "unidentified": ""},
            "source": source,
            "ativacao": {"execucao": execucao, "custo": custo, "qtd": "", "condicao": "", "special": ""},
            "duracao": {"value": 0, "units": "", "special": ""},
            "range": {"value": None, "units": ""},
            "efeito": "", "alcance": "none", "area": "",
            "resistencia": {"pericia": "", "atributo": "", "bonus": 0, "txt": ""},
            "rolls": [],
            "tipo": tipo, "subtipo": "", "origin": "Coração de Rubi", "tags": ["CoracaoDeRubi"], "chatFlavor": "",
        },
    }


def build_itens_pack():
    folders_meta = [
        ("armas", "Armas", "#a12b2b", 100000),
        ("equipamentos", "Armaduras e Acessórios", "#8a5a2b", 200000),
        ("artefatos", "Artefatos", "#c42034", 300000),
        ("consumiveis", "Alquímicos e Consumíveis", "#2e7a56", 400000),
        ("tesouros", "Tesouros e Itens de História", "#a87e24", 500000),
        ("poderes", "Poderes e Parceiros", "#5c3b8c", 600000),
        ("rhond", "Propriedades das Armas de Rhond", "#9c1928", 700000),
    ]
    folders = {}
    kv = []
    for key, label, color, srt in folders_meta:
        fdoc = make_folder_doc("itens:" + key, label, "Item", srt, color)
        folders[key] = fdoc["_id"]
        kv.append((f"!folders!{fdoc['_id']}", json.dumps(fdoc, ensure_ascii=False)))

    items_out = []
    for a in ARMAS:
        items_out.append(make_arma_doc(a, folders["armas"]))
    for e in EQUIPAMENTOS:
        items_out.append(make_equip_doc(e, folders["equipamentos"]))
    for art in ARTEFATOS:
        if art["type"] == "arma":
            items_out.append(make_arma_doc(art, folders["artefatos"]))
        else:
            items_out.append(make_equip_doc(art, folders["artefatos"]))
    for c in CONSUMIVEIS:
        items_out.append(make_consumivel_doc(c, folders["consumiveis"]))
    for t in TESOUROS:
        items_out.append(make_tesouro_doc(*t, folders["tesouros"]))
    for p in PODERES_PARCEIROS:
        items_out.append(make_poder_doc(p["name"], p["img"], p["tipo"], p["execucao"], p["custo"], p["source"], p["desc"], p.get("effects", []), folders["poderes"]))
    for cls_slug, cls_name, pname, pdesc, peffects in RHOND_PROPS:
        full_name = f"Arma de Rhond ({cls_name}): {pname}"
        img = f"{MOD_PREFIX}/icons/poder-rhond-{cls_slug}.webp"
        desc_html = (
            f"<p><strong>Propriedade Específica de Classe ({cls_name}) — Arma de Rhond.</strong></p>"
            f"<p>{pdesc}</p>"
            f"<p><em>Requisito: possuir ao menos 1 nível em {cls_name} e estar empunhando sua Arma de Rhond. Fonte: Coração de Rubi (JdA), p. 109.</em></p>"
        )
        items_out.append(make_poder_doc(full_name, img, "ability", "passive", 0, "Coração de Rubi (JdA), Aventura 6, p. 109", desc_html, peffects, folders["rhond"]))

    for it in items_out:
        iid = it["_id"]
        sub_effects = it.get("effects", [])
        it_doc = copy.deepcopy(it)
        it_doc["effects"] = [ef["_id"] for ef in sub_effects]
        kv.append((f"!items!{iid}", json.dumps(it_doc, ensure_ascii=False)))
        for ef in sub_effects:
            kv.append((f"!items.effects!{iid}.{ef['_id']}", json.dumps(ef, ensure_ascii=False)))

    write_leveldb_pack(os.path.join(REPO, "packs", "itens"), kv)
    return items_out


def build_cenas_pack():
    manifest_p = os.path.join(SCRATCH, "maps_manifest.json")
    if not os.path.exists(manifest_p):
        print("WARN: maps_manifest.json not found; skipping cenas pack")
        return []
    maps = json.load(open(manifest_p))

    folders_meta = [
        ("av1", "Aventura 1 — Forja de Heróis", "#a12b2b", 100000),
        ("av2", "Aventura 2 — O Segredo das Minas", "#8f3224", 200000),
        ("av3", "Aventura 3 — Blefe Fatal", "#6d2966", 300000),
        ("av4", "Aventura 4 — Caravana Cartesiana", "#275e78", 400000),
        ("av5", "Aventura 5 — Mentes Malignas", "#3f4c5e", 500000),
        ("av6", "Aventura 6 — Horizonte de Sangue", "#7a0e1b", 600000),
    ]
    folders = {}
    kv = []
    for key, label, color, srt in folders_meta:
        fdoc = make_folder_doc("cenas:" + key, label, "Scene", srt, color)
        folders[key] = fdoc["_id"]
        kv.append((f"!folders!{fdoc['_id']}", json.dumps(fdoc, ensure_ascii=False)))

    scenes_out = []
    for idx, m in enumerate(maps):
        sid = det_id(f"scene:{m['folder']}:{m['name']}")
        w, h = m["width"], m["height"]
        if m.get("grid_hint"):
            gh = m["grid_hint"]
            gx = gh[0] if isinstance(gh, (list, tuple)) else gh
            grid_px = max(32, int(round(w / float(gx))))
        else:
            # Sensible 100px default grid scaled for smaller maps
            grid_px = 100 if max(w, h) >= 1400 else 70

        sdoc = {
            "_id": sid,
            "name": m["name"],
            "folder": folders[m["folder"]],
            "sort": (idx + 1) * 10000,
            "active": False,
            "navigation": False,
            "navOrder": 0,
            "navName": m["name"],
            "background": {
                "src": m["path"],
                "anchorX": 0, "anchorY": 0, "offsetX": 0, "offsetY": 0,
                "fit": "fill", "scaleX": 1, "scaleY": 1, "rotation": 0, "tint": "#ffffff", "alphaThreshold": 0,
            },
            "foreground": None,
            "foregroundElevation": None,
            "thumb": m["path"],
            "width": w,
            "height": h,
            "padding": 0.1,
            "initial": {"x": None, "y": None, "scale": None},
            "backgroundColor": "#141114",
            "grid": {
                "type": 1,
                "size": grid_px,
                "style": "solidLines",
                "thickness": 1,
                "color": "#000000",
                "alpha": 0.2,
                "distance": 1.5,
                "units": "m",
            },
            "tokenVision": True,
            "fog": {"exploration": True, "overlay": None, "colors": {"explored": None, "unexplored": None}},
            "environment": {"darknessLevel": 0, "darknessLock": False, "globalLight": {"enabled": True}},
            "drawings": [], "tokens": [], "lights": [], "notes": [], "sounds": [],
            "templates": [], "tiles": [], "walls": [], "playlist": None, "playlistSound": None,
            "journal": None, "journalEntryPage": None, "weather": "", "flags": {},
        }
        scenes_out.append(sdoc)
        kv.append((f"!scenes!{sid}", json.dumps(sdoc, ensure_ascii=False)))

    write_leveldb_pack(os.path.join(REPO, "packs", "cenas"), kv)
    return scenes_out


def build_diarios_pack():
    """Constrói o compêndio de Diários e Handouts oficiais extraídos do livro Coração de Rubi."""
    kv = []
    journals_out = []
    f_hand = make_folder_doc("diarios:handouts", "Handouts e Ilustrações Oficiais", "JournalEntry", 100000, "#9b1c24")
    kv.append((f"!folders!{f_hand['_id']}", json.dumps(f_hand, ensure_ascii=False)))

    def make_j(seed, name, av_key, sort_v, pages):
        jid = det_id("cdr:journal:" + seed)
        pdocs = []
        for idx, p in enumerate(pages):
            pid = det_id(f"cdr:jpage:{jid}:{idx}:{p['name']}")
            if p["type"] == "image":
                pdocs.append({
                    "_id": pid, "name": p["name"], "type": "image", "src": p["src"],
                    "title": {"show": True, "level": 1}, "image": {"caption": p.get("caption", "")},
                    "sort": (idx + 1) * 100000, "flags": {},
                })
            else:
                pdocs.append({
                    "_id": pid, "name": p["name"], "type": "text",
                    "title": {"show": True, "level": 1}, "text": {"content": p["content"], "format": 1},
                    "sort": (idx + 1) * 100000, "flags": {},
                })
        return {
            "_id": jid, "name": name, "folder": f_hand["_id"], "sort": sort_v,
            "pages": pdocs, "flags": {"coracao-de-rubi-t20": {"av": av_key}},
            "_stats": {"systemId": "tormenta20", "systemVersion": "1.5.025", "coreVersion": "13.341"},
        }

    SPECS = [
        ("av1_guia", "Guia da Jornada Heroica: Coração de Rubi", "av1", 100000, [
            {"type": "text", "name": "Visão Geral das 6 Aventuras", "content": (
                "<p><strong>Jornada Heroica: Coração de Rubi (2ª Edição — Jogo do Ano)</strong> leva um grupo de heróis do 1º ao 20º nível em 6 aventuras épicas:</p>"
                "<ol>"
                "<li><strong>Forja de Heróis (Nv. 1–3):</strong> Yuvalin, a Guilda dos Mineradores, Zelin Alexevich e Rodford Varhim.</li>"
                "<li><strong>O Segredo das Minas (Nv. 4–6):</strong> Os 4 andares das Minas Heldret, Tallaka e a Abominação Rubi.</li>"
                "<li><strong>Blefe Fatal (Nv. 7–10):</strong> Aslothia, Bac Arat, o Leilão das Sombras e o Cassino Dimensional de Rà.</li>"
                "<li><strong>Caravana Cartesiana (Nv. 11–13):</strong> Vectora, Pântano dos Vermes, Sckharshantallas e Uivantes com o Parvathar.</li>"
                "<li><strong>Mentes Malignas (Nv. 14–17):</strong> O Cerco Purista a Yuvalin, Príncipe Conrad Kor Kovith e ARQUEMIS-B.</li>"
                "<li><strong>Horizonte de Sangue (Nv. 18–20):</strong> As Armas de Rhond, os 4 Cardeais de Aharadak e o Ritual da Essência.</li>"
                "</ol>"
            )},
        ]),
        ("av1_yuvalin", "Av. 1 — Yuvalin: Mapa Oficial e Mural de Aventuras", "av1", 200000, [
            {"type": "image", "name": "Mapa Oficial de Yuvalin", "src": f"{MOD_PREFIX}/handouts/01_yuvalin_mapa_oficial.webp", "caption": "Mapa oficial da Cidade-Forja de Yuvalin (Livro Coração de Rubi)"},
            {"type": "image", "name": "Vista de Yuvalin", "src": f"{MOD_PREFIX}/handouts/01_yuvalin_vista.webp", "caption": "Ilustração oficial das forjas e muralhas de Yuvalin"},
            {"type": "image", "name": "Mural de Aventuras da Guilda", "src": f"{MOD_PREFIX}/handouts/01_mural_aventuras.webp", "caption": "O mural de contratos da Guilda dos Mineradores"},
        ]),
        ("av2_tallaka", "Av. 2 — Laboratório de Aço-Rubi de Tallaka", "av2", 300000, [
            {"type": "image", "name": "Laboratório de Tallaka", "src": f"{MOD_PREFIX}/handouts/02_laboratorio_tallaka.webp", "caption": "Ilustração oficial dos laboratórios secretos nas profundezas das Minas Heldret"},
        ]),
        ("av3_ra", "Av. 3 — Rà e o Cassino Dimensional", "av3", 400000, [
            {"type": "image", "name": "Rà (Ilustração Oficial)", "src": f"{MOD_PREFIX}/handouts/03_ra_cassino.webp", "caption": "Rà, a enigmática anfitriã do Cassino Dimensional em Bac Arat"},
        ]),
        ("av4_caravana", "Av. 4 — Caravana Cartesiana: Masaru, Raisenzan e Bhalorg", "av4", 500000, [
            {"type": "image", "name": "Masaru Yuudai & Raisenzan", "src": f"{MOD_PREFIX}/handouts/04_masaru_raisenzan.webp", "caption": "Ilustração oficial da Aventura 4: Caravana Cartesiana"},
            {"type": "image", "name": "Montanhas Uivantes & Bhalorg", "src": f"{MOD_PREFIX}/handouts/04_bhalorg_uivantes.webp", "caption": "Confronto nas Montanhas Uivantes (Livro Coração de Rubi)"},
        ]),
        ("av5_cerco", "Av. 5 — O Cerco Purista: Príncipe Conrad e ARQUEMIS-B", "av5", 600000, [
            {"type": "image", "name": "Príncipe Conrad Kor Kovith", "src": f"{MOD_PREFIX}/handouts/05_conrad_kor_kovith.webp", "caption": "Ilustração oficial do comandante purista Príncipe Conrad Kor Kovith"},
            {"type": "image", "name": "ARQUEMIS-B (Colosso Purista)", "src": f"{MOD_PREFIX}/handouts/05_arquemis_b.webp", "caption": "Ilustração oficial da máquina de guerra colossal ARQUEMIS-B"},
        ]),
        ("av6_tormenta", "Av. 6 — Horizonte de Sangue: Cardeais e Coração da Tormenta", "av6", 700000, [
            {"type": "image", "name": "Os Cardeais de Aharadak", "src": f"{MOD_PREFIX}/handouts/06_cardeais_tormenta.webp", "caption": "Ilustração oficial dos Cardeais na área de Tormenta"},
            {"type": "image", "name": "O Coração da Tormenta", "src": f"{MOD_PREFIX}/handouts/06_coracao_tormenta.webp", "caption": "Ahar'kadhan e o Coração da Tormenta"},
            {"type": "image", "name": "Horizonte de Sangue", "src": f"{MOD_PREFIX}/handouts/06_horizonte_sangue.webp", "caption": "O clímax épico da Jornada Heroica"},
        ]),
    ]

    for seed, name, av_key, sv, pages in SPECS:
        j = make_j(seed, name, av_key, sv, pages)
        journals_out.append(j)
        kv.append((f"!journal!{j['_id']}", json.dumps(j, ensure_ascii=False)))

    write_leveldb_pack(os.path.join(REPO, "packs", "diarios"), kv)
    return journals_out


def build_aventuras_pack(actors, items, scenes, journals):
    """
    Constrói o compêndio nativo `type: Adventure` (packs/aventuras) com as 6 Aventuras
    da Jornada Heroica: Coração de Rubi — cada uma com capa oficial do livro, descrição,
    pastas organizadas e botão nativo 'Importar Aventura' no Foundry VTT (v13 e v14).
    """
    actor_folder_map = {det_id("folder:ameacas:" + f"av{i}"): f"av{i}" for i in range(1, 7)}
    hazard_av_map = {
        "Fuga dos Papa-Dim (Perigo Complexo)": "av3",
        "Burocracia Arcana (Perigo Complexo)": "av4",
        "Jogo de Influências (Perigo Complexo)": "av4",
        "Desmoronamento (Perigo Complexo)": "av4",
        "Perseguição Celeste (Perigo Complexo)": "av5",
        "O Código Lefeu (Perigo Complexo)": "av5",
        "O Ritual da Essência (Encontro Climático)": "av6",
    }
    scene_folder_map = {det_id("folder:cenas:" + f"av{i}"): f"av{i}" for i in range(1, 7)}

    def classify_item_av(it):
        src = str(it.get("system", {}).get("source", ""))
        for n in ("1", "2", "3", "4", "5", "6"):
            if f"Aventura {n}" in src:
                return f"av{n}"
        if "Aventuras 3–6" in src or "Parvathar" in it.get("name", ""):
            return "av3"
        return "av6"

    ADV_META = [
        ("av1", "Coração de Rubi — Aventura 1: Forja de Heróis", "Níveis 1 a 3 · Yuvalin, a Cidade-Forja",
         f"{MOD_PREFIX}/covers/av1.webp", "#a12b2b",
         "Ponto de partida da Jornada Heroica, <strong>Forja de Heróis</strong> leva personagens do 1º ao 3º nível pelos trabalhos da Guilda dos Mineradores em Yuvalin, até o confronto contra o bando de Zelin Alexevich e o julgamento de Rodford Varhim."),
        ("av2", "Coração de Rubi — Aventura 2: O Segredo das Minas", "Níveis 4 a 6 · A Câmara Anã de Tallaka",
         f"{MOD_PREFIX}/covers/av2.webp", "#8f3224",
         "A aventura de exploração nas profundezas das minas de Yuvalin, revelando os laboratórios de aço-rubi de Tallaka, o golem <em>K</em>, Lonien, Jaren, Guardiões de Aço e Rubi, Trolls Rubi e a terrível <strong>Abominação Rubi</strong>."),
        ("av3", "Coração de Rubi — Aventura 3: Blefe Fatal", "Níveis 7 a 10 · Aslavi & O Leilão das Sombras",
         f"{MOD_PREFIX}/covers/av3.webp", "#6d2966",
         "Em busca do artefato desaparecido, os heróis rumam a Aslothia para o infame Leilão das Sombras em Bac Arat — enfrentando o vampiro Dazan, a <strong>Fuga dos Papa-Dim</strong>, Assassinos Putrefatos, o Trio de Elfos e o Cassino Dimensional de <strong>Rà</strong>."),
        ("av4", "Coração de Rubi — Aventura 4: Caravana Cartesiana", "Níveis 11 a 13 · Vectora, Salistick, Sckharshantallas e Uivantes",
         f"{MOD_PREFIX}/covers/av4.webp", "#275e78",
         "Para restaurar o <strong>Parvathar</strong>, os heróis viajam a bordo de Vectora com Masaru Yuudai e Raisenzan para absorver energias primordiais no Pântano dos Vermes (Pudim Alvinegro), Sckharshantallas (Thalliathos) e Montanhas Uivantes (Bhalorg), enquanto enfrentam Aaron Sauer e a Capitã Alurra."),
        ("av5", "Coração de Rubi — Aventura 5: Mentes Malignas", "Níveis 14 a 17 · O Cerco Purista a Yuvalin",
         f"{MOD_PREFIX}/covers/av5.webp", "#3f4c5e",
         "Yuvalin foi tomada pela Supremacia Purista! A bordo do <em>Mariposa</em> de Lislah Céu Negro, os heróis caçam os <strong>Três Espectros Invisíveis</strong>, enfrentam o <strong>Príncipe Conrad Kor Kovith</strong> na Forja Central e confrontam o colosso <strong>ARQUEMIS-B</strong> e seu <strong>Reator de Tormenta</strong>."),
        ("av6", "Coração de Rubi — Aventura 6: Horizonte de Sangue", "Níveis 18 a 20 · Rhond, Ahar'kadhan e o Coração da Tormenta",
         f"{MOD_PREFIX}/covers/av6.webp", "#7a0e1b",
         "O clímax épico da Jornada Heroica! Após se equiparem com as <strong>Armaduras Rubras</strong> de Reynard e as lendárias <strong>Armas de Rhond</strong>, os heróis invadem a área de Tormenta de Zakharov para desafiar os <strong>Quatro Cardeais de Aharadak</strong> e realizar o <strong>Ritual da Essência</strong>."),
    ]

    kv = []
    adventures_out = []

    for idx, (av_key, title, caption, cover_img, color, summary_html) in enumerate(ADV_META):
        adv_id = det_id("adventure:" + av_key)
        short_label = title.replace("Coração de Rubi — ", "")

        f_actor   = make_folder_doc(f"adv:{av_key}:actor",   f"Coração de Rubi — {short_label}", "Actor",        (idx + 1) * 100000, color)
        f_item    = make_folder_doc(f"adv:{av_key}:item",    f"Coração de Rubi — {short_label}", "Item",         (idx + 1) * 100000, color)
        f_scene   = make_folder_doc(f"adv:{av_key}:scene",   f"Coração de Rubi — {short_label}", "Scene",        (idx + 1) * 100000, color)
        f_journal = make_folder_doc(f"adv:{av_key}:journal", f"Coração de Rubi — {short_label}", "JournalEntry", (idx + 1) * 100000, color)

        adv_actors = []
        for a in actors:
            mapped = hazard_av_map.get(a["name"]) if a.get("type") == "hazard" else actor_folder_map.get(a.get("folder"))
            if mapped == av_key:
                ac = copy.deepcopy(a)
                ac["folder"] = f_actor["_id"]
                adv_actors.append(ac)

        adv_items = []
        for it in items:
            if classify_item_av(it) == av_key:
                ic = copy.deepcopy(it)
                ic["folder"] = f_item["_id"]
                adv_items.append(ic)

        adv_scenes = []
        for sc in scenes:
            if scene_folder_map.get(sc.get("folder")) == av_key:
                scc = copy.deepcopy(sc)
                scc["folder"] = f_scene["_id"]
                adv_scenes.append(scc)

        adv_journals = []
        for j in journals:
            if j.get("flags", {}).get("coracao-de-rubi-t20", {}).get("av") == av_key:
                jc = copy.deepcopy(j)
                jc["folder"] = f_journal["_id"]
                adv_journals.append(jc)

        adv_folders = []
        if adv_actors:   adv_folders.append(f_actor)
        if adv_items:    adv_folders.append(f_item)
        if adv_scenes:   adv_folders.append(f_scene)
        if adv_journals: adv_folders.append(f_journal)

        n_haz = sum(1 for a in adv_actors if a.get("type") == "hazard")
        n_npc = len(adv_actors) - n_haz
        desc_html = (
            f"<p style=\"text-align:justify\">{summary_html}</p>"
            f"<hr />"
            f"<p><strong>Conteúdo incluído nesta importação:</strong></p>"
            f"<ul>"
            f"<li><strong>Ameaças e NPCs:</strong> {n_npc} fichas com tokens oficiais (molduras oficiais T20)</li>"
            + (f"<li><strong>Perigos Complexos:</strong> {n_haz} ficha(s) nativa(s)</li>" if n_haz else "")
            + (f"<li><strong>Itens, Armas, Artefatos e Poderes:</strong> {len(adv_items)} itens prontos</li>" if adv_items else "")
            + f"<li><strong>Mapas / Cenas Táticas:</strong> {len(adv_scenes)} cenas em .webp com grade métrica configurada</li>"
            + (f"<li><strong>Diários e Handouts Oficiais:</strong> {len(adv_journals)} entrada(s) ilustrada(s)</li>" if adv_journals else "")
            + "</ul>"
            f"<p><em>Compatível com Foundry VTT v13 e v14 (Tormenta20 1.5+). Clique em <strong>Importar Aventura</strong> abaixo para trazer todas as pastas organizadas para o seu mundo.</em></p>"
        )

        adv_doc = {
            "_id": adv_id,
            "name": title,
            "img": cover_img,
            "caption": caption,
            "description": desc_html,
            "actors": adv_actors,
            "combats": [],
            "items": adv_items,
            "journal": adv_journals,
            "scenes": adv_scenes,
            "tables": [], "macros": [], "cards": [], "playlists": [],
            "folders": adv_folders,
            "folder": None,
            "sort": (idx + 1) * 100000,
            "flags": {},
            "_stats": {"coreVersion": "13.341", "systemId": "tormenta20", "systemVersion": "1.5.025"},
        }
        adventures_out.append(adv_doc)
        kv.append((f"!adventures!{adv_id}", json.dumps(adv_doc, ensure_ascii=False)))

    write_leveldb_pack(os.path.join(REPO, "packs", "aventuras"), kv)
    return adventures_out


def verify_all(actors, items, scenes, journals, adventures):
    missing = []
    external = []
    def check_path(label, p):
        if not p: return
        if p.startswith(("http://", "https://")):
            external.append((label, p))
            return
        if p.startswith(MOD_PREFIX + "/"):
            rel = p[len(MOD_PREFIX) + 1:]
            if not os.path.exists(os.path.join(REPO, rel)):
                missing.append((label, p))

    for a in actors:
        check_path(f"Actor:{a['name']}", a.get("img"))
        check_path(f"Token:{a['name']}", a.get("prototypeToken", {}).get("texture", {}).get("src"))
        for it in a.get("items", []):
            check_path(f"ActItem:{a['name']}/{it.get('name')}", it.get("img"))
    for it in items:
        check_path(f"Item:{it['name']}", it.get("img"))
    for sc in scenes:
        check_path(f"Scene:{sc['name']}", sc.get("background", {}).get("src"))
    for j in journals:
        for p in j.get("pages", []):
            if p.get("type") == "image":
                check_path(f"Journal:{j['name']}/{p['name']}", p.get("src"))
    for adv in adventures:
        check_path(f"Adventure:{adv['name']}", adv.get("img"))

    print(f"\n=== VERIFICAÇÃO DE INTEGRIDADE ===")
    print(f"Aventuras (Importador 1-clique): {len(adventures)}")
    for adv in adventures:
        print(f"  - {adv['name']}: {len(adv['actors'])} atores, {len(adv['items'])} itens, {len(adv['scenes'])} mapas, {len(adv['journal'])} diários")
    print(f"Atores (Ameaças + Perigos): {len(actors)}")
    print(f"Itens (Armas/Equip/Artefatos/Alq/Poderes/Rhond): {len(items)}")
    print(f"Cenas (Mapas Av 1–6): {len(scenes)}")
    print(f"Diários & Handouts Oficiais: {len(journals)}")
    print(f"URLs externas encontradas: {len(external)}")
    print(f"Arquivos locais faltando: {len(missing)}")
    if external: print("EXTERNAL:", external[:10])
    if missing:  print("MISSING:", missing[:10])
    assert not external, "External URLs detected!"
    assert not missing, "Missing local asset paths detected!"


if __name__ == "__main__":
    actors     = build_ameacas_pack()
    items      = build_itens_pack()
    scenes     = build_cenas_pack()
    journals   = build_diarios_pack()
    adventures = build_aventuras_pack(actors, items, scenes, journals)
    verify_all(actors, items, scenes, journals, adventures)
    print("\nALL 5 LEVELDB COMPENDIUMS BUILT & VERIFIED SUCCESSFULLY!")
