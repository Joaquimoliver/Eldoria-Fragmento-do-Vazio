"""
main.py - Eldoria: Fragmento do Vazio
Ponto de entrada principal do jogo. Gerencia menus e fluxo geral.

Como jogar:
    python main.py

Requisitos:
    pip install colorama
"""

import os
import sys
import time

from colorama import Fore, Back, Style, init

from player import Player, CLASS_BASE_STATS
from save_system import (
    salvar_jogo, carregar_jogo, exibir_slots_save,
    tem_save, listar_saves
)
from story import iniciar_historia
from combat import linha_separadora, pausar

init(autoreset=True)


# ─────────────────────────────────────────
#  Tela de Abertura
# ─────────────────────────────────────────

LOGO = r"""
    ███████╗██╗     ██████╗  ██████╗ ██████╗ ██╗ █████╗
    ██╔════╝██║     ██╔══██╗██╔═══██╗██╔══██╗██║██╔══██╗
    █████╗  ██║     ██║  ██║██║   ██║██████╔╝██║███████║
    ██╔══╝  ██║     ██║  ██║██║   ██║██╔══██╗██║██╔══██║
    ███████╗███████╗██████╔╝╚██████╔╝██║  ██║██║██║  ██║
    ╚══════╝╚══════╝╚═════╝  ╚═════╝ ╚═╝  ╚═╝╚═╝╚═╝  ╚═╝
"""

SUBTITULO = "          ✦  F R A G M E N T O   D O   V A Z I O  ✦"


def limpar_tela():
    """Limpa o terminal."""
    os.system("cls" if os.name == "nt" else "clear")


def tela_titulo():
    """Exibe a tela de título animada."""
    limpar_tela()
    print(Fore.CYAN + LOGO + Style.RESET_ALL)
    print(Fore.YELLOW + SUBTITULO + Style.RESET_ALL)
    print(f"\n{Fore.WHITE}{'─' * 60}{Style.RESET_ALL}")
    print(f"{Fore.WHITE}            Um RPG de Fantasia para Terminal{Style.RESET_ALL}")
    print(f"{Fore.WHITE}{'─' * 60}{Style.RESET_ALL}\n")
    pausar(0.5)


def menu_principal() -> str:
    """
    Exibe o menu principal e retorna a opção escolhida.
    """
    tem_save_existente = tem_save()

    print(f"  {Fore.YELLOW}⚔️  Menu Principal{Style.RESET_ALL}\n")
    print(f"  {Fore.WHITE}[1]{Style.RESET_ALL}  🗡️  Nova Aventura")

    if tem_save_existente:
        print(f"  {Fore.WHITE}[2]{Style.RESET_ALL}  💾  Continuar Jornada")

    print(f"  {Fore.WHITE}[3]{Style.RESET_ALL}  📖  Como Jogar")
    print(f"  {Fore.WHITE}[4]{Style.RESET_ALL}  🚪  Sair")

    opcoes_validas = ["1", "3", "4"] + (["2"] if tem_save_existente else [])

    while True:
        escolha = input(f"\n  {Fore.CYAN}> Escolha: {Style.RESET_ALL}").strip()
        if escolha in opcoes_validas:
            return escolha
        print(f"  {Fore.RED}❌ Opção inválida!{Style.RESET_ALL}")


# ─────────────────────────────────────────
#  Criação de Personagem
# ─────────────────────────────────────────

