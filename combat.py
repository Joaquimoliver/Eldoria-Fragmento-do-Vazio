"""
combat.py - Sistema de Combate do Eldoria
Gerencia batalhas em turnos com todas as mecânicas de combate.
"""

import random
import time
from typing import Optional, Tuple

from colorama import Fore, Back, Style, init

from enemies import Enemy
from player import Player, SKILLS_DATABASE

init(autoreset=True)


# ─────────────────────────────────────────
#  Utilitários de Formatação
# ─────────────────────────────────────────

def linha_separadora(char: str = "─", largura: int = 55, cor: str = Fore.CYAN) -> str:
    return cor + char * largura + Style.RESET_ALL


def pausar(segundos: float = 0.8):
    """Pausa dramática para melhor experiência narrativa."""
    time.sleep(segundos)


def digitar(texto: str, delay: float = 0.02):
    """Exibe texto com efeito de digitação."""
    import sys
    for char in texto:
        sys.stdout.write(char)
        sys.stdout.flush()
        time.sleep(delay)
    print()


def barra_hp(atual: int, maximo: int, largura: int = 18) -> str:
    """Gera barra de HP colorida."""
    if maximo == 0:
        return "[ --- ]"
    proporcao = atual / maximo
    cheio = int(proporcao * largura)
    vazio = largura - cheio

    if proporcao > 0.6:
        cor = Fore.GREEN
    elif proporcao > 0.3:
        cor = Fore.YELLOW
    else:
        cor = Fore.RED

    barra = cor + "█" * cheio + Fore.WHITE + "░" * vazio + Style.RESET_ALL
    return f"[{barra}] {cor}{atual}/{maximo}{Style.RESET_ALL}"


def barra_mana(atual: int, maximo: int, largura: int = 14) -> str:
    """Gera barra de Mana colorida."""
    if maximo == 0:
        return "[ --- ]"
    cheio = int((atual / maximo) * largura)
    vazio = largura - cheio
    barra = Fore.BLUE + "█" * cheio + Fore.WHITE + "░" * vazio + Style.RESET_ALL
    return f"[{barra}] {Fore.BLUE}{atual}/{maximo}{Style.RESET_ALL}"


# ─────────────────────────────────────────
#  Cabeçalho de Combate
# ─────────────────────────────────────────

def exibir_status_combate(player: Player, inimigo: Enemy):
    """Exibe o status completo de combate de forma visual."""
    print(linha_separadora())
    print(f"  {Fore.YELLOW}{'⚔️  BATALHA  ⚔️':^53}{Style.RESET_ALL}")
    print(linha_separadora())

    # Jogador
    print(
        f"  {Fore.CYAN}{player.nome}{Style.RESET_ALL} "
        f"({player.classe} Nv.{player.nivel})"
    )
    print(f"  ❤️  HP   {barra_hp(player.hp, player.hp_max)}")
    print(f"  💧 Mana {barra_mana(player.mana, player.mana_max)}")

    print()

    # Inimigo
    tipo_label = {
        "normal": "",
        "elite": f" {Fore.YELLOW}[ELITE]{Style.RESET_ALL}",
        "boss": f" {Fore.RED}[BOSS]{Style.RESET_ALL}",
    }.get(inimigo.tipo, "")

    print(
        f"  {Fore.RED}{inimigo.emoji} {inimigo.nome}{Style.RESET_ALL}{tipo_label}"
    )
    print(f"  ❤️  HP   {barra_hp(inimigo.hp, inimigo.hp_max)}")
    print(linha_separadora())


# ─────────────────────────────────────────
#  Menu de Ações
# ─────────────────────────────────────────

def menu_acoes(player: Player) -> str:
    """Exibe o menu de ações e retorna a escolha do jogador."""
    print(f"\n  {Fore.YELLOW}🎮 Suas Ações:{Style.RESET_ALL}")
    print(f"  {Fore.WHITE}[1]{Style.RESET_ALL} ⚔️  Atacar")
    print(f"  {Fore.WHITE}[2]{Style.RESET_ALL} ✨  Usar Habilidade")
    print(f"  {Fore.WHITE}[3]{Style.RESET_ALL} 🛡️  Defender")
    print(f"  {Fore.WHITE}[4]{Style.RESET_ALL} 🎒  Usar Item")
    print(f"  {Fore.WHITE}[5]{Style.RESET_ALL} 🏃  Fugir")

    while True:
        escolha = input(f"\n  {Fore.CYAN}> Escolha: {Style.RESET_ALL}").strip()
        if escolha in ("1", "2", "3", "4", "5"):
            return escolha
        print(f"  {Fore.RED}❌ Opção inválida! Digite 1-5.{Style.RESET_ALL}")


