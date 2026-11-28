"""
Catálogo completo de Armas, Armaduras, Acessórios, Artefatos, Alquímicos, Consumíveis,
Tesouros, Poderes, Parceiros e as 28 Propriedades Específicas das Armas de Rhond
de Jornada Heroica: Coração de Rubi (2ª Edição — Jogo do Ano).
"""

MOD_IMG = "modules/coracao-de-rubi-t20"

# Helper para montar Active Effects no formato compatível v13 + v14 (compat-v14.mjs converte automaticamente na v14)
def fx_passive(name, icon, changes, transfer=True, disabled=False):
    return {
        "name": name,
        "icon": icon,
        "changes": [{"key": k, "mode": m, "value": str(v), "priority": None} for k, m, v in changes],
        "disabled": disabled,
        "duration": {"rounds": None, "startTime": None, "seconds": None, "combat": None, "turns": None, "startRound": None, "startTurn": None},
        "transfer": transfer,
        "flags": {"tormenta20": {"onuse": False, "durationScene": False}},
    }

def fx_scene(name, icon, changes, transfer=False, disabled=False):
    return {
        "name": name,
        "icon": icon,
        "changes": [{"key": k, "mode": m, "value": str(v), "priority": None} for k, m, v in changes],
        "disabled": disabled,
        "duration": {"rounds": None, "startTime": None, "seconds": None, "combat": None, "turns": None, "startRound": None, "startTurn": None},
        "transfer": transfer,
        "flags": {"tormenta20": {"onuse": False, "durationScene": True}},
    }

def fx_onuse(name, icon, changes, custo="", flags_extra=None, disabled=True):
    fl = {"onuse": True, "custo": str(custo), "aumenta": False, "durationScene": False}
    if flags_extra:
        fl.update(flags_extra)
    return {
        "name": name,
        "icon": icon,
        "changes": [{"key": k, "mode": m, "value": str(v), "priority": None} for k, m, v in changes],
        "disabled": disabled,
        "duration": {"rounds": None, "startTime": None, "seconds": None, "combat": None, "turns": None, "startRound": None, "startTurn": None},
        "transfer": True,
        "flags": {"tormenta20": fl},
    }

