"""
player.py - Sistema de Personagem do Eldoria
Gerencia criação, atributos, progressão e habilidades do jogador.
"""

import math
from dataclasses import dataclass, field
from typing import List, Dict, Optional
from inventory import Inventory, Item, ITEM_DATABASE


# ─────────────────────────────────────────
#  Definição das Habilidades por Classe
# ─────────────────────────────────────────

SKILLS_DATABASE: Dict[str, Dict] = {
    # ── Guerreiro ──
    "Golpe Poderoso": {
        "classe": "Guerreiro",
        "custo_mana": 10,
        "descricao": "Um ataque devastador que causa dano massivo.",
        "multiplicador_dano": 2.2,
        "nivel_minimo": 1,
    },
    "Escudo de Ferro": {
        "classe": "Guerreiro",
        "custo_mana": 15,
        "descricao": "Eleva a defesa drasticamente por um turno.",
        "bonus_defesa": 20,
        "nivel_minimo": 3,
    },
    "Fúria Berserk": {
        "classe": "Guerreiro",
        "custo_mana": 25,
        "descricao": "Entra em frenesi, dobrando o ataque mas reduzindo defesa.",
        "multiplicador_dano": 3.0,
        "penalidade_defesa": 10,
        "nivel_minimo": 5,
    },
    # ── Mago ──
    "Bola de Fogo": {
        "classe": "Mago",
        "custo_mana": 20,
        "descricao": "Conjura uma esfera flamejante que abrasa o inimigo.",
        "multiplicador_dano": 2.5,
        "nivel_minimo": 1,
    },
    "Gelo Eterno": {
        "classe": "Mago",
        "custo_mana": 18,
        "descricao": "Congela o inimigo, reduzindo sua velocidade e defesa.",
        "multiplicador_dano": 1.8,
        "debuff_defesa_inimigo": 8,
        "nivel_minimo": 3,
    },
    "Raio Primordial": {
        "classe": "Mago",
        "custo_mana": 35,
        "descricao": "Canaliza a energia do Vazio em um raio devastador.",
        "multiplicador_dano": 4.0,
        "nivel_minimo": 5,
    },
    # ── Arqueiro ──
    "Tiro Certeiro": {
        "classe": "Arqueiro",
        "custo_mana": 8,
        "descricao": "Um disparo preciso com alta chance de crítico.",
        "multiplicador_dano": 1.8,
        "bonus_critico": 30,
        "nivel_minimo": 1,
    },
    "Chuva de Flechas": {
        "classe": "Arqueiro",
        "custo_mana": 22,
        "descricao": "Lança múltiplas flechas causando dano contínuo.",
        "multiplicador_dano": 2.3,
        "nivel_minimo": 3,
    },
    "Flecha do Vazio": {
        "classe": "Arqueiro",
        "custo_mana": 30,
        "descricao": "Uma flecha imbuída com a energia do Fragmento.",
        "multiplicador_dano": 3.5,
        "ignora_defesa": True,
        "nivel_minimo": 5,
    },
}

# Atributos base por classe
CLASS_BASE_STATS: Dict[str, Dict] = {
    "Guerreiro": {
        "hp": 120,
        "ataque": 18,
        "defesa": 15,
        "mana": 40,
        "emoji": "⚔️",
        "descricao": "Mestre do combate corpo a corpo. Alto HP e defesa robusta.",
    },
    "Mago": {
        "hp": 70,
        "ataque": 28,
        "defesa": 7,
        "mana": 100,
        "emoji": "🔮",
        "descricao": "Manipulador de arcanas. Dano devastador com magia poderosa.",
    },
    "Arqueiro": {
        "hp": 90,
        "ataque": 22,
        "defesa": 10,
        "mana": 65,
        "emoji": "🏹",
        "descricao": "Ágil e preciso. Equilíbrio entre ataque, defesa e magia.",
    },
}

# XP necessário por nível (progressão quadrática)
def xp_para_proximo_nivel(nivel: int) -> int:
    return int(100 * (nivel ** 1.5))