# ─────────────────────────────────────────
#  Ações do Jogador
# ─────────────────────────────────────────

def acao_atacar(player: Player, inimigo: Enemy) -> str:
    """Executa ataque básico do jogador."""
    variacao = random.uniform(0.85, 1.15)
    dano_base = int(player.ataque * variacao)
    critico = random.random() < 0.15

    if critico:
        dano_base = int(dano_base * 1.8)

    dano_real = inimigo.receber_dano(dano_base)

    msg = f"  ⚔️  {Fore.GREEN}{player.nome}{Style.RESET_ALL} ataca {inimigo.emoji} {inimigo.nome}!"
    if critico:
        msg += f"\n  🔥 {Fore.YELLOW}CRÍTICO!{Style.RESET_ALL}"
    msg += f"\n  💥 Causou {Fore.RED}{dano_real}{Style.RESET_ALL} de dano!"
    return msg


def acao_habilidade(player: Player, inimigo: Enemy) -> str:
    """Menu de habilidades e execução da habilidade escolhida."""
    if not player.habilidades:
        return f"  {Fore.RED}❌ Você não possui habilidades!{Style.RESET_ALL}"

    print(f"\n  {Fore.MAGENTA}✨ Habilidades:{Style.RESET_ALL}")
    for i, nome_hab in enumerate(player.habilidades, 1):
        hab = SKILLS_DATABASE.get(nome_hab, {})
        custo = hab.get("custo_mana", 0)
        disponivel = "✅" if player.mana >= custo else "❌"
        print(
            f"  {Fore.WHITE}[{i}]{Style.RESET_ALL} {disponivel} "
            f"{nome_hab} — {Fore.BLUE}Mana: {custo}{Style.RESET_ALL} "
            f"— {hab.get('descricao', '')}"
        )
    print(f"  {Fore.WHITE}[0]{Style.RESET_ALL} ↩️  Voltar")

    while True:
        try:
            escolha = int(input(f"\n  {Fore.CYAN}> Habilidade: {Style.RESET_ALL}"))
            if escolha == 0:
                return "  ↩️  Voltou ao menu."
            if 1 <= escolha <= len(player.habilidades):
                break
        except ValueError:
            pass
        print(f"  {Fore.RED}❌ Opção inválida!{Style.RESET_ALL}")

    nome_hab = player.habilidades[escolha - 1]
    hab = SKILLS_DATABASE[nome_hab]
    custo = hab["custo_mana"]

    if player.mana < custo:
        return (
            f"  {Fore.RED}❌ Mana insuficiente! "
            f"({player.mana}/{custo}){Style.RESET_ALL}"
        )

    player.mana -= custo
    multiplicador = hab.get("multiplicador_dano", 1.0)
    ignora_defesa = hab.get("ignora_defesa", False)
    bonus_critico = hab.get("bonus_critico", 0)

    variacao = random.uniform(0.9, 1.1)
    dano_base = int(player.ataque * multiplicador * variacao)
    critico = random.random() < (0.15 + bonus_critico / 100)

    if critico:
        dano_base = int(dano_base * 1.8)

    # Calcular dano
    if ignora_defesa:
        dano_real = max(1, dano_base)
        inimigo.hp = max(0, inimigo.hp - dano_real)
    else:
        dano_real = inimigo.receber_dano(dano_base)

    # Aplicar debuffs no inimigo
    if "debuff_defesa_inimigo" in hab:
        inimigo.debuff_defesa = hab["debuff_defesa_inimigo"]

    # Aplicar buffs no jogador (Escudo de Ferro, etc.)
    mensagem_buff = ""
    if "bonus_defesa" in hab:
        player.bonus_defesa_turno = hab["bonus_defesa"]
        mensagem_buff = f"\n  🛡️  Defesa aumentada em {hab['bonus_defesa']} por um turno!"

    if "penalidade_defesa" in hab:
        player.defesa = max(1, player.defesa - hab["penalidade_defesa"])
        mensagem_buff = f"\n  ⚠️  {Fore.YELLOW}Sua defesa foi reduzida temporariamente!{Style.RESET_ALL}"

    msg = (
        f"  ✨ {Fore.MAGENTA}{player.nome}{Style.RESET_ALL} usa "
        f"{Fore.YELLOW}{nome_hab}{Style.RESET_ALL}!\n"
        f"  {hab['descricao']}"
    )
    if critico:
        msg += f"\n  🔥 {Fore.YELLOW}CRÍTICO!{Style.RESET_ALL}"
    if ignora_defesa:
        msg += f"\n  💀 {Fore.CYAN}Ignorou a defesa!{Style.RESET_ALL}"
    msg += f"\n  💥 Causou {Fore.RED}{dano_real}{Style.RESET_ALL} de dano!{mensagem_buff}"
    return msg