# ==================== 1. ARMAS (13) ====================
ARMAS = [
    {
        "name": "Adaga do Último Suspiro",
        "folder": "armas",
        "img": f"{MOD_IMG}/icons/arma-adaga-ultimo-suspiro.webp",
        "preco": 70000, "espacos": 1, "proficiencia": "simples", "proposito": "corpo-a-corpo", "empunhadura": "leve",
        "dano": "1d4+2", "tipo_dano": "perfuracao", "crit_m": 19, "crit_x": 2, "atk_bonus": 2,
        "alcance": "curto", "source": "Coração de Rubi (JdA), Aventura 3, p. 60",
        "desc": (
            "<p>Uma adaga prateada com uma lágrima vermelha em rubi na base de sua lâmina e empunhadura totalmente preta. "
            "A <em>Último Suspiro</em> é uma <strong>adaga formidável (+2 ataque e dano), assassina e sanguinária</strong>.</p>"
            "<p><strong>Último Suspiro (2 PM):</strong> Você pode gastar 2 PM para tocar em um cadáver e ver a última cena vista por esta criatura antes de morrer.</p>"
            "<p><em>Arma específica; preço T$ 70.000.</em></p>"
        ),
        "effects": [
            fx_onuse("Assassina (Dados de Furtivo d8)", f"{MOD_IMG}/icons/arma-adaga-ultimo-suspiro.webp",
                     [], custo="", flags_extra={"self": True}),
        ],
    },
    {
        "name": "Bacamarte",
        "folder": "armas",
        "img": f"{MOD_IMG}/icons/arma-bacamarte.webp",
        "preco": 450, "espacos": 2, "proficiencia": "fogo", "proposito": "disparo", "empunhadura": "duas",
        "dano": "4d6", "tipo_dano": "perfuracao", "crit_m": 19, "crit_x": 3, "atk_bonus": 0,
        "alcance": "curto", "source": "Coração de Rubi (JdA), Aventura 4, p. 69",
        "desc": (
            "<p>Arma de fogo de Salistick com boca larga, capaz de espalhar a munição em um <strong>cone de 6m</strong> (seu alcance máximo).</p>"
            "<p>Para atacar, faça um teste de ataque à distância e compare com a Defesa de cada criatura na área. "
            "Recarregar exige uma <strong>ação completa e 2 balas</strong>.</p>"
            "<p><em>Arma de fogo de duas mãos • Dano 4d6 • Crítico 19/×3 • Perfuração • Preço T$ 450 • 2 espaços.</em></p>"
        ),
        "effects": [],
    },
    {
        "name": "Machado Anão de Aço-Rubi (Cofre de Tallaka)",
        "folder": "armas",
        "img": f"{MOD_IMG}/icons/arma-machado-aco-rubi.webp",
        "preco": 9030, "espacos": 1, "proficiencia": "exotica", "proposito": "corpo-a-corpo", "empunhadura": "uma",
        "dano": "1d10", "tipo_dano": "corte", "crit_m": 19, "crit_x": 3, "atk_bonus": 1,
        "alcance": "", "source": "Coração de Rubi (JdA), Aventura 2, p. 41",
        "desc": (
            "<p>Machado anão <strong>certeiro (+1 ataque), preciso (+1 margem de ameaça) e feito de aço-rubi</strong>, "
            "encontrado no cofre secreto de Tallaka no quarto andar da câmara anã.</p>"
            "<p>Por ser feito de aço-rubi, seus ataques ignoram redução de dano de criaturas da Tormenta e ignoram imunidade a acertos críticos dos lefeu.</p>"
        ),
        "effects": [],
    },
    {
        "name": "Presa da Tempestade",
        "folder": "armas",
        "img": f"{MOD_IMG}/icons/arma-presa-tempestade.webp",
        "preco": 30000, "espacos": 1, "proficiencia": "exotica", "proposito": "corpo-a-corpo", "empunhadura": "uma",
        "dano": "1d8+2", "tipo_dano": "corte", "crit_m": 18, "crit_x": 2, "atk_bonus": 4,
        "alcance": "", "source": "Coração de Rubi (JdA), Aventura 4, p. 81",
        "desc": (
            "<p>A lâmina celestial empunhada pelos gêmeos Kaminari e Raijin no Templo Ozora: uma <strong>katana pungente (+2 ataque), de mitral (+1 margem, ágil) e formidável (+2 ataque e dano)</strong>.</p>"
        ),
        "effects": [],
    },
    {
        "name": "Espada da Tormenta",
        "folder": "armas",
        "img": f"{MOD_IMG}/icons/arma-espada-tormenta.webp",
        "preco": 46600, "espacos": 2, "proficiencia": "exotica", "proposito": "corpo-a-corpo", "empunhadura": "uma",
        "dano": "1d12+4", "tipo_dano": "corte", "crit_m": 17, "crit_x": 2, "atk_bonus": 2,
        "extra_dano": [("1d6", "essencia")],
        "alcance": "", "source": "Coração de Rubi (JdA), Aventura 6, p. 126",
        "desc": (
            "<p>Esta arma possui lâmina serrilhada com centenas de dentes que crescem a olhos vistos, enquanto os antigos caem e são substituídos por novos. "
            "O cabo lembra o corpo de uma lacraia, com garras que se cravam na mão do usuário.</p>"
            "<p>A <strong>Espada da Tormenta</strong> é uma <strong>espada bastarda aumentada, atroz (+2 dano), de matéria vermelha (+1d6 dano, –1 PV ao atacar), ameaçadora (dobra margem) e formidável (+2 ataque e dano)</strong> "
            "que fornece <strong>+5 em testes para evitar ser desarmada</strong>.</p>"
            "<p><em>Arma específica maior; preço T$ 46.600.</em></p>"
        ),
        "effects": [],
    },
    {
        "name": "Lâmina Carmesim (Adramalek)",
        "folder": "armas",
        "img": f"{MOD_IMG}/icons/arma-lamina-carmesim.webp",
        "preco": 80000, "espacos": 3, "proficiencia": "marcial", "proposito": "corpo-a-corpo", "empunhadura": "duas",
        "dano": "3d6+5", "tipo_dano": "corte", "crit_m": 16, "crit_x": 2, "atk_bonus": 5,
        "extra_dano": [("1d6", "essencia")],
        "alcance": "", "source": "Coração de Rubi (JdA), Aventura 6, p. 122",
        "desc": (
            "<p>A colossal espada do Cardeal da Dominação: um <strong>montante aumentado de matéria vermelha, certeiro, cruel, preciso, ameaçador e magnífico (+4 ataque e dano)</strong>.</p>"
        ),
        "effects": [],
    },
    {
        "name": "Arma de Rhond (Aço-Rubi Magnífica)",
        "folder": "armas",
        "img": f"{MOD_IMG}/icons/arma-de-rhond.webp",
        "preco": 0, "espacos": 1, "proficiencia": "marcial", "proposito": "corpo-a-corpo", "empunhadura": "uma",
        "dano": "1d10+4", "tipo_dano": "corte", "crit_m": 19, "crit_x": 2, "atk_bonus": 4,
        "alcance": "", "source": "Coração de Rubi (JdA), Aventura 6, p. 109",
        "desc": (
            "<p>Arma ou manopla forjada pessoalmente pelo Deus Menor das Armas em aço-rubi puríssimo usando o <em>Parvathar</em>. "
            "<strong>Estas armas NÃO perdem seus encantos dentro de áreas de Tormenta</strong> e ignoram RD e imunidade a críticos dos lefeu.</p>"
            "<ul>"
            "<li><strong>2 rodadas contra Rhond:</strong> Arma de aço-rubi <em>formidável</em> (+2), +1 melhoria e +1 encanto à escolha.</li>"
            "<li><strong>3 rodadas contra Rhond:</strong> Arma de aço-rubi <em>magnífica</em> (+4), +2 melhorias, +1 encanto e 1 Propriedade Específica de Classe.</li>"
            "<li><strong>4 rodadas contra Rhond:</strong> Arma de aço-rubi <em>magnífica</em> (+4), +3 melhorias, +2 encantos e as 2 Propriedades Específicas de Classe.</li>"
            "</ul>"
            "<p>Personalize o dado de dano, melhorias e encantos na ficha e adicione os poderes da pasta <em>Propriedades das Armas de Rhond</em>!</p>"
        ),
        "effects": [],
    },
    {
        "name": "Lança Rasgacéus (Arsenal de Rhond)",
        "folder": "armas",
        "img": f"{MOD_IMG}/icons/arma-lanca-rasgaceus.webp",
        "preco": 0, "espacos": 1, "proficiencia": "marcial", "proposito": "corpo-a-corpo", "empunhadura": "uma",
        "dano": "1d8+4", "tipo_dano": "essencia", "crit_m": 20, "crit_x": 3, "atk_bonus": 4,
        "extra_dano": [("1d6", "eletricidade"), ("4d8+4", "eletricidade")],
        "alcance": "curto", "source": "Coração de Rubi (JdA), Aventura 6, p. 127",
        "desc": (
            "<p>Uma das seis armas lendárias do arsenal pessoal de Rhond. Causa dano de <strong>essência (×3) + 1d6 eletricidade</strong> e <strong>ignora 20 pontos de RD</strong>.</p>"
            "<p>Além disso, uma criatura atingida sofre <strong>4d8+4 pontos de dano de eletricidade</strong> (Fortitude CD 47 reduz à metade).</p>"
        ),
        "effects": [],
    },
    {
        "name": "Mangual Punição (Arsenal de Rhond)",
        "folder": "armas",
        "img": f"{MOD_IMG}/icons/arma-mangual-punicao.webp",
        "preco": 0, "espacos": 1, "proficiencia": "marcial", "proposito": "corpo-a-corpo", "empunhadura": "uma",
        "dano": "1d12+4", "tipo_dano": "impacto", "crit_m": 20, "crit_x": 2, "atk_bonus": 4,
        "alcance": "", "source": "Coração de Rubi (JdA), Aventura 6, p. 127",
        "desc": (
            "<p>Uma das seis armas lendárias do arsenal pessoal de Rhond. Causa <strong>sangrando cumulativo</strong> e deixa o alvo <strong>fraco</strong> (e então <strong>debilitado</strong>).</p>"
            "<p>Quando acerta um ataque com essa arma, lança <em>Dissipar Magia</em> contra o alvo do ataque.</p>"
        ),
        "effects": [],
    },
    {
        "name": "Martelo de Guerra Implacável (Arsenal de Rhond)",
        "folder": "armas",
        "img": f"{MOD_IMG}/icons/arma-martelo-implacavel.webp",
        "preco": 0, "espacos": 1, "proficiencia": "marcial", "proposito": "corpo-a-corpo", "empunhadura": "uma",
        "dano": "1d10+4", "tipo_dano": "impacto", "crit_m": 17, "crit_x": 2, "atk_bonus": 4,
        "alcance": "", "source": "Coração de Rubi (JdA), Aventura 6, p. 127",
        "desc": (
            "<p>Uma das seis armas lendárias do arsenal pessoal de Rhond (crítico 17).</p>"
            "<p>Uma criatura atingida deve passar em <strong>Fortitude (CD 47)</strong> ou fica <strong>caída</strong> e é empurrada 1,5m (+1,5m para cada 5 pontos de diferença). "
            "Se colidir contra um objeto, sofre 1d6 de impacto por 1,5m empurrado.</p>"
        ),
        "effects": [],
    },
    {
        "name": "Espada Bastarda Vitória (Arsenal de Rhond)",
        "folder": "armas",
        "img": f"{MOD_IMG}/icons/arma-espada-vitoria.webp",
        "preco": 0, "espacos": 1, "proficiencia": "exotica", "proposito": "corpo-a-corpo", "empunhadura": "uma",
        "dano": "1d12+4", "tipo_dano": "corte", "crit_m": 19, "crit_x": 2, "atk_bonus": 4,
        "alcance": "", "source": "Coração de Rubi (JdA), Aventura 6, p. 127",
        "desc": (
            "<p>Uma das seis armas lendárias do arsenal pessoal de Rhond. "
            "Quando faz um ataque com esta espada bastarda, o portador <strong>rola dois dados e usa o melhor resultado</strong>.</p>"
        ),
        "effects": [],
    },
    {
        "name": "Maça Estilhaçadora (Arsenal de Rhond)",
        "folder": "armas",
        "img": f"{MOD_IMG}/icons/arma-maca-estilhacadora.webp",
        "preco": 0, "espacos": 1, "proficiencia": "simples", "proposito": "corpo-a-corpo", "empunhadura": "uma",
        "dano": "1d12+4", "tipo_dano": "impacto", "crit_m": 20, "crit_x": 3, "atk_bonus": 4,
        "extra_dano": [("2d8", "impacto")],
        "alcance": "", "source": "Coração de Rubi (JdA), Aventura 6, p. 127",
        "desc": (
            "<p>Uma das seis armas lendárias do arsenal pessoal de Rhond (×3). Causa <strong>+2d8 contra construtos e objetos</strong> e ignora a redução de dano deles.</p>"
            "<p>Um objeto destruído por esta arma explode em estilhaços, causando <strong>3d6 pontos de dano de corte</strong> em todas as criaturas adjacentes.</p>"
        ),
        "effects": [],
    },
    {
        "name": "Espada Longa Devoradora (Arsenal de Rhond)",
        "folder": "armas",
        "img": f"{MOD_IMG}/icons/arma-espada-devoradora.webp",
        "preco": 0, "espacos": 1, "proficiencia": "marcial", "proposito": "corpo-a-corpo", "empunhadura": "uma",
        "dano": "1d10+4", "tipo_dano": "corte", "crit_m": 19, "crit_x": 2, "atk_bonus": 4,
        "alcance": "", "source": "Coração de Rubi (JdA), Aventura 6, p. 127",
        "desc": (
            "<p>Uma das seis armas lendárias do arsenal pessoal de Rhond (crítico 19). "
            "Uma criatura atingida por esta arma <strong>perde PM em quantidade igual à metade do dano sofrido</strong>.</p>"
        ),
        "effects": [],
    },
]

