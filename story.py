"""
story.py - Sistema de Narrativa do Eldoria
Gerencia a história, eventos, escolhas e finais do jogo.
"""

import random
import time
from typing import Dict, List, Tuple, Optional

from colorama import Fore, Back, Style, init

from player import Player
from enemies import (
    criar_goblin, criar_orc, criar_orc_capitão, criar_dragao,
    criar_guardiao_lumen, criar_adepto_noctra, criar_sombra_vazia,
    criar_bruxa_floresta, inimigo_aleatorio
)
from combat import iniciar_combate, linha_separadora, pausar
from inventory import Item, ITEM_DATABASE
from save_system import salvar_jogo, exibir_slots_save

init(autoreset=True)


# ─────────────────────────────────────────
#  Helpers de Narrativa
# ─────────────────────────────────────────

def narrar(texto: str, cor: str = Fore.WHITE, delay: float = 0.03):
    """Exibe texto narrativo com efeito de digitação."""
    import sys
    texto_colorido = cor + texto + Style.RESET_ALL
    for char in texto_colorido:
        sys.stdout.write(char)
        sys.stdout.flush()
        time.sleep(delay)
    print()


def titulo_capitulo(numero: int, titulo: str):
    """Exibe cabeçalho de capítulo estilizado."""
    print(f"\n{linha_separadora('═', cor=Fore.MAGENTA)}")
    print(f"{Fore.MAGENTA}{'  📖  CAPÍTULO ' + str(numero) + '  ':^55}{Style.RESET_ALL}")
    print(f"{Fore.YELLOW}{('  ' + titulo):^55}{Style.RESET_ALL}")
    print(f"{linha_separadora('═', cor=Fore.MAGENTA)}\n")
    pausar(1.0)


def caixa_escolha(opcoes: List[Tuple[str, str]]) -> int:
    """
    Exibe caixa de escolha e retorna o índice da opção escolhida.
    opcoes: lista de (texto, consequência_resumida)
    """
    print(f"\n  {Fore.YELLOW}⚖️  Escolha seu caminho:{Style.RESET_ALL}")
    for i, (texto, consequencia) in enumerate(opcoes, 1):
        print(
            f"\n  {Fore.WHITE}[{i}]{Style.RESET_ALL} {Fore.CYAN}{texto}{Style.RESET_ALL}"
            f"\n      {Fore.WHITE}↳ {consequencia}{Style.RESET_ALL}"
        )

    while True:
        try:
            escolha = int(input(f"\n  {Fore.CYAN}> Sua escolha: {Style.RESET_ALL}"))
            if 1 <= escolha <= len(opcoes):
                return escolha
        except ValueError:
            pass
        print(f"  {Fore.RED}❌ Digite um número entre 1 e {len(opcoes)}.{Style.RESET_ALL}")


def evento_aleatorio_exploracao(player: Player, zona: str = "floresta") -> bool:
    """
    Dispara um evento aleatório durante exploração.
    Retorna False se o jogador morreu.
    """
    tipo = random.choices(
        ["batalha", "tesouro", "evento_karma", "descanso"],
        weights=[50, 20, 20, 10],
        k=1
    )[0]

    if tipo == "batalha":
        inimigo = inimigo_aleatorio(zona, player.nivel)
        resultado = iniciar_combate(player, inimigo)
        if resultado == "derrota":
            return False

    elif tipo == "tesouro":
        _evento_tesouro(player)

    elif tipo == "evento_karma":
        _evento_karma_aleatorio(player)

    elif tipo == "descanso":
        _evento_descanso(player)

    return True


def _evento_tesouro(player: Player):
    """Encontrou um baú ou item aleatório."""
    print(f"\n  {Fore.YELLOW}✨ Você encontrou algo brilhando no chão!{Style.RESET_ALL}")
    pausar(0.5)

    itens_possiveis = ["Poção de Vida", "Poção de Mana", "Elixir do Vazio"]
    pesos = [50, 35, 15]
    nome_item = random.choices(itens_possiveis, weights=pesos, k=1)[0]

    dados = ITEM_DATABASE[nome_item].copy()
    item = Item(**dados)

    if player.inventario.adicionar(item):
        print(f"  {Fore.GREEN}🎁 Você obteve: {item.emoji} {item.nome}!{Style.RESET_ALL}")
    else:
        print(f"  {Fore.YELLOW}⚠️  Inventário cheio! Item perdido.{Style.RESET_ALL}")
    pausar(0.8)


