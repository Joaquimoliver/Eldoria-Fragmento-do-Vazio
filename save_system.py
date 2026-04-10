"""
save_system.py - Sistema de Save do Eldoria
Gerencia salvamento e carregamento de partidas em JSON.
"""

import json
import os
from datetime import datetime
from typing import Optional, Dict, List

from colorama import Fore, Style, init

init(autoreset=True)

# Diretório e arquivo de save
SAVE_DIR = "saves"
SAVE_FILE = os.path.join(SAVE_DIR, "eldoria_save.json")
MAX_SLOTS = 3


def _garantir_diretorio():
    """Cria o diretório de saves se não existir."""
    if not os.path.exists(SAVE_DIR):
        os.makedirs(SAVE_DIR)


def listar_saves() -> List[Dict]:
    """
    Retorna lista de todos os slots de save disponíveis.
    Slots sem save retornam None nos dados.
    """
    _garantir_diretorio()

    if not os.path.exists(SAVE_FILE):
        return []

    try:
        with open(SAVE_FILE, "r", encoding="utf-8") as f:
            dados = json.load(f)
        return dados.get("slots", [])
    except (json.JSONDecodeError, IOError):
        return []


def salvar_jogo(player, capitulo: int, slot: int = 1) -> bool:
    """
    Salva o progresso do jogo no slot especificado.
    Retorna True em caso de sucesso.
    """
    _garantir_diretorio()

    # Carregar saves existentes
    saves_existentes = {"slots": [{} for _ in range(MAX_SLOTS)]}
    if os.path.exists(SAVE_FILE):
        try:
            with open(SAVE_FILE, "r", encoding="utf-8") as f:
                saves_existentes = json.load(f)
        except (json.JSONDecodeError, IOError):
            pass

    # Garantir que a lista tem tamanho suficiente
    while len(saves_existentes["slots"]) < MAX_SLOTS:
        saves_existentes["slots"].append({})

    # Dados do save
    save_data = {
        "slot": slot,
        "data_hora": datetime.now().strftime("%d/%m/%Y %H:%M"),
        "capitulo": capitulo,
        "player": player.para_dict(),
        "versao": "1.0.0",
    }

    saves_existentes["slots"][slot - 1] = save_data

    try:
        with open(SAVE_FILE, "w", encoding="utf-8") as f:
            json.dump(saves_existentes, f, ensure_ascii=False, indent=2)
        return True
    except IOError as e:
        print(f"  {Fore.RED}Erro ao salvar: {e}{Style.RESET_ALL}")
        return False


def carregar_jogo(slot: int = 1) -> Optional[Dict]:
    """
    Carrega o save do slot especificado.
    Retorna o dicionário de dados ou None se não existir.
    """
    saves = listar_saves()

    if not saves or slot < 1 or slot > len(saves):
        return None

    save = saves[slot - 1]
    if not save:
        return None

    return save


def exibir_slots_save():
    """Exibe todos os slots de save formatados."""
    saves = listar_saves()

    print(f"\n  {Fore.YELLOW}💾 Slots de Save:{Style.RESET_ALL}")
    print(f"  {'─' * 45}")

    for i in range(1, MAX_SLOTS + 1):
        if i <= len(saves) and saves[i - 1]:
            save = saves[i - 1]
            player_data = save.get("player", {})
            nome = player_data.get("nome", "???")
            classe = player_data.get("classe", "???")
            nivel = player_data.get("nivel", 1)
            karma = player_data.get("karma", 0)
            capitulo = save.get("capitulo", 1)
            data_hora = save.get("data_hora", "---")

            karma_icon = "😇" if karma > 20 else "😈" if karma < -20 else "⚖️"

            print(
                f"  {Fore.WHITE}[{i}]{Style.RESET_ALL} "
                f"{Fore.CYAN}{nome}{Style.RESET_ALL} — {classe} Nv.{nivel} "
                f"| Cap.{capitulo} | {karma_icon} Karma: {karma}\n"
                f"      {Fore.WHITE}Salvo em: {data_hora}{Style.RESET_ALL}"
            )
        else:
            print(f"  {Fore.WHITE}[{i}]{Style.RESET_ALL} {Fore.WHITE}--- VAZIO ---{Style.RESET_ALL}")

    print(f"  {'─' * 45}")


def deletar_save(slot: int = 1) -> bool:
    """Deleta o save de um slot específico."""
    if not os.path.exists(SAVE_FILE):
        return False

    try:
        with open(SAVE_FILE, "r", encoding="utf-8") as f:
            dados = json.load(f)

        if "slots" in dados and slot <= len(dados["slots"]):
            dados["slots"][slot - 1] = {}

        with open(SAVE_FILE, "w", encoding="utf-8") as f:
            json.dump(dados, f, ensure_ascii=False, indent=2)
        return True
    except (json.JSONDecodeError, IOError):
        return False


def tem_save() -> bool:
    """Verifica se existe pelo menos um save válido."""
    saves = listar_saves()
    return any(s for s in saves if s)