# ==================== 2. ARMADURAS E ACESSÓRIOS (8) ====================
EQUIPAMENTOS = [
    {
        "name": "Manopla dos Anões",
        "folder": "equipamentos",
        "img": f"{MOD_IMG}/icons/equip-manopla-anoes.webp",
        "tipo": "acessorio", "preco": 9000, "espacos": 1, "defesa": 0, "penalidade": 0,
        "source": "Coração de Rubi (JdA), Aventura 2, p. 43",
        "desc": (
            "<p>Esta manopla de aço-rubi foi originalmente criada por mestres anões e encontrada no laboratório do 4º andar das minas.</p>"
            "<p><strong>Ativação (Livre, 1 PM):</strong> Uma vez por rodada, você pode gastar 1 PM para receber <strong>+2 em Força por 1 rodada</strong>.</p>"
            "<p><em>Acessório menor; preço T$ 9.000.</em></p>"
        ),
        "effects": [
            fx_passive("Manopla dos Anões (+2 Força, 1 PM)", f"{MOD_IMG}/icons/equip-manopla-anoes.webp",
                       [("system.atributos.for.bonus", 2, 2)], transfer=True, disabled=True),
        ],
    },
    {
        "name": "Pingente da Sereia Adormecida",
        "folder": "equipamentos",
        "img": f"{MOD_IMG}/icons/equip-pingente-sereia.webp",
        "tipo": "acessorio", "preco": 3000, "espacos": 1, "defesa": 0, "penalidade": 0,
        "source": "Coração de Rubi (JdA), Aventura 3, p. 60",
        "desc": (
            "<p>Uma pérola enorme e brilhante, envolta em uma rede de fios de prata (Leilão de Bac Arat).</p>"
            "<p>Seu usuário se torna <strong>imune a sono</strong> e sua recuperação de PV e PM é sempre <strong>confortável</strong>. "
            "Além disso, você pode gastar uma <strong>ação de movimento e 1 PM</strong> para remover uma condição de fadiga de qualquer criatura em alcance curto.</p>"
            "<p><em>Acessório menor; preço T$ 3.000.</em></p>"
        ),
        "effects": [],
    },
    {
        "name": "Cálices Encantados de Mulk",
        "folder": "equipamentos",
        "img": f"{MOD_IMG}/icons/equip-calices-mulk.webp",
        "tipo": "acessorio", "preco": 7500, "espacos": 1, "defesa": 0, "penalidade": 0,
        "source": "Coração de Rubi (JdA), Aventura 3, p. 60",
        "desc": (
            "<p>Um par de cálices de vidro elegantes, idênticos para qualquer um exceto seu usuário (Leilão de Bac Arat).</p>"
            "<p>Ao pronunciar a palavra de comando, o usuário enxerga um dos cálices escurecer. O cálice escuro torna venenoso qualquer líquido dentro dele "
            "(quem beber faz <strong>Fortitude CD Int</strong> ou fica <strong>enjoado</strong> e perde <strong>4d12 PV de veneno por rodada durante 10 rodadas</strong>). "
            "O outro cálice transforma qualquer líquido em <strong>antídoto</strong>.</p>"
            "<p><em>Acessório médio; preço T$ 7.500.</em></p>"
        ),
        "effects": [],
    },
    {
        "name": "Manoplas do Mestre Moldador",
        "folder": "equipamentos",
        "img": f"{MOD_IMG}/icons/equip-manoplas-moldador.webp",
        "tipo": "acessorio", "preco": 21000, "espacos": 1, "defesa": 0, "penalidade": 0,
        "source": "Coração de Rubi (JdA), Aventura 3, p. 60",
        "desc": (
            "<p>Par de manoplas grossas feitas de couro avermelhado e reforçadas com aço (Leilão de Bac Arat).</p>"
            "<p>Permitem moldar rocha e minérios comuns (não material especial) com as mãos. Você pode lançar <em>Transmutar Objetos</em> com o aprimoramento adicional: "
            "<strong>+3 PM:</strong> muda a execução para ação completa e a duração para permanente. Caso já conheça a magia, o custo diminui em <strong>–1 PM</strong>.</p>"
            "<p><em>Acessório médio; preço T$ 21.000.</em></p>"
        ),
        "effects": [],
    },
    {
        "name": "Anel do Escudo Mental",
        "folder": "equipamentos",
        "img": f"{MOD_IMG}/icons/equip-anel-escudo-mental.webp",
        "tipo": "acessorio", "preco": 24000, "espacos": 1, "defesa": 0, "penalidade": 0,
        "source": "Coração de Rubi (JdA), Aventura 4, p. 79",
        "desc": (
            "<p>Anel arcano usado pelo comandante purista Aaron Sauer. Concede <strong>imunidade a efeitos de adivinhação</strong> e protege a mente do usuário contra leitura de pensamentos.</p>"
        ),
        "effects": [],
    },
    {
        "name": "Couraça Polida Cáustica",
        "folder": "equipamentos",
        "img": f"{MOD_IMG}/icons/equip-couraca-caustica.webp",
        "tipo": "leve", "preco": 19500, "espacos": 2, "defesa": 5, "penalidade": -4,
        "source": "Coração de Rubi (JdA), Aventura 4, p. 70",
        "desc": (
            "<p>Couraça intacta encontrada sobre um esqueleto preso nas raízes do Pântano dos Vermes. "
            "Possui a melhoria <strong>Polida</strong> (+5 Defesa na primeira rodada de combate) e o encanto <strong>Cáustica</strong> (redução de ácido 10 e dano ácido de retorno).</p>"
        ),
        "effects": [
            fx_passive("Couraça Cáustica (RD Ácido 10)", f"{MOD_IMG}/icons/equip-couraca-caustica.webp",
                       [("system.tracos.resistencias.acido.bonus", 2, 10)], transfer=True, disabled=False),
        ],
    },
    {
        "name": "Trajes de Frio de Kirima",
        "folder": "equipamentos",
        "img": f"{MOD_IMG}/icons/equip-trajes-kirima.webp",
        "tipo": "traje", "preco": 30, "espacos": 1, "defesa": 0, "penalidade": 0,
        "source": "Coração de Rubi (JdA), Aventura 4, p. 77",
        "desc": (
            "<p>Peles grossas vendidas pelo guia Kirima nas Montanhas Uivantes (com cheiro característico). "
            "Fornecem <strong>+5 em testes de Fortitude contra baixas temperaturas</strong>.</p>"
        ),
        "effects": [
            fx_onuse("Trajes de Kirima (+5 Fort vs Frio)", f"{MOD_IMG}/icons/equip-trajes-kirima.webp",
                     [("bonus", 2, 5)], custo="", flags_extra={"skill": True, "items": "Fortitude"}),
        ],
    },
    {
        "name": "Armadura Rubra (Reynard)",
        "folder": "equipamentos",
        "img": f"{MOD_IMG}/icons/equip-armadura-rubra.webp",
        "tipo": "pesada", "preco": 0, "espacos": 5, "defesa": 10, "penalidade": -5,
        "source": "Coração de Rubi (JdA), Aventura 6, p. 109",
        "desc": (
            "<p>Armadura aberrante e mágica do acervo do arquimago Reynard, feita de matéria vermelha, carapaças e escamas de demônios da Tormenta.</p>"
            "<ul>"
            "<li>Existe em <strong>todos os tipos</strong> do Livro Básico (ajuste Defesa/Penalidade conforme o modelo escolhido) e se adapta automaticamente ao tamanho do usuário.</li>"
            "<li><strong>Não metálica:</strong> Druidas e devotos de Allihanna podem vesti-la sem violar restrições.</li>"
            "<li>Possui <strong>3 melhorias e 3 encantos à escolha do jogador</strong>.</li>"
            "<li><strong>Resistência à Tormenta +5:</strong> +5 em testes de resistência contra efeitos da Tormenta e de lefeu.</li>"
            "</ul>"
        ),
        "effects": [
            fx_onuse("Armadura Rubra (+5 Resistência à Tormenta)", f"{MOD_IMG}/icons/equip-armadura-rubra.webp",
                     [("bonus", 2, 5)], custo="", flags_extra={"skill": True, "items": "Fortitude;Reflexos;Vontade"}),
        ],
    },
]