def _evento_karma_aleatorio(player: Player):
    """Evento moral aleatório durante exploração."""
    eventos = [
        {
            "texto": "Um viajante ferido implora por ajuda na estrada.",
            "opcoes": [
                ("Ajudar o viajante", "+10 Karma — O viajante abençoa sua jornada."),
                ("Ignorar e seguir", "-5 Karma — Você sente o peso do abandono."),
            ],
            "karma": [10, -5],
            "resultados": [
                "Você estanca o ferimento do viajante. Ele agradece com lágrimas nos olhos.",
                "Você passa por ele. A culpa pesa como pedra.",
            ],
        },
        {
            "texto": "Você encontra soldados maltratando um aldeão inocente.",
            "opcoes": [
                ("Defender o aldeão", "+15 Karma — Enfrente os soldados."),
                ("Subornar os soldados", "-5 Karma — Resolução fácil mas desonrosa."),
                ("Observar e seguir", "-10 Karma — Omissão é conivência."),
            ],
            "karma": [15, -5, -10],
            "resultados": [
                "Você enfrenta os soldados. O aldeão foge e você ganha respeito.",
                "Os soldados aceitam as moedas e partem. Desonroso, mas eficaz.",
                "Você assiste impotente. A visão o assombrará.",
            ],
        },
        {
            "texto": "Uma criança oferece sua última moeda em troca de proteção.",
            "opcoes": [
                ("Recusar e proteger gratuitamente", "+20 Karma"),
                ("Aceitar a moeda e proteger", "0 Karma — Trato honesto."),
                ("Pegar tudo e seguir", "-20 Karma — Roubar de uma criança."),
            ],
            "karma": [20, 0, -20],
            "resultados": [
                "Você devolve a moeda com um sorriso. A criança te chama de herói.",
                "Um trato é um trato. Você cumpre sua palavra.",
                "Você rouba a criança. Um ato que manchará sua alma.",
            ],
        },
    ]

    evento = random.choice(eventos)
    print(f"\n  {Fore.CYAN}🌍 {evento['texto']}{Style.RESET_ALL}")

    escolha = caixa_escolha(
        list(zip(
            [o[0] for o in evento["opcoes"]],
            [o[1] for o in evento["opcoes"]]
        ))
    )

    idx = escolha - 1
    delta_karma = evento["karma"][idx]
    resultado = evento["resultados"][idx]

    narrar(f"\n  {resultado}", Fore.WHITE)
    player.alterar_karma(delta_karma)

    karma_txt = (
        f"{Fore.GREEN}+{delta_karma} Karma" if delta_karma > 0
        else f"{Fore.RED}{delta_karma} Karma" if delta_karma < 0
        else f"{Fore.WHITE}Karma inalterado"
    )
    print(f"  {karma_txt}{Style.RESET_ALL}")
    pausar(1.0)


def _evento_descanso(player: Player):
    """O jogador encontra um local seguro para descansar."""
    print(f"\n  {Fore.GREEN}🏕️  Você encontra um local tranquilo para descansar.{Style.RESET_ALL}")
    pausar(0.5)

    cura = int(player.hp_max * 0.25)
    mana = int(player.mana_max * 0.30)
    player.hp = min(player.hp_max, player.hp + cura)
    player.restaurar_mana(mana)

    print(
        f"  {Fore.GREEN}+{cura} HP{Style.RESET_ALL} restaurados | "
        f"{Fore.BLUE}+{mana} Mana{Style.RESET_ALL} recuperada."
    )
    pausar(0.8)


# ─────────────────────────────────────────
#  Capítulos da História
# ─────────────────────────────────────────