def criar_personagem() -> Player:
    """Guia o jogador pela criação de personagem."""
    limpar_tela()
    print(f"\n{linha_separadora('═', cor=Fore.MAGENTA)}")
    print(f"{Fore.MAGENTA}{'  📜  CRIAÇÃO DE PERSONAGEM  ':^55}{Style.RESET_ALL}")
    print(f"{linha_separadora('═', cor=Fore.MAGENTA)}\n")

    # Nome
    print(f"  {Fore.YELLOW}Como você se chama, Portador?{Style.RESET_ALL}")
    while True:
        nome = input(f"  {Fore.CYAN}> Nome: {Style.RESET_ALL}").strip()
        if 2 <= len(nome) <= 20:
            break
        print(f"  {Fore.RED}❌ Nome deve ter entre 2 e 20 caracteres.{Style.RESET_ALL}")

    # Classe
    print(f"\n{linha_separadora()}")
    print(f"  {Fore.YELLOW}Escolha sua Classe:{Style.RESET_ALL}\n")

    classes = list(CLASS_BASE_STATS.keys())
    for i, nome_classe in enumerate(classes, 1):
        stats = CLASS_BASE_STATS[nome_classe]
        print(
            f"  {Fore.WHITE}[{i}]{Style.RESET_ALL} {stats['emoji']} "
            f"{Fore.CYAN}{nome_classe}{Style.RESET_ALL}"
        )
        print(f"      {Fore.WHITE}{stats['descricao']}{Style.RESET_ALL}")
        print(
            f"      ❤️  HP: {stats['hp']}  |  ⚔️  ATK: {stats['ataque']}  |  "
            f"🛡️  DEF: {stats['defesa']}  |  💧 Mana: {stats['mana']}"
        )
        print()

    while True:
        try:
            escolha = int(input(f"  {Fore.CYAN}> Classe (1-3): {Style.RESET_ALL}"))
            if 1 <= escolha <= len(classes):
                break
        except ValueError:
            pass
        print(f"  {Fore.RED}❌ Escolha inválida!{Style.RESET_ALL}")

    classe_escolhida = classes[escolha - 1]

    # Confirmação
    print(f"\n{linha_separadora()}")
    print(f"  {Fore.GREEN}✅ Personagem criado!{Style.RESET_ALL}")
    print(f"\n  Nome: {Fore.YELLOW}{nome}{Style.RESET_ALL}")
    print(f"  Classe: {CLASS_BASE_STATS[classe_escolhida]['emoji']} {classe_escolhida}")

    player = Player(nome=nome, classe=classe_escolhida)
    print(f"\n{player}")

    input(f"\n  {Fore.YELLOW}[ Pressione ENTER para iniciar sua aventura... ]{Style.RESET_ALL}")
    return player


# ─────────────────────────────────────────
#  Carregar Jogo
# ─────────────────────────────────────────

def tela_carregar_jogo() -> tuple:
    """
    Exibe os slots de save e permite ao jogador carregar um.
    Retorna (player, capitulo) ou (None, None) se cancelado.
    """
    limpar_tela()
    print(f"\n{linha_separadora('═', cor=Fore.CYAN)}")
    print(f"{Fore.CYAN}{'  💾  CARREGAR JOGO  ':^55}{Style.RESET_ALL}")
    print(f"{linha_separadora('═', cor=Fore.CYAN)}\n")

    exibir_slots_save()

    print(f"\n  {Fore.WHITE}[0]{Style.RESET_ALL} ↩️  Voltar")

    while True:
        try:
            slot = int(input(f"\n  {Fore.CYAN}> Slot: {Style.RESET_ALL}"))
            if slot == 0:
                return None, None
            if 1 <= slot <= 3:
                break
        except ValueError:
            pass
        print(f"  {Fore.RED}❌ Slot inválido!{Style.RESET_ALL}")

    dados = carregar_jogo(slot)
    if not dados:
        print(f"  {Fore.RED}❌ Slot vazio ou corrompido.{Style.RESET_ALL}")
        pausar(1.0)
        return None, None

    player = Player.de_dict(dados["player"])
    capitulo = dados.get("capitulo", 1)

    print(f"\n  {Fore.GREEN}✅ Jogo carregado!{Style.RESET_ALL}")
    print(f"\n{player}")
    input(f"\n  {Fore.YELLOW}[ Pressione ENTER para continuar... ]{Style.RESET_ALL}")
    return player, capitulo


# ─────────────────────────────────────────
#  Como Jogar
# ─────────────────────────────────────────