# ==================== 3. ARTEFATOS (2) ====================
ARTEFATOS = [
    {
        "name": "Parvathar, o Pulmão da Montanha",
        "folder": "artefatos",
        "type": "equipamento",
        "img": f"{MOD_IMG}/icons/artefato-parvathar.webp",
        "tipo": "acessorio", "preco": 0, "espacos": 1, "defesa": 0, "penalidade": 0,
        "source": "Coração de Rubi (JdA), Aventuras 3–6, p. 60 e p. 66",
        "desc": (
            "<p><strong>Artefato Anão.</strong> Um fole de ferreiro lendário forjado pelos ancestrais de Dhormûg em Doherimm, feito de madeira escura com couro escamado e bocal em forma de cabeça de dragão. "
            "Capaz de transformar chamas comuns em chamas rubras para moldar aço-rubi.</p>"
            "<p>Preso ao corpo do usuário, ocupa <strong>1 espaço como item vestido</strong> e concede:</p>"
            "<ul>"
            "<li><strong>Aspirar (Reação, 3 PM):</strong> Quando sofre um efeito que causa dano de <em>ácido, eletricidade, fogo ou frio</em>, gaste 3 PM para reduzir esse dano à metade.</li>"
            "<li><strong>Assoprar (Ação Padrão):</strong> Se já usou <em>Aspirar</em> na cena, dispara um <strong>cone de 6m</strong> causando <strong>1d6 de dano para cada 5 pontos de dano absorvidos</strong> com Aspirar, do mesmo tipo de energia (<strong>Reflexos CD Car</strong> reduz à metade). Precisa recarregar usando Aspirar novamente.</li>"
            "</ul>"
        ),
        "effects": [],
    },
    {
        "name": "Coração de Rubi (Lança de Aharadak)",
        "folder": "artefatos",
        "type": "arma",
        "img": f"{MOD_IMG}/icons/artefato-coracao-rubi.webp",
        "preco": 0, "espacos": 1, "proficiencia": "simples", "proposito": "corpo-a-corpo", "empunhadura": "uma",
        "dano": "1d8+4", "tipo_dano": "perfuracao", "crit_m": 20, "crit_x": 2, "atk_bonus": 4,
        "extra_dano": [("10d6", "perda")],
        "alcance": "curto", "source": "Coração de Rubi (JdA), Aventura 6, p. 120 e p. 124",
        "desc": (
            "<p><strong>Artefato Maior.</strong> O antigo coração da área de Tormenta de Zakharov governada por Aharadak — a chave-portal que ligava Arton à Anticriação.</p>"
            "<p>Em termos de jogo, é uma <strong>lança magnífica (+4 ataque e dano) e veloz</strong> que também causa os efeitos de um <strong>Coração da Tormenta</strong> em qualquer criatura que toque por <strong>1d4 rodadas</strong>:</p>"
            "<ul>"
            "<li>Qualquer não-lefeu afetado (inclusive lefou!) fica <strong>debilitado, enjoado e esmorecido</strong> e perde <strong>10d6 PV por rodada</strong>.</li>"
            "<li>Se for reduzido a 0 PV por este efeito, é <strong>desintegrado</strong>.</li>"
            "</ul>"
        ),
        "effects": [],
    },
]