def capitulo_1_despertar(player: Player) -> int:
    """
    Capítulo 1: O Despertar do Fragmento.
    Introdução ao mundo e ao poder do jogador.
    Retorna o próximo capítulo.
    """
    titulo_capitulo(1, "O Despertar do Fragmento")

    narrar(
        "As florestas de Eldoria guardam segredos que deveriam permanecer enterrados.",
        Fore.WHITE, 0.03
    )
    pausar(0.3)
    narrar(
        "Você desperta em meio à floresta de Aeryndal, sem memórias de como chegou aqui.",
        Fore.WHITE, 0.03
    )
    pausar(0.3)
    narrar(
        "Em sua mão esquerda pulsa uma luz estranha — um fragmento de obsidiana ",
        Fore.WHITE, 0.03
    )
    narrar(
        "que parece respirar, sussurrando seu nome em uma língua que você nunca aprendeu.",
        Fore.WHITE, 0.03
    )
    pausar(0.5)
    narrar(
        "\n  Uma voz ressoa em sua mente:",
        Fore.MAGENTA, 0.04
    )
    narrar(
        '  "Portador... você foi escolhido. O Vazio Primordial desperta."',
        Fore.CYAN, 0.04
    )
    pausar(0.8)

    input(f"\n  {Fore.YELLOW}[ Pressione ENTER para continuar... ]{Style.RESET_ALL}")

    # Primeiro encontro — tutorial de combate
    print(f"\n  {Fore.RED}⚠️  Um galho estala. Alguém — ou algo — se aproxima...{Style.RESET_ALL}")
    pausar(0.8)

    goblin = criar_goblin()
    resultado = iniciar_combate(player, goblin)

    if resultado == "derrota":
        return -1  # Game Over

    pausar(0.5)
    narrar(
        "\n  Ofegante, você observa o inimigo caído. O Fragmento em sua mão brilha mais forte.",
        Fore.WHITE, 0.03
    )
    pausar(0.3)

    # Primeira escolha moral
    narrar(
        "\n  Nos bolsos do goblin, você encontra um mapa e uma nota:",
        Fore.WHITE, 0.03
    )
    narrar(
        '  "Encontre o Portador. A recompensa: 500 moedas de ouro."',
        Fore.YELLOW, 0.03
    )
    pausar(0.5)
    narrar(
        "\n  Ao longe, você vê uma aldeia — e também o brilho de chamas.",
        Fore.RED, 0.03
    )

    escolha = caixa_escolha([
        (
            "Ir direto à aldeia em chamas para ajudar os moradores",
            "+15 Karma — Herói da aldeia, mas você chama atenção."
        ),
        (
            "Seguir o mapa para descobrir quem quer te capturar",
            "-5 Karma — Interesse próprio, mas informação valiosa."
        ),
        (
            "Se esconder e observar antes de agir",
            "0 Karma — Prudência ou covardia?"
        ),
    ])

    if escolha == 1:
        player.alterar_karma(15)
        narrar(
            "\n  Você corre em direção às chamas. A aldeia de Millhaven está sendo atacada!",
            Fore.CYAN, 0.03
        )
        narrar(
            "  Você combate os invasores e salva dezenas de vidas.",
            Fore.GREEN, 0.03
        )
        narrar(
            '  O ancião da aldeia diz: "Os Clãs Selvagens nos atacaram... mas você nos salvou."',
            Fore.WHITE, 0.03
        )
        pausar(0.5)
        # Recompensa
        pocao = Item(**ITEM_DATABASE["Poção de Vida Grande"].copy())
        player.inventario.adicionar(pocao)
        print(f"  {Fore.GREEN}🎁 Obteve: Poção de Vida Grande!{Style.RESET_ALL}")

    elif escolha == 2:
        player.alterar_karma(-5)
        narrar(
            "\n  Você segue o mapa para a Taverna do Corvo Negro.",
            Fore.CYAN, 0.03
        )
        narrar(
            "  Lá, um homem encapuzado revela que a Ordem de Lumen colocou recompensa por sua cabeça.",
            Fore.WHITE, 0.03
        )
        narrar(
            '  Ele sussurra: "O Fragmento que você carrega pode destruir ou salvar Eldoria."',
            Fore.YELLOW, 0.03
        )
        pausar(0.5)
        pocao = Item(**ITEM_DATABASE["Poção de Mana"].copy())
        player.inventario.adicionar(pocao)
        print(f"  {Fore.GREEN}🎁 Obteve: Poção de Mana!{Style.RESET_ALL}")

    else:
        narrar(
            "\n  Você observa das sombras. A aldeia arde, mas você aprende os movimentos dos inimigos.",
            Fore.WHITE, 0.03
        )
        narrar(
            "  Quando tudo acalma, você se aproxima das ruínas e encontra um mapa mais detalhado.",
            Fore.WHITE, 0.03
        )

    pausar(1.0)
    return 2