def acao_defender(player: Player) -> str:
    """O jogador assume postura defensiva."""
    player.defendendo = True
    return (
        f"  🛡️  {Fore.CYAN}{player.nome}{Style.RESET_ALL} assume postura defensiva!\n"
        f"  Redução de dano aumentada neste turno."
    )


def acao_usar_item(player: Player) -> str:
    """Abre o inventário para usar um item."""
    consumiveis = player.inventario.consumiveis()
    if not consumiveis:
        return f"  {Fore.RED}❌ Nenhum consumível disponível!{Style.RESET_ALL}"

    print(f"\n  {Fore.GREEN}🎒 Inventário (Consumíveis):{Style.RESET_ALL}")
    for i, item in enumerate(consumiveis, 1):
        print(f"  {Fore.WHITE}[{i}]{Style.RESET_ALL} {item}")
    print(f"  {Fore.WHITE}[0]{Style.RESET_ALL} ↩️  Voltar")

    while True:
        try:
            escolha = int(input(f"\n  {Fore.CYAN}> Item: {Style.RESET_ALL}"))
            if escolha == 0:
                return "  ↩️  Voltou ao menu."
            if 1 <= escolha <= len(consumiveis):
                break
        except ValueError:
            pass
        print(f"  {Fore.RED}❌ Opção inválida!{Style.RESET_ALL}")

    item_escolhido = consumiveis[escolha - 1]
    resultado = player.inventario.usar_item(item_escolhido.nome, player)
    return f"  {resultado}"


def acao_fugir(player: Player, inimigo: Enemy) -> Tuple[str, bool]:
    """
    Tenta fugir da batalha.
    Retorna (mensagem, sucesso).
    """
    # Bosses não permitem fuga
    if inimigo.tipo == "boss":
        return (
            f"  {Fore.RED}❌ Não é possível fugir de {inimigo.nome}!{Style.RESET_ALL}",
            False,
        )

    chance_fuga = 0.55
    if random.random() < chance_fuga:
        return (
            f"  🏃 {Fore.YELLOW}{player.nome}{Style.RESET_ALL} fugiu com sucesso!",
            True,
        )
    else:
        return (
            f"  ❌ {Fore.RED}Fuga falhou!{Style.RESET_ALL} O inimigo bloqueou a saída!",
            False,
        )


# ─────────────────────────────────────────
#  Turno do Inimigo
# ─────────────────────────────────────────

def turno_inimigo(inimigo: Enemy, player: Player) -> str:
    """Executa o turno de ataque do inimigo."""
    # Inimigo tem 15% de chance de usar "habilidade especial"
    habilidade_especial = random.random() < 0.15 and inimigo.tipo in ("elite", "boss")

    if habilidade_especial:
        mult = 1.7 if inimigo.tipo == "boss" else 1.4
    else:
        mult = 1.0

    dano_base, critico = inimigo.calcular_dano()
    dano_base = int(dano_base * mult)
    dano_real = player.receber_dano(dano_base)

    frase = inimigo.frase_aleatoria()
    msg = (
        f'\n  {inimigo.emoji} {Fore.RED}{inimigo.nome}{Style.RESET_ALL}: '
        f'"{frase}"\n'
    )

    if habilidade_especial:
        msg += f"  ⚡ {Fore.MAGENTA}ATAQUE ESPECIAL!{Style.RESET_ALL}\n"
    if critico:
        msg += f"  🔥 {Fore.YELLOW}CRÍTICO inimigo!{Style.RESET_ALL}\n"

    msg += f"  💢 {inimigo.nome} causou {Fore.RED}{dano_real}{Style.RESET_ALL} de dano em {player.nome}!"
    return msg


# ─────────────────────────────────────────
#  Loop Principal de Combate
# ─────────────────────────────────────────