# ==================== 4. ALQUÍMICOS E CONSUMÍVEIS (11) ====================
CONSUMIVEIS = [
    {
        "name": "Antídoto Universal",
        "folder": "consumiveis",
        "img": f"{MOD_IMG}/icons/cons-antidoto-universal.webp",
        "tipo": "alchemy", "preco": 15, "espacos": 0.5, "execucao": "action",
        "rolls": [], "source": "Coração de Rubi (JdA), Aventura 4, p. 69",
        "desc": "<p>Líquido espesso e verde-escuro produzido em Salistick. Ingeri-lo (ação padrão) <strong>remove uma condição de veneno</strong>.</p><p><em>Preparado alquímico • Preço T$ 15 • 0,5 espaço.</em></p>",
        "effects": [],
    },
    {
        "name": "Elixir da Vida",
        "folder": "consumiveis",
        "img": f"{MOD_IMG}/icons/cons-elixir-vida.webp",
        "tipo": "alchemy", "preco": 210, "espacos": 0.5, "execucao": "action",
        "rolls": [("Cura", "dano", "4d6", "curapv")], "source": "Coração de Rubi (JdA), Aventura 4, p. 69",
        "desc": "<p>Tônico analgésico avançado do Colégio Real de Medicina de Salistick. Ingerir exige ação padrão e <strong>recupera 4d6 PV</strong>. CD para fabricar +5.</p><p><em>Preparado alquímico • Preço T$ 210 • 0,5 espaço.</em></p>",
        "effects": [],
    },
    {
        "name": "Lançador Alquímico",
        "folder": "consumiveis",
        "img": f"{MOD_IMG}/icons/cons-lancador-alquimico.webp",
        "tipo": "equipamento_adv", "preco": 600, "espacos": 2, "execucao": "action",
        "rolls": [], "source": "Coração de Rubi (JdA), Aventura 4, p. 69",
        "desc": (
            "<p>Equipamento de aventura de Salistick: um cano grosso com empunhadura e gatilho que exige as <strong>duas mãos</strong>.</p>"
            "<p>Pode ser carregado com um preparado alquímico ou poção como ação padrão, permitindo arremessar o item em <strong>alcance médio</strong> e aumentando em <strong>+2 a CD</strong> para resistir ao efeito do item arremessado.</p>"
            "<p><em>Equipamento de aventura • Preço T$ 600 • 2 espaços.</em></p>"
        ),
        "effects": [
            fx_onuse("Lançador Alquímico (+2 CD)", f"{MOD_IMG}/icons/cons-lancador-alquimico.webp",
                     [("cd", 2, 2)], custo="", flags_extra={"consumable": True}),
        ],
    },
    {
        "name": "Pomada Protetora",
        "folder": "consumiveis",
        "img": f"{MOD_IMG}/icons/cons-pomada-protetora.webp",
        "tipo": "alchemy", "preco": 750, "espacos": 0.5, "execucao": "full",
        "rolls": [], "source": "Coração de Rubi (JdA), Aventura 4, p. 69",
        "desc": "<p>Pasta espessa e cinzenta de Salistick que endurece a pele como pedra. Espalhar exige <strong>ação completa</strong> e fornece <strong>redução de dano 5 por uma cena</strong>. CD para fabricar +10.</p><p><em>Preparado alquímico • Preço T$ 750 • 0,5 espaço.</em></p>",
        "effects": [
            fx_scene("Pomada Protetora (RD 5)", f"{MOD_IMG}/icons/cons-pomada-protetora.webp",
                     [("system.tracos.resistencias.dano.bonus", 2, 5)], transfer=False, disabled=False),
        ],
    },
    {
        "name": "Tônico Revigorante",
        "folder": "consumiveis",
        "img": f"{MOD_IMG}/icons/cons-tonico-revigorante.webp",
        "tipo": "alchemy", "preco": 60, "espacos": 0.5, "execucao": "action",
        "rolls": [], "source": "Coração de Rubi (JdA), Aventura 4, p. 69",
        "desc": "<p>Bebida amarga de Salistick que, ao ser ingerida (ação padrão), <strong>remove uma condição de fadiga</strong>.</p><p><em>Preparado alquímico • Preço T$ 60 • 0,5 espaço.</em></p>",
        "effects": [],
    },
    {
        "name": "Licor de Tinta de Kraken",
        "folder": "consumiveis",
        "img": f"{MOD_IMG}/icons/cons-licor-kraken.webp",
        "tipo": "potion", "preco": 0, "espacos": 0.5, "execucao": "action",
        "rolls": [("Sorte do Licor (1d6)", "dano", "1d6", "essencia")], "source": "Coração de Rubi (JdA), Aventura 3, p. 55",
        "desc": (
            "<p>Servido na entrada do Leilão das Sombras em Bac Arat. Quem beber rola <strong>1d6</strong>:</p>"
            "<ul>"
            "<li><strong>1–2:</strong> Inebriado (–2 em testes de Destreza e Sabedoria) até o fim do dia.</li>"
            "<li><strong>3:</strong> Nenhum efeito.</li>"
            "<li><strong>4–5:</strong> +2 em um atributo à escolha até o fim do dia.</li>"
            "<li><strong>6:</strong> +2 em um atributo à escolha + 2d10 PV e 1d10 PM temporários.</li>"
            "</ul>"
        ),
        "effects": [],
    },
    {
        "name": "Granada de Sopro das Uivantes (8d8)",
        "folder": "consumiveis",
        "img": f"{MOD_IMG}/icons/cons-granada-uivantes.webp",
        "tipo": "potion", "preco": 1500, "espacos": 0.5, "execucao": "action",
        "rolls": [("Sopro das Uivantes", "dano", "8d8", "frio")], "source": "Coração de Rubi (JdA), Aventura 4, p. 79",
        "desc": "<p>Poção-granada arremessável que libera a magia <em>Sopro das Uivantes</em> aprimorada, causando <strong>8d8 pontos de dano de frio</strong> na área.</p>",
        "effects": [],
    },
    {
        "name": "Granada de Dissipar Magia",
        "folder": "consumiveis",
        "img": f"{MOD_IMG}/icons/cons-granada-dissipar.webp",
        "tipo": "potion", "preco": 900, "espacos": 0.5, "execucao": "action",
        "rolls": [], "source": "Coração de Rubi (JdA), Aventura 4, p. 79",
        "desc": "<p>Poção-granada arremessável (equipamento de Aaron Sauer) que dispara <em>Dissipar Magia</em> no ponto de impacto.</p>",
        "effects": [],
    },
    {
        "name": "Bomba Alquímica de Yuvalin (Ezequias)",
        "folder": "consumiveis",
        "img": f"{MOD_IMG}/icons/cons-bomba-yuvalin.webp",
        "tipo": "alchemy", "preco": 0, "espacos": 1, "execucao": "full",
        "rolls": [("Explosão", "dano", "12d6", "impacto")], "source": "Coração de Rubi (JdA), Aventura 5, p. 98–99",
        "desc": (
            "<p>Explosivo alquímico com temporizador fabricado por Ezequias Heldret para destruir a estrutura interna do portal do Reator de Tormenta.</p>"
            "<p>Plantar e armar exige ação completa + Ladinagem ou Ofício (CD 25). Falha por 5+ detona imediatamente causando <strong>12d6 pontos de dano de impacto</strong> em alcance curto. Explode 2 rodadas após armada.</p>"
        ),
        "effects": [],
    },
    {
        "name": "Seiva Rubra",
        "folder": "consumiveis",
        "img": f"{MOD_IMG}/icons/cons-seiva-rubra.webp",
        "tipo": "potion", "preco": 0, "espacos": 0.5, "execucao": "action",
        "rolls": [("Recuperar PM", "dano", "3d8", "curapm")], "source": "Coração de Rubi (JdA), Aventura 6, p. 114",
        "desc": (
            "<p>Frasco de líquido viscoso de gosto metálico obtido por escambo no mercado de Ahar'kadhan.</p>"
            "<p>Beber o líquido <strong>recupera 3d8 PM</strong>, mas o usuário fica <strong>confuso</strong> até o fim de seu próximo turno.</p>"
        ),
        "effects": [],
    },
    {
        "name": "Sementes Carmesim",
        "folder": "consumiveis",
        "img": f"{MOD_IMG}/icons/cons-sementes-carmesim.webp",
        "tipo": "food", "preco": 0, "espacos": 0.5, "execucao": "action",
        "rolls": [("Cura", "dano", "10d10+10", "curapv")], "source": "Coração de Rubi (JdA), Aventura 6, p. 114",
        "desc": (
            "<p>Baga retorcida de odor ocre encontrada no mercado de Ahar'kadhan — um superalimento aberrante.</p>"
            "<p>Consumir <strong>cura 10d10+10 PV</strong> e remove uma condição negativa entre <em>enjoado, envenenado, exausto, fatigado ou fraco</em>. "
            "Causa choque no organismo, deixando o personagem <strong>debilitado</strong> até o fim de seu próximo turno.</p>"
        ),
        "effects": [],
    },
]