def tela_como_jogar():
    """Exibe instruções do jogo."""
    limpar_tela()
    print(f"\n{linha_separadora('═', cor=Fore.YELLOW)}")
    print(f"{Fore.YELLOW}{'  📖  COMO JOGAR  ':^55}{Style.RESET_ALL}")
    print(f"{linha_separadora('═', cor=Fore.YELLOW)}\n")

    instrucoes = [
        ("🌍 UNIVERSO", [
            "Eldoria é um mundo dividido entre três facções:",
            "• Ordem de Lumen (luz e justiça)",
            "• Círculo de Noctra (sombras e poder)",
            "• Clãs Selvagens (natureza e equilíbrio)",
            "Você é o Portador do Fragmento — o escolhido do Vazio Primordial.",
        ]),
        ("⚔️  COMBATE", [
            "O combate é em turnos. Você pode:",
            "• [1] Atacar — Dano físico básico com chance de crítico",
            "• [2] Habilidade — Magias e ataques especiais (custam Mana)",
            "• [3] Defender — Reduz o dano recebido naquele turno",
            "• [4] Usar Item — Usa consumível do inventário",
            "• [5] Fugir — Tenta escapar (falha contra bosses)",
        ]),
        ("📈 PROGRESSÃO", [
            "• Derrote inimigos para ganhar XP",
            "• Suba de nível para melhorar atributos",
            "• Novos níveis desbloqueiam habilidades únicas",
        ]),
        ("⚖️  KARMA", [
            "Suas escolhas afetam o Karma:",
            "• Karma positivo → Caminho do Herói",
            "• Karma negativo → Caminho do Vilão",
            "• Karma neutro → Caminho do Equilíbrio",
            "O Karma influencia diálogos e o final da história.",
        ]),
        ("💾 SAVE", [
            "• O jogo pode ser salvo em 3 slots diferentes",
            "• Salve durante exploração quando solicitado",
            "• Seus itens e nível são preservados",
        ]),
    ]

    for titulo, linhas in instrucoes:
        print(f"  {Fore.CYAN}{titulo}{Style.RESET_ALL}")
        for linha in linhas:
            print(f"  {Fore.WHITE}{linha}{Style.RESET_ALL}")
        print()

    input(f"  {Fore.YELLOW}[ Pressione ENTER para voltar... ]{Style.RESET_ALL}")


# ─────────────────────────────────────────
#  Loop Principal
# ─────────────────────────────────────────

def executar_jogo():
    """Fluxo principal do jogo."""
    player = None
    capitulo_inicial = 1

    while True:
        tela_titulo()
        opcao = menu_principal()

        if opcao == "1":
            # Nova Aventura
            player = criar_personagem()
            capitulo_inicial = 1

            # Oferecer save inicial
            print(f"\n  {Fore.YELLOW}Deseja salvar antes de começar? (s/n){Style.RESET_ALL}")
            if input(f"  {Fore.CYAN}> {Style.RESET_ALL}").strip().lower() == "s":
                if salvar_jogo(player, 1, 1):
                    print(f"  {Fore.GREEN}✅ Jogo salvo no Slot 1!{Style.RESET_ALL}")
                pausar(0.8)

            limpar_tela()
            terminou = iniciar_historia(player, capitulo_inicial)

            # Pós-jogo
            print(f"\n  {Fore.YELLOW}Obrigado por jogar Eldoria: Fragmento do Vazio!{Style.RESET_ALL}")
            print(f"  {Fore.WHITE}Pressione ENTER para voltar ao menu.{Style.RESET_ALL}")
            input()

        elif opcao == "2":
            # Continuar
            player, capitulo = tela_carregar_jogo()
            if player is not None:
                limpar_tela()
                terminou = iniciar_historia(player, capitulo)

                print(f"\n  {Fore.YELLOW}Obrigado por jogar Eldoria: Fragmento do Vazio!{Style.RESET_ALL}")
                print(f"  {Fore.WHITE}Pressione ENTER para voltar ao menu.{Style.RESET_ALL}")
                input()

        elif opcao == "3":
            tela_como_jogar()

        elif opcao == "4":
            limpar_tela()
            print(f"\n  {Fore.CYAN}Até a próxima, Portador. Eldoria aguarda seu retorno.{Style.RESET_ALL}\n")
            pausar(1.0)
            sys.exit(0)


# ─────────────────────────────────────────
#  Entrypoint
# ─────────────────────────────────────────

if __name__ == "__main__":
    try:
        # Verificar colorama
        try:
            import colorama
        except ImportError:
            print("❌ Instale as dependências: pip install colorama")
            sys.exit(1)

        executar_jogo()

    except KeyboardInterrupt:
        print(f"\n\n  {Fore.YELLOW}Sessão encerrada. Até logo, Portador!{Style.RESET_ALL}\n")
        sys.exit(0)