def iniciar_combate(player: Player, inimigo: Enemy) -> str:
    """
    Executa o combate completo.
    Retorna: "vitoria" | "derrota" | "fuga"
    """
    print(f"\n{linha_separadora('═', cor=Fore.RED)}")

    if inimigo.tipo == "boss":
        print(f"{Fore.RED}{'💀  BATALHA DE BOSS  💀':^55}{Style.RESET_ALL}")
    else:
        print(f"{Fore.YELLOW}{'⚔️   ENCONTRO DE BATALHA   ⚔️':^55}{Style.RESET_ALL}")

    print(f"{linha_separadora('═', cor=Fore.RED)}\n")
    pausar(0.5)

    print(f"  {Fore.RED}{inimigo.emoji} Um {inimigo.nome} aparece!{Style.RESET_ALL}")
    print(f"  {Fore.WHITE}❝{inimigo.descricao}❞{Style.RESET_ALL}")
    pausar(1.0)

    turno = 1

    while player.esta_vivo() and inimigo.esta_vivo():
        print(f"\n{linha_separadora()}")
        print(f"  {Fore.CYAN}Turno {turno}{Style.RESET_ALL}")
        exibir_status_combate(player, inimigo)

        # ── Turno do Jogador ──
        fugiu = False
        acao = menu_acoes(player)

        print()  # Espaço visual

        if acao == "1":   # Atacar
            resultado = acao_atacar(player, inimigo)
            print(resultado)

        elif acao == "2":  # Habilidade
            resultado = acao_habilidade(player, inimigo)
            print(resultado)

        elif acao == "3":  # Defender
            resultado = acao_defender(player)
            print(resultado)

        elif acao == "4":  # Item
            resultado = acao_usar_item(player)
            print(resultado)
            # Usar item não consome o turno inimigo?
            # Design: consome sim, para balanceamento.

        elif acao == "5":  # Fugir
            resultado, fugiu = acao_fugir(player, inimigo)
            print(resultado)
            if fugiu:
                pausar(1.0)
                return "fuga"

        pausar(0.6)

        # Verificar se inimigo morreu
        if not inimigo.esta_vivo():
            break

        # ── Turno do Inimigo ──
        msg_inimigo = turno_inimigo(inimigo, player)
        print(msg_inimigo)
        pausar(0.8)

        # Resetar estados temporários do jogador
        player.resetar_estado_turno()

        turno += 1

    # ── Resolução ──
    print(f"\n{linha_separadora('═', cor=Fore.RED)}")

    if not player.esta_vivo():
        print(f"  {Fore.RED}💀 {player.nome} foi derrotado...{Style.RESET_ALL}")
        pausar(1.5)
        return "derrota"

    if not inimigo.esta_vivo():
        print(f"  {Fore.GREEN}🏆 {inimigo.emoji} {inimigo.nome} foi derrotado!{Style.RESET_ALL}")
        pausar(0.5)
        _processar_vitoria(player, inimigo)
        return "vitoria"

    return "fuga"


def _processar_vitoria(player: Player, inimigo: Enemy):
    """Processa recompensas após vitória."""
    # XP
    xp_ganho = inimigo.xp_recompensa
    subiu_nivel = player.ganhar_xp(xp_ganho)

    print(f"\n  ✨ {Fore.YELLOW}+{xp_ganho} XP{Style.RESET_ALL} ganhos!")

    # Level Up
    if subiu_nivel:
        pausar(0.5)
        print(f"\n  {Fore.YELLOW}{'🌟 LEVEL UP! 🌟':^51}{Style.RESET_ALL}")
        print(f"  {Fore.GREEN}Nível {player.nivel}!{Style.RESET_ALL} Atributos aumentados!")

        habs_novas = [
            h for h in player.habilidades
            if SKILLS_DATABASE.get(h, {}).get("nivel_minimo") == player.nivel
        ]
        for hab in habs_novas:
            print(
                f"  ✨ {Fore.MAGENTA}Nova habilidade desbloqueada: "
                f"{Fore.YELLOW}{hab}{Style.RESET_ALL}!"
            )

    # Drops
    drops = inimigo.calcular_drops()
    if drops:
        print(f"\n  🎁 {Fore.GREEN}Itens encontrados:{Style.RESET_ALL}")
        from inventory import Item, ITEM_DATABASE
        for nome_drop in drops:
            if nome_drop in ITEM_DATABASE:
                dados_item = ITEM_DATABASE[nome_drop].copy()
                item = Item(**dados_item)
                if player.inventario.adicionar(item):
                    print(f"    {item.emoji} {Fore.GREEN}{item.nome}{Style.RESET_ALL} obtido!")
                else:
                    print(f"    {Fore.YELLOW}Inventário cheio! {item.nome} perdido.{Style.RESET_ALL}")

    # Restaurar mana parcialmente
    mana_restaurada = int(player.mana_max * 0.15)
    player.restaurar_mana(mana_restaurada)
    print(f"\n  💧 {Fore.BLUE}+{mana_restaurada} Mana{Style.RESET_ALL} restaurada após a batalha.")
    pausar(1.0)