# ==================== 5. TESOUROS E ITENS DE HISTÓRIA (9) ====================
TESOUROS = [
    ("Tabuletas Anãs de Aço-Rubi", "tes-tabuletas-aco-rubi", 0, 2, "Coração de Rubi (JdA), Aventura 2, p. 35",
     "<p>Tabuletas de pedra com runas anãs e diagramas de armaduras e armas de aço-rubi (ler exige ser anão ou Conhecimento CD 15). Um inventor pode usar essas informações para reduzir custos/tempo ao trabalhar aço-rubi.</p>"),
    ("Círculo Chave de Tallaka (Terço)", "tes-circulo-tallaka", 0, 0.5, "Coração de Rubi (JdA), Aventura 2, p. 35–39",
     "<p>Um dos três fragmentos mágicos de um disco metálico anão. Quando os três terços são unidos, abrem o cofre secreto de Tallaka no quarto andar da câmara anã.</p>"),
    ("Documentos de Estudos de Trolls", "tes-estudos-trolls", 0, 0.5, "Coração de Rubi (JdA), Aventura 2, p. 38",
     "<p>Anotações de laboratório de Tallaka sobre infusão de aço-rubi em trolls e criaturas vivas, revelando o processo que gerou o Troll Rubi e a Abominação Rubi.</p>"),
    ("Flechas de Aço-Rubi (×10)", "tes-flecha-aco-rubi", 1500, 1, "Coração de Rubi (JdA), Aventura 2, p. 41",
     "<p>Pacote com 10 flechas com ponta de aço-rubi puro encontradas no cofre de Tallaka. Ignoram redução de dano e imunidade a críticos de criaturas da Tormenta.</p>"),
    ("Apito de Nuvem de Raisenzan", "tes-apito-raisenzan", 0, 0.5, "Coração de Rubi (JdA), Aventura 4, p. 68",
     "<p>Apito metálico exótico entregue pelo dragão celestial Raisenzan. Quando soprado ao ar livre, invoca uma nuvem voadora (4,5m×4,5m) que transporta o grupo até um destino solicitado ou de volta ao Templo Ozora em Vectora.</p>"),
    ("Tiara de Beluhga", "tes-tiara-beluhga", 0, 0.5, "Coração de Rubi (JdA), Aventura 4, p. 73",
     "<p>Tiara branca e perpetuamente fria ao toque que pertenceu à Dragoa-Rainha Beluhga. Entregue por Raisenzan para servir como tributo digno no Dia do Tributo em Sckharshantallas.</p>"),
    ("Engrenagem de Yuvalin (Matéria-Prima)", "tes-engrenagem-yuvalin", 1000, 1, "Coração de Rubi (JdA), Aventura 5, p. 101–103",
     "<p>Engrenagem de precisão extraída dos destroços dos Três Espectros Invisíveis (CD 30 para extrair). Cada engrenagem conta como <strong>T$ 1.000 em matéria-prima</strong> para fabricar engenhocas.</p>"),
    ("Caderno de Anotações de Ezequias", "tes-caderno-ezequias", 0, 1, "Coração de Rubi (JdA), Aventura 5, p. 95",
     "<p>Caderno codificado em linguagem telepática lefeu transcrita por Ezequias Heldret. Contém os diagramas e as 6 fraquezas estruturais do colosso ARQUEMIS-B (Perigo Complexo: <em>O Código Lefeu</em>).</p>"),
    ("Essência Cardeal", "tes-essencia-cardeal", 0, 0.5, "Coração de Rubi (JdA), Aventura 6, p. 113–120",
     "<p>Joia cristalina pulsante obtida ao derrotar um dos Quatro Cardeais de Aharadak (Devoção, Dominação, Evolução ou Assimilação).</p>"
     "<p><strong>Proteção:</strong> Qualquer criatura portando uma Essência Cardeal é <strong>imune aos efeitos da Área de Tormenta e do Coração da Tormenta</strong> no Santuário. Necessária para abrir a porta do Santuário e energizar os Pilares no Ritual da Essência.</p>"),
]