def capitulo_2_tres_caminhos(player: Player) -> int:
    """
    Capítulo 2: A Escolha das Facções.
    O jogador descobre as três facções e deve escolher uma aliança.
    """
    titulo_capitulo(2, "As Três Facções")

    narrar(
        "Sua fama como Portador do Fragmento se espalhou por Eldoria.",
        Fore.WHITE, 0.03
    )
    narrar(
        "Três mensageiros chegam ao seu acampamento ao mesmo tempo.",
        Fore.WHITE, 0.03
    )
    pausar(0.5)

    narrar("\n  📜 Primeira mensagem — Ordem de Lumen:", Fore.YELLOW, 0.03)
    narrar(
        '  "Portador, venha ao Templo de Lumen. O Fragmento é perigoso. ',
        Fore.WHITE, 0.03
    )
    narrar(
        '   Nós podemos ajudá-lo a controlá-lo antes que o Vazio te consuma."',
        Fore.WHITE, 0.03
    )

    narrar("\n  📜 Segunda mensagem — Círculo de Noctra:", Fore.MAGENTA, 0.03)
    narrar(
        '  "Portador do Vazio, junte-se a nós. O Fragmento é poder.',
        Fore.WHITE, 0.03
    )
    narrar(
        '   Com Noctra ao seu lado, você pode dominar toda Eldoria."',
        Fore.WHITE, 0.03
    )

    narrar("\n  📜 Terceira mensagem — Clãs Selvagens:", Fore.GREEN, 0.03)
    narrar(
        '  "Irmão da natureza, o Fragmento pertence à terra.',
        Fore.WHITE, 0.03
    )
    narrar(
        '   Venha às florestas. Aprenda o equilíbrio antes que o Vazio te devore."',
        Fore.WHITE, 0.03
    )

    input(f"\n  {Fore.YELLOW}[ Pressione ENTER para continuar... ]{Style.RESET_ALL}")

    # Enquanto decide, um inimigo ataca
    narrar(
        "\n  Antes de responder, um orc salta das sombras!",
        Fore.RED, 0.03
    )
    pausar(0.5)
    orc = criar_orc()
    resultado = iniciar_combate(player, orc)
    if resultado == "derrota":
        return -1

    pausar(0.5)

    # Escolha de facção
    print(f"\n  {Fore.CYAN}Com qual facção você irá se alinhar?{Style.RESET_ALL}")
    escolha = caixa_escolha([
        (
            "🌟 Ordem de Lumen — Templo da Luz",
            "+20 Karma — Caminho da luz e justiça."
        ),
        (
            "🌑 Círculo de Noctra — Torre das Sombras",
            "-20 Karma — Caminho do poder e das sombras."
        ),
        (
            "🌿 Clãs Selvagens — Floresta Eterna",
            "0 Karma — Caminho do equilíbrio e natureza."
        ),
    ])

    if escolha == 1:
        player.alterar_karma(20)
        return _subcapitulo_lumen(player)
    elif escolha == 2:
        player.alterar_karma(-20)
        return _subcapitulo_noctra(player)
    else:
        return _subcapitulo_clans(player)


def _subcapitulo_lumen(player: Player) -> int:
    """Subcapítulo da Ordem de Lumen."""
    narrar(
        "\n  Você chega ao Templo de Lumen. Pilares de mármore tocam as nuvens.",
        Fore.YELLOW, 0.03
    )
    narrar(
        "  O Sumo Sacerdote Aldric te recebe com frieza calculada.",
        Fore.WHITE, 0.03
    )
    narrar(
        '  "O Fragmento é uma maldição. Para purificá-lo, você deve provar sua virtude."',
        Fore.CYAN, 0.03
    )
    pausar(0.5)

    narrar("\n  Os Guardiões do Templo te testam em combate!", Fore.RED, 0.03)
    pausar(0.3)
    guardiao = criar_guardiao_lumen()
    resultado = iniciar_combate(player, guardiao)
    if resultado == "derrota":
        return -1

    narrar(
        "\n  Impressionado, Aldric revela um segredo:",
        Fore.WHITE, 0.03
    )
    narrar(
        '  "O Vazio Primordial está fragmentado em três pedaços.',
        Fore.CYAN, 0.03
    )
    narrar(
        '   Um está em você. Os outros dois estão com Noctra e nos Clãs Selvagens."',
        Fore.CYAN, 0.03
    )

    item = Item(**ITEM_DATABASE["Fragmento de Luz"].copy())
    player.inventario.adicionar(item)
    print(f"\n  {Fore.YELLOW}✨ Obteve: Fragmento de Luz!{Style.RESET_ALL}")
    pausar(1.0)
    return 3


