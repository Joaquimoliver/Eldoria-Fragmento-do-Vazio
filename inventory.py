"""
inventory.py - Sistema de Inventário do Eldoria
Gerencia itens, uso e capacidade do inventário do jogador.
"""

from dataclasses import dataclass, field
from typing import Dict, List, Optional


# ─────────────────────────────────────────
#  Banco de Dados de Itens
# ─────────────────────────────────────────

ITEM_DATABASE: Dict[str, Dict] = {
    "Poção de Vida": {
        "nome": "Poção de Vida",
        "tipo": "consumivel",
        "emoji": "🧪",
        "descricao": "Restaura 40 HP.",
        "efeito": {"hp": 40},
        "quantidade": 1,
    },
    "Poção de Vida Grande": {
        "nome": "Poção de Vida Grande",
        "tipo": "consumivel",
        "emoji": "🍶",
        "descricao": "Restaura 80 HP.",
        "efeito": {"hp": 80},
        "quantidade": 1,
    },
    "Poção de Mana": {
        "nome": "Poção de Mana",
        "tipo": "consumivel",
        "emoji": "💠",
        "descricao": "Restaura 30 de Mana.",
        "efeito": {"mana": 30},
        "quantidade": 1,
    },
    "Elixir do Vazio": {
        "nome": "Elixir do Vazio",
        "tipo": "consumivel",
        "emoji": "🌀",
        "descricao": "Restaura 60 HP e 40 Mana.",
        "efeito": {"hp": 60, "mana": 40},
        "quantidade": 1,
    },
    "Amuleto de Ferro": {
        "nome": "Amuleto de Ferro",
        "tipo": "passivo",
        "emoji": "🔮",
        "descricao": "Amuleto que concede +5 de defesa permanentemente.",
        "efeito": {"defesa": 5},
        "quantidade": 1,
    },
    "Pedra de Poder": {
        "nome": "Pedra de Poder",
        "tipo": "passivo",
        "emoji": "💎",
        "descricao": "Cristal raro que aumenta o ataque em +8.",
        "efeito": {"ataque": 8},
        "quantidade": 1,
    },
    "Fragmento de Luz": {
        "nome": "Fragmento de Luz",
        "tipo": "quest",
        "emoji": "✨",
        "descricao": "Um fragmento sagrado da Ordem de Lumen.",
        "efeito": {},
        "quantidade": 1,
    },
    "Pergaminho das Sombras": {
        "nome": "Pergaminho das Sombras",
        "tipo": "quest",
        "emoji": "📜",
        "descricao": "Contém segredos do Círculo de Noctra.",
        "efeito": {},
        "quantidade": 1,
    },
}


@dataclass
class Item:
    """Representa um item no inventário."""
    nome: str
    tipo: str          # consumivel | passivo | quest
    emoji: str
    descricao: str
    efeito: Dict
    quantidade: int = 1

    def para_dict(self) -> Dict:
        return {
            "nome": self.nome,
            "tipo": self.tipo,
            "emoji": self.emoji,
            "descricao": self.descricao,
            "efeito": self.efeito,
            "quantidade": self.quantidade,
        }

    @classmethod
    def de_dict(cls, dados: Dict) -> "Item":
        return cls(**dados)

    def __str__(self) -> str:
        return f"{self.emoji} {self.nome} (x{self.quantidade}) — {self.descricao}"


class Inventory:
    """
    Gerencia a lista de itens do jogador.
    Itens empilháveis (mesmo nome) têm quantidade somada.
    """

    CAPACIDADE_MAX = 20

    def __init__(self):
        self.itens: List[Item] = []

    def adicionar(self, item: Item) -> bool:
        """Adiciona ou empilha um item. Retorna False se inventário cheio."""
        # Verificar se já existe o item (empilhar)
        for i in self.itens:
            if i.nome == item.nome:
                i.quantidade += item.quantidade
                return True

        if len(self.itens) >= self.CAPACIDADE_MAX:
            return False

        self.itens.append(item)
        return True

    def remover(self, nome_item: str, quantidade: int = 1) -> bool:
        """Remove uma quantidade do item. Retorna False se não encontrado."""
        for i, item in enumerate(self.itens):
            if item.nome == nome_item:
                if item.quantidade <= quantidade:
                    self.itens.pop(i)
                else:
                    item.quantidade -= quantidade
                return True
        return False

    def tem_item(self, nome_item: str) -> bool:
        return any(i.nome == nome_item for i in self.itens)

    def get_item(self, nome_item: str) -> Optional[Item]:
        for item in self.itens:
            if item.nome == nome_item:
                return item
        return None

    def usar_item(self, nome_item: str, player) -> str:
        """
        Aplica o efeito de um item consumível no player.
        Retorna mensagem do resultado.
        """
        item = self.get_item(nome_item)
        if not item:
            return f"❌ Item '{nome_item}' não encontrado."

        if item.tipo == "quest":
            return f"📜 {item.nome} é um item de missão e não pode ser usado."

        if item.tipo == "passivo":
            # Itens passivos aplicam bônus permanentes
            for atributo, valor in item.efeito.items():
                if hasattr(player, atributo):
                    setattr(player, atributo, getattr(player, atributo) + valor)
                    if atributo in ("hp_max",):
                        player.hp = min(player.hp + valor, player.hp_max)
            self.remover(nome_item)
            return f"✨ {item.emoji} {item.nome} usado! Bônus permanente aplicado."

        # Consumível
        mensagens = []
        for atributo, valor in item.efeito.items():
            if atributo == "hp":
                cura_real = min(valor, player.hp_max - player.hp)
                player.hp = min(player.hp_max, player.hp + valor)
                mensagens.append(f"+{cura_real} HP")
            elif atributo == "mana":
                mana_real = min(valor, player.mana_max - player.mana)
                player.mana = min(player.mana_max, player.mana + valor)
                mensagens.append(f"+{mana_real} Mana")

        self.remover(nome_item)
        resultado = " | ".join(mensagens) if mensagens else "Nenhum efeito."
        return f"✅ {item.emoji} {item.nome} usado! {resultado}"

    def consumiveis(self) -> List[Item]:
        """Retorna apenas itens consumíveis."""
        return [i for i in self.itens if i.tipo == "consumivel"]

    def esta_vazio(self) -> bool:
        return len(self.itens) == 0

    def para_dict(self) -> Dict:
        return {"itens": [i.para_dict() for i in self.itens]}

    @classmethod
    def de_dict(cls, dados: Dict) -> "Inventory":
        inv = cls()
        for item_dados in dados.get("itens", []):
            inv.itens.append(Item.de_dict(item_dados))
        return inv

    def __str__(self) -> str:
        if self.esta_vazio():
            return "  📦 Inventário vazio."
        return "\n".join(f"  {i+1}. {str(item)}" for i, item in enumerate(self.itens))