# ==================== 6. PODERES E PARCEIROS (10) ====================
PODERES_PARCEIROS = [
    {
        "name": "Mahou-Jutsu",
        "folder": "poderes",
        "img": f"{MOD_IMG}/icons/poder-mahou-jutsu.webp",
        "tipo": "combate", "execucao": "passive", "custo": 0,
        "source": "Coração de Rubi (JdA), Aventura 4, p. 82",
        "desc": (
            "<p><strong>Poder de Combate.</strong> Ensinado por Masaru Yuudai no Templo Ozora.</p>"
            "<p>Você soma sua <strong>Força ou Sabedoria</strong> (à sua escolha) nos seus <strong>Pontos de Mana</strong>. "
            "Quando aprimora uma magia de toque para lançá-la com um ataque desarmado, recebe <strong>+2 no teste de ataque</strong>.</p>"
            "<p><strong>Pré-requisitos:</strong> Briga ou Estilo Desarmado, lançar magias arcanas.</p>"
        ),
        "effects": [
            fx_passive("Mahou-Jutsu (+Força nos PM)", f"{MOD_IMG}/icons/poder-mahou-jutsu.webp",
                       [("system.attributes.pm.bonus", 2, "@for")], transfer=True, disabled=False),
            fx_passive("Mahou-Jutsu (+Sabedoria nos PM — alternativa)", f"{MOD_IMG}/icons/poder-mahou-jutsu.webp",
                       [("system.attributes.pm.bonus", 2, "@sab")], transfer=True, disabled=True),
            fx_onuse("Mahou-Jutsu (+2 Ataque Desarmado com Magia de Toque)", f"{MOD_IMG}/icons/poder-mahou-jutsu.webp",
                     [("ataque", 2, 2)], custo="", flags_extra={"attack": True}),
        ],
    },
    {
        "name": 'Parceiro: "K" (Veterano)',
        "folder": "poderes",
        "img": f"{MOD_IMG}/tokens/k-golem.webp",
        "tipo": "ability", "execucao": "passive", "custo": 0,
        "source": "Coração de Rubi (JdA), Aventura 2, p. 44",
        "desc": (
            "<p><strong>Parceiro Especial (Veterano).</strong> O golem livre criado por Tallaka protege e aconselha o personagem.</p>"
            "<ul>"
            "<li>Recebe <strong>+2 na Defesa</strong>.</li>"
            "<li>Uma vez por cena, pode <strong>rolar novamente um teste de perícia</strong> recém-realizado.</li>"
            "<li>Na oficina em Yuvalin, oferece <strong>30% de desconto em melhorias</strong> de armas e armaduras.</li>"
            "</ul>"
        ),
        "effects": [
            fx_passive('Parceiro "K" (+2 Defesa)', f"{MOD_IMG}/tokens/k-golem.webp",
                       [("system.attributes.defesa.bonus", 2, 2)], transfer=True, disabled=False),
        ],
    },
    {
        "name": "Parceiro: Lonien (Veterana)",
        "folder": "poderes",
        "img": f"{MOD_IMG}/tokens/lonien.webp",
        "tipo": "ability", "execucao": "passive", "custo": 0,
        "source": "Coração de Rubi (JdA), Aventura 2, p. 44",
        "desc": (
            "<p><strong>Parceira Especial (Veterana).</strong> Prodígio em alquimia e cura de Yuvalin.</p>"
            "<ul>"
            "<li>Recebe <strong>+2 em testes de resistência</strong> (Fortitude, Reflexos e Vontade).</li>"
            "<li>Uma vez por cena, se for reduzido a 0 PV ou menos, <strong>cura 4d8+4 PV</strong> imediatamente.</li>"
            "<li>Em sua loja em Yuvalin, oferece <strong>30% de desconto em poções e itens alquímicos</strong>.</li>"
            "</ul>"
        ),
        "effects": [
            fx_passive("Parceira Lonien (+2 Resistências)", f"{MOD_IMG}/tokens/lonien.webp",
                       [("system.pericias.fort.bonus", 2, 2), ("system.pericias.refl.bonus", 2, 2), ("system.pericias.vont.bonus", 2, 2)],
                       transfer=True, disabled=False),
        ],
    },
    {
        "name": "Parceiro: Masaru Yuudai (Iniciante / Veterano / Mestre)",
        "folder": "poderes",
        "img": f"{MOD_IMG}/tokens/masaru-yuudai.webp",
        "tipo": "ability", "execucao": "passive", "custo": 0,
        "source": "Coração de Rubi (JdA), Aventura 4, p. 67",
        "desc": (
            "<p><strong>Parceiro Especial Progressivo (Cumulativo).</strong> Mestre de mahou-jutsu do Templo Ozora.</p>"
            "<ul>"
            "<li><strong>Iniciante:</strong> +2 em testes de ataque corpo a corpo.</li>"
            "<li><strong>Veterano:</strong> Uma vez por rodada, causa <strong>+3d6 de eletricidade, fogo ou frio</strong> num alvo atingido por ataque corpo a corpo.</li>"
            "<li><strong>Mestre (1/cena, ação livre):</strong> <em>Forma Espiritual</em> (invisível, incorpóreo e voo 1d6 rodadas), "
            "<em>Integridade Corporal</em> (cura 6d8 PV), <em>Mente Ausente</em> (imune a confusão e +2 ataque e Vontade pela cena) ou "
            "<em>Toque Paralisante</em> (Fort CD Sab ou paralisado 1d4 rodadas).</li>"
            "</ul>"
        ),
        "effects": [
            fx_onuse("Masaru Iniciante (+2 Ataque Corpo a Corpo)", f"{MOD_IMG}/tokens/masaru-yuudai.webp",
                     [("ataque", 2, 2)], custo="", flags_extra={"attack": True}, disabled=False),
            fx_onuse("Masaru Veterano (+3d6 Elemental)", f"{MOD_IMG}/tokens/masaru-yuudai.webp",
                     [("dano", 2, "3d6")], custo="", flags_extra={"attack": True}, disabled=True),
        ],
    },
    {
        "name": "Parceiro: Penellope (Guardiã Veterana)",
        "folder": "poderes",
        "img": f"{MOD_IMG}/tokens/penellope.webp",
        "tipo": "ability", "execucao": "passive", "custo": 0,
        "source": "Coração de Rubi (JdA), Aventura 5, p. 94",
        "desc": "<p><strong>Parceira Guardiã Veterana</strong> libertada na Fundição Central de Yuvalin. Fornece <strong>+3 na Defesa</strong>.</p>",
        "effects": [
            fx_passive("Penellope (+3 Defesa)", f"{MOD_IMG}/tokens/penellope.webp",
                       [("system.attributes.defesa.bonus", 2, 3)], transfer=True, disabled=False),
        ],
    },
    {
        "name": "Parceiro: Goro Okazaki (Combatente Veterano)",
        "folder": "poderes",
        "img": f"{MOD_IMG}/tokens/goro-okazaki.webp",
        "tipo": "ability", "execucao": "passive", "custo": 0,
        "source": "Coração de Rubi (JdA), Aventura 5, p. 94",
        "desc": "<p><strong>Parceiro Combatente Veterano</strong> libertado na Fundição Central de Yuvalin. Fornece <strong>+2 em testes de ataque</strong>.</p>",
        "effects": [
            fx_onuse("Goro Okazaki (+2 Ataque)", f"{MOD_IMG}/tokens/goro-okazaki.webp",
                     [("ataque", 2, 2)], custo="", flags_extra={"attack": True}, disabled=False),
        ],
    },
    {
        "name": "Parceiro: Artemis (Médica Veterana)",
        "folder": "poderes",
        "img": f"{MOD_IMG}/tokens/artemis.webp",
        "tipo": "ability", "execucao": "passive", "custo": 0,
        "source": "Coração de Rubi (JdA), Aventura 5, p. 94",
        "desc": "<p><strong>Parceira Médica Veterana</strong> libertada na Fundição Central de Yuvalin. Fornece cura de <strong>3d8+3 PV</strong> (ou remove condição) por 3 PM.</p>",
        "effects": [],
    },
    {
        "name": "Parceiro: Galix (Destruidor Veterano)",
        "folder": "poderes",
        "img": f"{MOD_IMG}/tokens/galix.webp",
        "tipo": "ability", "execucao": "passive", "custo": 0,
        "source": "Coração de Rubi (JdA), Aventura 5, p. 94",
        "desc": "<p><strong>Parceiro Destruidor Veterano</strong> libertado na Fundição Central de Yuvalin. Por 2 PM, causa <strong>4d6 pontos de dano</strong> em um alvo em alcance médio.</p>",
        "effects": [],
    },
    {
        "name": "Parceiro: O Mariposa (Destruidor Mestre)",
        "folder": "poderes",
        "img": f"{MOD_IMG}/tokens/mariposa-aliado.webp",
        "tipo": "ability", "execucao": "passive", "custo": 0,
        "source": "Coração de Rubi (JdA), Aventura 5, p. 88",
        "desc": "<p><strong>Aliado Destruidor Mestre.</strong> O navio voador de ébano da Capitã Lislah Céu Negro apoia os heróis nos combates aéreos contra os Três Espectros Invisíveis (disparos de canhão de <strong>6d6 de dano</strong>).</p>",
        "effects": [],
    },
    {
        "name": "Parceiro: Reynard, o Arquimago",
        "folder": "poderes",
        "img": f"{MOD_IMG}/tokens/reynard-arquimago.webp",
        "tipo": "ability", "execucao": "passive", "custo": 0,
        "source": "Coração de Rubi (JdA), Aventura 6, p. 108",
        "desc": (
            "<p><strong>Parceiro Lendário</strong> na expedição final à Área de Tormenta de Zakharov:</p>"
            "<ul>"
            "<li><strong>+5 em Misticismo e Vontade</strong>.</li>"
            "<li><strong>+20 PM</strong> e a capacidade de lançar <em>Globo de Invulnerabilidade</em> e <em>Relâmpago Flamejante de Reynard</em>.</li>"
            "<li><strong>Salvaguarda:</strong> Se o grupo for derrotado, Reynard lança <em>Desejo</em> para teletransportar todos de volta a Yuvalin em segurança (abandonando a missão).</li>"
            "</ul>"
        ),
        "effects": [
            fx_passive("Reynard (+5 Misticismo, +5 Vontade, +20 PM)", f"{MOD_IMG}/tokens/reynard-arquimago.webp",
                       [("system.pericias.mist.bonus", 2, 5), ("system.pericias.vont.bonus", 2, 5), ("system.attributes.pm.bonus", 2, 20)],
                       transfer=True, disabled=False),
        ],
    },
]