def _subcapitulo_noctra(player: Player) -> int:
    """Subcapítulo do Círculo de Noctra."""
    narrar(
        "\n  A Torre das Sombras ergue-se como um ferimento no horizonte.",
        Fore.MAGENTA, 0.03
    )
    narrar(
        "  Dentro, a Arquimaga Seraphyne te observa como uma cobra observa sua presa.",
        Fore.WHITE, 0.03
    )
    narrar(
        '  "O Fragmento te escolheu por um motivo. Deixe-o te transformar."',
        Fore.MAGENTA, 0.03
    )
    pausar(0.5)

    narrar("\n  Um adepto de Noctra aparece para testar sua lealdade!", Fore.RED, 0.03)
    pausar(0.3)
    adepto = criar_adepto_noctra()
    resultado = iniciar_combate(player, adepto)
    if resultado == "derrota":
        return -1

    narrar(
        "\n  Seraphyne sorri pela primeira vez:",
        Fore.WHITE, 0.03
    )
    narrar(
        '  "O Fragmento em você é um dos três pedaços do Vazio Primordial.',
        Fore.MAGENTA, 0.03
    )
    narrar(
        '   Reúna os três e você terá poder para remodelar o mundo."',
        Fore.MAGENTA, 0.03
    )

    item = Item(**ITEM_DATABASE["Pergaminho das Sombras"].copy())
    player.inventario.adicionar(item)
    print(f"\n  {Fore.MAGENTA}✨ Obteve: Pergaminho das Sombras!{Style.RESET_ALL}")
    pausar(1.0)
    return 3


def _subcapitulo_clans(player: Player) -> int:
    """Subcapítulo dos Clãs Selvagens."""
    narrar(
        "\n  As florestas eternas de Eldoria recebem você como a um filho perdido.",
        Fore.GREEN, 0.03
    )
    narrar(
        "  A Anciã Morrigan, com cabelos brancos como neve, toca o Fragmento em sua mão.",
        Fore.WHITE, 0.03
    )
    narrar(
        '  "Este poder tem dois lados, jovem. Luz e sombra. Escolha qual vai nutrir."',
        Fore.GREEN, 0.03
    )
    pausar(0.5)

    narrar("\n  Uma bruxa hostil ataca o acampamento dos Clãs!", Fore.RED, 0.03)
    pausar(0.3)
    bruxa = criar_bruxa_floresta()
    resultado = iniciar_combate(player, bruxa)
    if resultado == "derrota":
        return -1

    narrar(
        "\n  Morrigan te revela a verdade sobre o Fragmento:",
        Fore.WHITE, 0.03
    )
    narrar(
        '  "O Vazio não é mal nem bom. É o equilíbrio entre criação e destruição.',
        Fore.GREEN, 0.03
    )
    narrar(
        '   Você pode usá-lo para restaurar a harmonia de Eldoria."',
        Fore.GREEN, 0.03
    )

    elixir = Item(**ITEM_DATABASE["Elixir do Vazio"].copy())
    player.inventario.adicionar(elixir)
    print(f"\n  {Fore.GREEN}✨ Obteve: Elixir do Vazio!{Style.RESET_ALL}")
    pausar(1.0)
    return 3