@dataclass
class Player:
    """
    Representa o personagem do jogador com todos seus atributos,
    habilidades, inventário e karma.
    """

    nome: str
    classe: str

    # Atributos derivados da classe (preenchidos em __post_init__)
    hp_max: int = 0
    hp: int = 0
    ataque: int = 0
    defesa: int = 0
    mana_max: int = 0
    mana: int = 0

    # Progressão
    nivel: int = 1
    xp: int = 0
    xp_proximo: int = 100

    # Karma: positivo = herói, negativo = vilão
    karma: int = 0

    # Itens e habilidades
    inventario: Inventory = field(default_factory=Inventory)
    habilidades: List[str] = field(default_factory=list)

    # Estado temporário de combate
    defendendo: bool = False
    bonus_defesa_turno: int = 0

    def __post_init__(self):
        """Inicializa atributos baseados na classe escolhida."""
        stats = CLASS_BASE_STATS[self.classe]
        self.hp_max = stats["hp"]
        self.hp = stats["hp"]
        self.ataque = stats["ataque"]
        self.defesa = stats["defesa"]
        self.mana_max = stats["mana"]
        self.mana = stats["mana"]
        self.xp_proximo = xp_para_proximo_nivel(self.nivel)

        # Desbloqueia habilidades de nível 1 da classe
        self._atualizar_habilidades()

        # Item inicial
        pocao_inicial = ITEM_DATABASE["Poção de Vida"].copy()
        pocao_inicial["quantidade"] = 2
        self.inventario.adicionar(Item(**pocao_inicial))

    # ─────────────────────────────────────────
    #  Progressão e Level Up
    # ─────────────────────────────────────────

    def ganhar_xp(self, quantidade: int) -> bool:
        """
        Adiciona XP e verifica level up.
        Retorna True se subiu de nível.
        """
        self.xp += quantidade
        if self.xp >= self.xp_proximo:
            self._level_up()
            return True
        return False

    def _level_up(self):
        """Aumenta o nível e melhora atributos automaticamente."""
        self.nivel += 1
        self.xp -= self.xp_proximo
        self.xp_proximo = xp_para_proximo_nivel(self.nivel)

        # Bônus por classe
        if self.classe == "Guerreiro":
            self.hp_max += 20
            self.ataque += 3
            self.defesa += 4
            self.mana_max += 5
        elif self.classe == "Mago":
            self.hp_max += 10
            self.ataque += 6
            self.defesa += 1
            self.mana_max += 20
        elif self.classe == "Arqueiro":
            self.hp_max += 14
            self.ataque += 5
            self.defesa += 2
            self.mana_max += 10

        # Cura completa ao subir de nível
        self.hp = self.hp_max
        self.mana = self.mana_max

        self._atualizar_habilidades()

    def _atualizar_habilidades(self):
        """Desbloqueia habilidades disponíveis para o nível atual."""
        for nome_hab, dados in SKILLS_DATABASE.items():
            if (dados["classe"] == self.classe
                    and dados["nivel_minimo"] <= self.nivel
                    and nome_hab not in self.habilidades):
                self.habilidades.append(nome_hab)

    # ─────────────────────────────────────────
    #  Karma
    # ─────────────────────────────────────────

    def alterar_karma(self, valor: int):
        """Modifica o karma do personagem."""
        self.karma = max(-100, min(100, self.karma + valor))

    def descricao_karma(self) -> str:
        """Retorna uma descrição textual do karma atual."""
        if self.karma >= 60:
            return "🌟 Herói Lendário"
        elif self.karma >= 30:
            return "😇 Guardião da Luz"
        elif self.karma >= 10:
            return "🕊️  Alma Justa"
        elif self.karma >= -9:
            return "⚖️  Alma Neutra"
        elif self.karma >= -30:
            return "🌑 Caminhante das Sombras"
        elif self.karma >= -60:
            return "😈 Servo do Caos"
        else:
            return "💀 Arauto do Vazio"

    # ─────────────────────────────────────────
    #  Combate helpers
    # ─────────────────────────────────────────

    def esta_vivo(self) -> bool:
        return self.hp > 0

    def receber_dano(self, dano: int) -> int:
        """Aplica dano considerando defesa e estado de defesa."""
        reducao = self.defesa + self.bonus_defesa_turno
        if self.defendendo:
            reducao = int(reducao * 1.5)
        dano_final = max(1, dano - reducao)
        self.hp = max(0, self.hp - dano_final)
        return dano_final

    def restaurar_mana(self, quantidade: int):
        self.mana = min(self.mana_max, self.mana + quantidade)

    def resetar_estado_turno(self):
        """Reseta buffs/debuffs temporários de combate."""
        self.defendendo = False
        self.bonus_defesa_turno = 0

    # ─────────────────────────────────────────
    #  Serialização (para save/load)
    # ─────────────────────────────────────────

    def para_dict(self) -> Dict:
        return {
            "nome": self.nome,
            "classe": self.classe,
            "hp": self.hp,
            "hp_max": self.hp_max,
            "ataque": self.ataque,
            "defesa": self.defesa,
            "mana": self.mana,
            "mana_max": self.mana_max,
            "nivel": self.nivel,
            "xp": self.xp,
            "xp_proximo": self.xp_proximo,
            "karma": self.karma,
            "habilidades": self.habilidades,
            "inventario": self.inventario.para_dict(),
        }

    @classmethod
    def de_dict(cls, dados: Dict) -> "Player":
        """Reconstrói um Player a partir de um dicionário salvo."""
        p = cls(nome=dados["nome"], classe=dados["classe"])
        p.hp = dados["hp"]
        p.hp_max = dados["hp_max"]
        p.ataque = dados["ataque"]
        p.defesa = dados["defesa"]
        p.mana = dados["mana"]
        p.mana_max = dados["mana_max"]
        p.nivel = dados["nivel"]
        p.xp = dados["xp"]
        p.xp_proximo = dados["xp_proximo"]
        p.karma = dados["karma"]
        p.habilidades = dados["habilidades"]
        p.inventario = Inventory.de_dict(dados["inventario"])
        return p

    def __str__(self) -> str:
        emoji = CLASS_BASE_STATS[self.classe]["emoji"]
        return (
            f"{emoji} {self.nome} | {self.classe} | Nível {self.nivel}\n"
            f"  ❤️  HP: {self.hp}/{self.hp_max}  |  💧 Mana: {self.mana}/{self.mana_max}\n"
            f"  ⚔️  Ataque: {self.ataque}  |  🛡️  Defesa: {self.defesa}\n"
            f"  ✨ XP: {self.xp}/{self.xp_proximo}  |  {self.descricao_karma()}"
        )