# ==================== 7. PROPRIEDADES ESPECÍFICAS DAS ARMAS DE RHOND (28 PODERES — 2 POR CLASSE) ====================
# (classe_slug, classe_nome, prop_nome, desc, effects_list)
RHOND_PROPS = [
    ("arcanista", "Arcanista", "Aniquilação",
     "Enquanto empunha sua Arma de Rhond, suas magias <strong>ignoram as imunidades dos lefeu</strong>.", []),
    ("arcanista", "Arcanista", "Devastação",
     "Enquanto empunha sua Arma de Rhond, suas magias que causam dano recebem um dos benefícios do poder <em>Magia Ampliada</em> <strong>gratuitamente</strong>.", []),
    ("barbaro", "Bárbaro", "Poder Gigante",
     "Enquanto estiver em Fúria empunhando sua Arma de Rhond, o <strong>dano da arma aumenta em um passo</strong>.",
     [fx_onuse("Poder Gigante (+1 Passo em Fúria)", f"{MOD_IMG}/icons/poder-rhond-barbaro.webp", [("dano", 2, "1d0")], custo="", flags_extra={"attack": True})]),
    ("barbaro", "Bárbaro", "Poder Esmagador",
     "Enquanto estiver em Fúria empunhando sua Arma de Rhond, você aplica o <strong>dobro de sua Força</strong> no dano corpo a corpo com essa arma.",
     [fx_onuse("Poder Esmagador (+Força no Dano em Fúria)", f"{MOD_IMG}/icons/poder-rhond-barbaro.webp", [("dano", 2, "@for")], custo="", flags_extra={"attack": True})]),
    ("bardo", "Bardo", "Compasso",
     "Enquanto empunha sua Arma de Rhond, habilidades e magias de bardo <strong>não sofrem aumento de custo</strong> por estar em uma área de Tormenta.", []),
    ("bardo", "Bardo", "Fortíssimo",
     "Enquanto empunha sua Arma de Rhond, criaturas sob efeito de sua <em>Inspiração</em> <strong>ignoram as imunidades dos lefeu</strong>.", []),
    ("bucaneiro", "Bucaneiro", "Zombaria",
     "Enquanto empunha sua Arma de Rhond, quando usa <em>Panache</em> contra um lefeu ou criatura da Tormenta, você recupera <strong>3 PM em vez de 1</strong>.", []),
    ("bucaneiro", "Bucaneiro", "Astúcia",
     "Enquanto empunha sua Arma de Rhond, <strong>dobra seu bônus de Esquiva Sagaz</strong> contra lefeu e criaturas da Tormenta.", []),
    ("cacador", "Caçador", "Abater",
     "Enquanto empunha sua Arma de Rhond, o dano de <em>Marca da Presa</em> <strong>aumenta em um dado do mesmo tipo</strong>.", []),
    ("cacador", "Caçador", "Predador Rubro",
     "Enquanto empunha sua Arma de Rhond, você recebe os bônus de <em>Explorador</em> dentro da área de Tormenta. Se já tiver esse bônus, ele <strong>aumenta em +2</strong>.", []),
    ("cavaleiro", "Cavaleiro", "Honra Artoniana",
     "Enquanto empunha sua Arma de Rhond, quando usa <em>Duelo</em> contra um lefeu ou criatura da Tormenta, seu bônus <strong>aumenta em +2</strong>.",
     [fx_onuse("Honra Artoniana (+2 Duelo vs Tormenta)", f"{MOD_IMG}/icons/poder-rhond-cavaleiro.webp", [("ataque", 2, 2), ("dano", 2, 2)], custo="", flags_extra={"attack": True})]),
    ("cavaleiro", "Cavaleiro", "Indômito",
     "Enquanto empunha sua Arma de Rhond, você pode assumir <em>Posturas</em> como <strong>ação livre</strong> e elas não sofrem aumento de custo em áreas de Tormenta.", []),
    ("clerigo", "Clérigo", "Ira Divina",
     "Enquanto empunha sua Arma de Rhond, suas magias <strong>ignoram as imunidades dos lefeu</strong>.", []),
    ("clerigo", "Clérigo", "Arma Eclesiástica",
     "Enquanto empunha sua Arma de Rhond, o custo de suas magias divinas diminui em <strong>–1 PM</strong> (cumulativo com Símbolo Sagrado Energizado e Símbolo Abençoado).",
     [fx_onuse("Arma Eclesiástica (–1 PM Magias Divinas)", f"{MOD_IMG}/icons/poder-rhond-clerigo.webp", [], custo="-1", flags_extra={"spell": True})]),
    ("druida", "Druida", "Garras Rubras",
     "Enquanto empunha sua Arma de Rhond, as <strong>modificações e encantos da arma passam para suas armas naturais</strong> na Forma Selvagem.", []),
    ("druida", "Druida", "Elementos Alienígenas",
     "Enquanto empunha sua Arma de Rhond, seus ataques e magias <strong>ignoram as imunidades dos lefeu</strong>.", []),
    ("guerreiro", "Guerreiro", "Ataque Superior",
     "Enquanto empunha sua Arma de Rhond, quando usa <em>Ataque Especial</em> contra um lefeu ou criatura da Tormenta, seu bônus <strong>aumenta em +4</strong>.",
     [fx_onuse("Ataque Superior (+4 Ataque Especial vs Tormenta)", f"{MOD_IMG}/icons/poder-rhond-guerreiro.webp", [("ataque", 2, 4)], custo="", flags_extra={"attack": True})]),
    ("guerreiro", "Guerreiro", "Ataque Veloz",
     "Enquanto empunha sua Arma de Rhond, você pode usar <em>Ataque Extra</em> <strong>até duas vezes por rodada</strong>.", []),
    ("inventor", "Inventor", "Ferramenta de Precisão",
     "Enquanto empunha sua Arma de Rhond, ao atacar lefeu ou criatura da Tormenta você recebe o benefício de <em>Encontrar Fraqueza</em>.", []),
    ("inventor", "Inventor", "Participação na Construção",
     "Sua Arma de Rhond é considerada <strong>feita por você mesmo</strong> para efeitos de poderes de inventor e seu <strong>dano aumenta em um passo</strong>.", []),
    ("ladino", "Ladino", "Ponto Cego",
     "Enquanto empunha sua Arma de Rhond, você consegue <strong>flanquear lefeu e criaturas da Tormenta</strong> e seus Ataques Furtivos afetam esses inimigos.", []),
    ("ladino", "Ladino", "Chacina",
     "Enquanto empunha sua Arma de Rhond, seus <em>Ataques Furtivos</em> têm seus <strong>dados de dano aumentados em uma categoria</strong> (de d6 para d8).", []),
    ("lutador", "Lutador", "Pancada",
     "Sua Arma de Rhond causa dano igual ao seu ataque desarmado (pela habilidade <em>Briga</em>), com <strong>um dado adicional do mesmo tipo</strong>, e permite usar habilidades de ataque desarmado.", []),
    ("lutador", "Lutador", "Rajada",
     "Enquanto empunha sua Arma de Rhond, você pode usar <em>Ataque Relâmpago</em> <strong>até duas vezes por ação agredir</strong>.", []),
    ("nobre", "Nobre", "Arauto",
     "Enquanto empunha sua Arma de Rhond, o bônus de <em>Gritar Ordens</em> <strong>aumenta em +2</strong> e essa habilidade não sofre aumento de custo em áreas de Tormenta.", []),
    ("nobre", "Nobre", "Soberania",
     "Enquanto empunha sua Arma de Rhond, se usar <em>Orgulho</em> para atacar um lefeu ou criatura da Tormenta, também aplica o bônus da habilidade na <strong>rolagem de dano</strong>.", []),
    ("paladino", "Paladino", "Punição Divina",
     "Enquanto empunha sua Arma de Rhond, seu <em>Golpe Divino</em> contra lefeu e criaturas da Tormenta causa <strong>2 dados de dano adicionais do mesmo tipo</strong>.",
     [fx_onuse("Punição Divina (+2d8 Golpe Divino vs Tormenta)", f"{MOD_IMG}/icons/poder-rhond-paladino.webp", [("dano", 2, "2d8")], custo="", flags_extra={"attack": True})]),
    ("paladino", "Paladino", "Juízo Final",
     "Enquanto empunha sua Arma de Rhond, o bônus de sua <em>Aura Sagrada</em> é <strong>dobrado</strong>. Se tiver <em>Aura Ardente</em>, ela afeta lefeu e ignora suas imunidades e redução de dano.", []),
]