def capitulo_3_ruinas(player: Player) -> int:
    """
    Capítulo 3: As Ruínas de Vaerath.
    Exploração com eventos aleatórios.
    """
    titulo_capitulo(3, "As Ruínas de Vaerath")

    narrar(
        "Todas as pistas levam ao mesmo lugar: as ruínas de Vaerath,",
        Fore.WHITE, 0.03
    )
    narrar(
        "onde o Vazio Primordial foi selado há mil anos.",
        Fore.WHITE, 0.03
    )
    pausar(0.3)
    narrar(
        "Para chegar lá, você deve atravessar três zonas perigosas.",
        Fore.YELLOW, 0.03
    )

    input(f"\n  {Fore.YELLOW}[ Pressione ENTER para iniciar a travessia... ]{Style.RESET_ALL}")

    # Exploração com eventos
    zonas = [
        ("Floresta Sombria", "floresta"),
        ("Planícies Assoladas", "planicie"),
        ("Covil dos Orcs", "covil"),
    ]

    for nome_zona, zona_id in zonas:
        print(f"\n  {Fore.CYAN}🗺️  Zona: {nome_zona}{Style.RESET_ALL}")
        pausar(0.5)

        # 2 eventos por zona
        for _ in range(2):
            vivo = evento_aleatorio_exploracao(player, zona_id)
            if not vivo:
                return -1

            # Opção de salvar
            print(f"\n  {Fore.WHITE}[S] Salvar jogo  |  [ENTER] Continuar{Style.RESET_ALL}")
            resp = input(f"  {Fore.CYAN}> {Style.RESET_ALL}").strip().upper()
            if resp == "S":
                exibir_slots_save()
                try:
                    slot = int(input(f"  Slot (1-3): "))
                    if salvar_jogo(player, 3, slot):
                        print(f"  {Fore.GREEN}✅ Jogo salvo!{Style.RESET_ALL}")
                    else:
                        print(f"  {Fore.RED}❌ Erro ao salvar.{Style.RESET_ALL}")
                except ValueError:
                    print(f"  {Fore.RED}❌ Slot inválido.{Style.RESET_ALL}")

    # Evento especial antes do boss
    narrar(
        "\n  Nas portas das ruínas, uma Sombra do Vazio guarda a entrada.",
        Fore.RED, 0.03
    )
    pausar(0.5)
    sombra = criar_sombra_vazia()
    resultado = iniciar_combate(player, sombra)
    if resultado == "derrota":
        return -1

    narrar(
        "\n  Ao derrotar a Sombra, o Fragmento em sua mão absorve sua essência.",
        Fore.CYAN, 0.03
    )
    narrar(
        "  Você sente um poder imenso... e assustador.",
        Fore.WHITE, 0.03
    )

    # Escolha moral importante
    narrar(
        "\n  Dentro das ruínas, você encontra um prisioneiro acorrentado.",
        Fore.WHITE, 0.03
    )
    narrar(
        '  "Por favor! Liberte-me! Sou apenas um escriba da Ordem!"',
        Fore.CYAN, 0.03
    )
    pausar(0.5)

    escolha = caixa_escolha([
        ("Libertar o escriba e ouvi-lo", "+10 Karma — Compaixão tem seu preço."),
        ("Deixar preso — pode ser armadilha", "-5 Karma — Desconfiança te protege, mas isola."),
        ("Usar o Fragmento para ler sua mente", "0 Karma — Poder invasivo mas eficiente."),
    ])

    if escolha == 1:
        player.alterar_karma(10)
        narrar(
            "\n  O escriba revela a localização exata do núcleo do Vazio.",
            Fore.GREEN, 0.03
        )
        narrar(
            "  Ele também deixa um mapa que mostrará a fraqueza de Drakaroth.",
            Fore.GREEN, 0.03
        )
        # Buff: remove um pouco de defesa do boss
    elif escolha == 2:
        player.alterar_karma(-5)
        narrar(
            "\n  O escriba chora enquanto você passa. A dúvida foi sua companheira.",
            Fore.YELLOW, 0.03
        )
    else:
        narrar(
            "\n  Você invade a mente do escriba. Doloroso para ambos.",
            Fore.MAGENTA, 0.03
        )
        narrar(
            "  Você obtém a informação, mas o escriba perde a sanidade.",
            Fore.WHITE, 0.03
        )

    pausar(1.0)
    return 4


def capitulo_4_confronto_final(player: Player) -> str:
    """
    Capítulo 4: O Confronto Final.
    Boss fight com Drakaroth e escolha do final.
    """
    titulo_capitulo(4, "O Vazio Primordial")

    narrar(
        "O coração das ruínas de Vaerath pulsa com energia primordial.",
        Fore.WHITE, 0.03
    )
    narrar(
        "O ar fica espesso. O chão treme.",
        Fore.WHITE, 0.03
    )
    narrar(
        "E então você o vê — Drakaroth, o Imortal, guardião do Vazio.",
        Fore.RED, 0.03
    )
    pausar(0.5)
    narrar(
        '\n  "PORTADOR!" sua voz abala as fundações das ruínas.',
        Fore.RED, 0.04
    )
    narrar(
        '  "O Fragmento te corrompeu. Você não tem ideia do que carrega."',
        Fore.RED, 0.04
    )
    pausar(0.8)

    input(f"\n  {Fore.YELLOW}[ Pressione ENTER para o confronto final... ]{Style.RESET_ALL}")

    # Boss fight
    dragao = criar_dragao(player.nivel)
    resultado = iniciar_combate(player, dragao)

    if resultado == "derrota":
        return "derrota"

    # Pós-boss: O Fragmento se revela completamente
    print(f"\n{linha_separadora('═', cor=Fore.MAGENTA)}")
    narrar(
        "\n  Com Drakaroth derrotado, o Fragmento explode em luz.",
        Fore.CYAN, 0.04
    )
    narrar(
        "  Uma voz — mais antiga que o próprio tempo — ressoa:",
        Fore.MAGENTA, 0.04
    )
    narrar(
        '  "Portador... você chegou até aqui. Agora escolha o destino de Eldoria."',
        Fore.CYAN, 0.04
    )
    pausar(1.0)

    # ── ESCOLHA FINAL ──
    print(f"\n  {Fore.YELLOW}⚠️  Esta é a escolha que definirá tudo.{Style.RESET_ALL}")
    escolha = caixa_escolha([
        (
            "✨ Selar o Vazio — Sacrificar o Fragmento para proteger Eldoria",
            "+30 Karma — Final Herói"
        ),
        (
            "💀 Absorver o Vazio — Fundir-se com o poder para dominar tudo",
            "-30 Karma — Final Vilão"
        ),
        (
            "⚖️  Fragmentar o Vazio — Distribuir o poder entre as facções",
            "0 Karma — Final Neutro"
        ),
    ])

    if escolha == 1:
        player.alterar_karma(30)
        return "heroi"
    elif escolha == 2:
        player.alterar_karma(-30)
        return "vilao"
    else:
        return "neutro"


# ─────────────────────────────────────────
#  Finais
# ─────────────────────────────────────────

def exibir_final(player: Player, tipo_final: str):
    """Exibe o final baseado nas escolhas do jogador."""
    print(f"\n{linha_separadora('═', cor=Fore.YELLOW)}")
    print(f"{Fore.YELLOW}{'  ⚔️  FIM DE JOGO  ⚔️  ':^55}{Style.RESET_ALL}")
    print(f"{linha_separadora('═', cor=Fore.YELLOW)}\n")

    karma = player.karma

    # Determinar final real pelo karma (pode mudar o final da escolha)
    if tipo_final == "heroi" or (karma >= 40 and tipo_final == "neutro"):
        _final_heroi(player)
    elif tipo_final == "vilao" or (karma <= -40 and tipo_final == "neutro"):
        _final_vilao(player)
    else:
        _final_neutro(player)

    # Estatísticas
    print(f"\n{linha_separadora()}")
    print(f"  {Fore.CYAN}📊 Estatísticas Finais:{Style.RESET_ALL}")
    print(f"  Nome: {Fore.YELLOW}{player.nome}{Style.RESET_ALL}")
    print(f"  Classe: {player.classe}")
    print(f"  Nível alcançado: {Fore.GREEN}{player.nivel}{Style.RESET_ALL}")
    print(f"  Karma final: {Fore.CYAN}{player.karma}{Style.RESET_ALL} — {player.descricao_karma()}")
    print(f"{linha_separadora()}\n")


def _final_heroi(player: Player):
    """Final Herói — karma positivo."""
    print(f"  {Fore.YELLOW}🌟 FINAL: O HERÓI DE ELDORIA 🌟{Style.RESET_ALL}\n")
    pausar(0.5)

    textos = [
        f"  {player.nome} sacrificou o Fragmento do Vazio,",
        "  selando o Vazio Primordial para sempre.",
        "",
        "  As três facções depuseram as armas.",
        "  A Ordem de Lumen ergueu uma estátua em sua honra.",
        "  Os Clãs Selvagens cantam seu nome ao redor das fogueiras.",
        "  Até o Círculo de Noctra reconheceu seu sacrifício.",
        "",
        f'  {Fore.CYAN}"{player.nome}, o Portador do Fragmento, que escolheu',
        f'  a luz quando as trevas eram mais fáceis."',
        "",
        f"  {Fore.YELLOW}Eldoria conheceu uma era de paz.",
        f"  E assim termina a saga do Portador.",
    ]

    for linha in textos:
        narrar(linha, Fore.WHITE, 0.025)
        pausar(0.1)


def _final_vilao(player: Player):
    """Final Vilão — karma negativo."""
    print(f"  {Fore.RED}💀 FINAL: O ARAUTO DO VAZIO 💀{Style.RESET_ALL}\n")
    pausar(0.5)

    textos = [
        f"  {player.nome} fundiu-se com o Vazio Primordial.",
        "  O poder é absoluto. A sanidade, apenas uma memória.",
        "",
        "  As facções tentaram resistir — em vão.",
        "  A Ordem de Lumen caiu em três dias.",
        "  Os Clãs Selvagens fugiram além das montanhas.",
        "  O Círculo de Noctra se ajoelhou diante do novo senhor.",
        "",
        f'  {Fore.MAGENTA}"{player.nome}, que buscou poder e perdeu a alma',
        f'  no caminho para as estrelas."',
        "",
        f"  {Fore.RED}Eldoria mergulhou em trevas eternas.",
        f"  O Vazio tinha um nome agora.",
    ]

    for linha in textos:
        narrar(linha, Fore.WHITE, 0.025)
        pausar(0.1)


def _final_neutro(player: Player):
    """Final Neutro — equilíbrio."""
    print(f"  {Fore.CYAN}⚖️  FINAL: O GUARDIÃO DO EQUILÍBRIO ⚖️{Style.RESET_ALL}\n")
    pausar(0.5)

    textos = [
        f"  {player.nome} fragmentou o Vazio Primordial,",
        "  distribuindo seu poder entre as três facções.",
        "",
        "  Um equilíbrio frágil, mas real.",
        "  A Ordem de Lumen guardou o Fragmento da Luz.",
        "  O Círculo de Noctra recebeu o Fragmento das Sombras.",
        "  Os Clãs Selvagens abraçaram o Fragmento da Natureza.",
        "",
        f'  {Fore.CYAN}"{player.nome}, que entendeu que nem luz nem sombra',
        f'  são completas sozinhas."',
        "",
        f"  {Fore.GREEN}Eldoria seguiu em frente — imperfeita e viva.",
        f"  Como sempre deveria ser.",
    ]

    for linha in textos:
        narrar(linha, Fore.WHITE, 0.025)
        pausar(0.1)


# ─────────────────────────────────────────
#  Controlador Principal da História
# ─────────────────────────────────────────

def iniciar_historia(player: Player, capitulo_inicial: int = 1) -> bool:
    """
    Orquestra o fluxo completo da história.
    Retorna True se o jogo terminou normalmente.
    """
    capitulo = capitulo_inicial
    tipo_final = "neutro"

    while capitulo > 0:
        if capitulo == 1:
            capitulo = capitulo_1_despertar(player)
        elif capitulo == 2:
            capitulo = capitulo_2_tres_caminhos(player)
        elif capitulo == 3:
            capitulo = capitulo_3_ruinas(player)
        elif capitulo == 4:
            resultado = capitulo_4_confronto_final(player)
            if resultado == "derrota":
                capitulo = -1
            else:
                tipo_final = resultado
                capitulo = 0  # Fim da história
        else:
            break

    if capitulo == -1:
        # Game Over
        print(f"\n{linha_separadora('═', cor=Fore.RED)}")
        print(f"{Fore.RED}{'  💀  GAME OVER  💀  ':^55}{Style.RESET_ALL}")
        print(f"{linha_separadora('═', cor=Fore.RED)}\n")
        narrar(
            f"  {player.nome} caiu em Eldoria. Mas lendas nunca morrem completamente...",
            Fore.WHITE, 0.03
        )
        return False

    exibir_final(player, tipo_final)
    return True
