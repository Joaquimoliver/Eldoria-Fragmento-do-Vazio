"""
enemies.py - Sistema de Inimigos do Eldoria
Define todos os inimigos com atributos, comportamentos e drops.
"""

import random
from dataclasses import dataclass, field
from typing import Dict, List, Optional, Tuple


@dataclass
class Enemy:
    """
    Representa um inimigo com seus atributos e comportamento de combate.
    """

    nome: str
    emoji: str
    hp_max: int
    hp: int
    ataque: int
    defesa: int
    xp_recompensa: int
    descricao: str
    tipo: str           # normal | elite | boss
    frases: List[str]   # Falas durante o combate

    # Drops de itens (nome_item: chance 0.0–1.0)
    drops: Dict[str, float] = field(default_factory=dict)

    # Estado temporário
    debuff_defesa: int = 0

    def esta_vivo(self) -> bool:
        return self.hp > 0

    def receber_dano(self, dano: int) -> int:
        """Aplica dano considerando defesa e debuffs."""
        reducao = max(0, self.defesa - self.debuff_defesa)
        dano_final = max(1, dano - reducao)
        self.hp = max(0, self.hp - dano_final)
        return dano_final

    def calcular_dano(self) -> Tuple[int, bool]:
        """
        Calcula o dano do ataque inimigo.
        Retorna (dano, foi_critico).
        """
        variacao = random.uniform(0.8, 1.2)
        dano_base = int(self.ataque * variacao)
        critico = random.random() < 0.12
        if critico:
            dano_base = int(dano_base * 1.5)
        return dano_base, critico

    def frase_aleatoria(self) -> str:
        return random.choice(self.frases)

    def calcular_drops(self) -> List[str]:
        """Verifica os drops do inimigo ao morrer."""
        itens_dropados = []
        for item_nome, chance in self.drops.items():
            if random.random() < chance:
                itens_dropados.append(item_nome)
        return itens_dropados

    def barra_hp(self, largura: int = 20) -> str:
        """Retorna uma barra de HP visual."""
        if self.hp_max == 0:
            return "[ VAZIO ]"
        proporcao = self.hp / self.hp_max
        cheio = int(proporcao * largura)
        vazio = largura - cheio
        cor_hp = "🟥" if proporcao < 0.3 else "🟨" if proporcao < 0.6 else "🟩"
        return f"[{'█' * cheio}{'░' * vazio}] {self.hp}/{self.hp_max}"


# ─────────────────────────────────────────
#  Fábrica de Inimigos
# ─────────────────────────────────────────

def criar_goblin() -> Enemy:
    return Enemy(
        nome="Goblin Selvagem",
        emoji="👺",
        hp_max=35,
        hp=35,
        ataque=10,
        defesa=3,
        xp_recompensa=30,
        descricao="Uma criatura pequena e covarde, mas perigosa em bando.",
        tipo="normal",
        frases=[
            "Vou te comer vivo, humano!",
            "*rosna e mostra os dentes*",
            "Esmagá-lo! Esmagá-lo!",
            "Você não pode me derrotar!",
        ],
        drops={
            "Poção de Vida": 0.4,
        },
    )


def criar_goblin_xamã() -> Enemy:
    return Enemy(
        nome="Xamã Goblin",
        emoji="🧙",
        hp_max=45,
        hp=45,
        ataque=14,
        defesa=4,
        xp_recompensa=50,
        descricao="Um goblin que aprendeu magia das sombras. Mais perigoso que seus irmãos.",
        tipo="elite",
        frases=[
            "Os espíritos das trevas te devorarão!",
            "*conjura energia sombria*",
            "Meu feitiço vai maldizê-lo para sempre!",
            "O Vazio me protege!",
        ],
        drops={
            "Poção de Mana": 0.5,
            "Poção de Vida": 0.3,
        },
    )


def criar_orc() -> Enemy:
    return Enemy(
        nome="Orc Guerreiro",
        emoji="👹",
        hp_max=80,
        hp=80,
        ataque=18,
        defesa=10,
        xp_recompensa=70,
        descricao="Um orc brutal com armadura tosca e machado enorme.",
        tipo="normal",
        frases=[
            "RARGH! Orc vai te esmagar!",
            "*bate o machado no chão*",
            "Você é fraco como humano bebê!",
            "Orc não perde nunca!",
        ],
        drops={
            "Poção de Vida": 0.5,
            "Amuleto de Ferro": 0.15,
        },
    )


def criar_orc_capitão() -> Enemy:
    return Enemy(
        nome="Capitão Orc",
        emoji="🗡️",
        hp_max=110,
        hp=110,
        ataque=22,
        defesa=14,
        xp_recompensa=100,
        descricao="Um orc veterano de muitas batalhas. Lidera hordas com brutalidade.",
        tipo="elite",
        frases=[
            "Eu liderei cem batalhas. Você não é nada!",
            "*ruge para intimidar*",
            "Minha armadura foi feita de ossos dos meus inimigos!",
            "Você vai se arrepender de me enfrentar!",
        ],
        drops={
            "Poção de Vida Grande": 0.6,
            "Pedra de Poder": 0.2,
        },
    )


def criar_bruxa_floresta() -> Enemy:
    return Enemy(
        nome="Bruxa da Floresta",
        emoji="🧙‍♀️",
        hp_max=60,
        hp=60,
        ataque=20,
        defesa=5,
        xp_recompensa=80,
        descricao="Uma feiticeira que habita as florestas sombrias de Eldoria.",
        tipo="elite",
        frases=[
            "Eu amaldiçoarei cada osso do seu corpo!",
            "*murmura feitiços antigos*",
            "A floresta obedece minha vontade!",
            "Você perturbou o equilíbrio. Pague o preço!",
        ],
        drops={
            "Poção de Mana": 0.6,
            "Elixir do Vazio": 0.25,
        },
    )


def criar_sombra_vazia() -> Enemy:
    return Enemy(
        nome="Sombra do Vazio",
        emoji="🌑",
        hp_max=90,
        hp=90,
        ataque=25,
        defesa=8,
        xp_recompensa=110,
        descricao="Uma entidade sombria nascida do Fragmento do Vazio. Sua presença gela o sangue.",
        tipo="elite",
        frases=[
            "Você carrega o Fragmento... ele me chama...",
            "*sussurra no vazio*",
            "O Vazio Primordial consome tudo.",
            "Você será absorvido pela escuridão!",
        ],
        drops={
            "Elixir do Vazio": 0.5,
            "Pedra de Poder": 0.3,
        },
    )


def criar_dragao(nivel_jogador: int = 1) -> Enemy:
    """Cria o boss dragão com escalonamento pelo nível do jogador."""
    escala = 1.0 + (nivel_jogador - 1) * 0.1
    hp = int(250 * escala)
    ataque = int(35 * escala)
    defesa = int(20 * escala)

    return Enemy(
        nome="Drakaroth, o Imortal",
        emoji="🐉",
        hp_max=hp,
        hp=hp,
        ataque=ataque,
        defesa=defesa,
        xp_recompensa=300,
        descricao=(
            "O dragão ancestral que dorme sob as ruínas de Vaerath. "
            "Seu sopro de fogo pode destruir cidades inteiras."
        ),
        tipo="boss",
        frases=[
            "ROOOOAAAR! Que ousadia despertar meu sono eterno!",
            "*as chamas saem pelas narinas*",
            "Séculos de batalhas... e você acha que pode me derrotar?",
            "Meu fogo consumirá Eldoria inteira!",
            "Sinto o cheiro do Fragmento em você... interessante.",
            "Nenhum mortal sobreviveu ao meu sopro!",
        ],
        drops={
            "Elixir do Vazio": 1.0,       # Drop garantido
            "Pedra de Poder": 0.7,
            "Poção de Vida Grande": 1.0,
        },
    )


def criar_guardiao_lumen() -> Enemy:
    return Enemy(
        nome="Guardião de Lumen",
        emoji="⚔️",
        hp_max=100,
        hp=100,
        ataque=20,
        defesa=18,
        xp_recompensa=120,
        descricao="Um guerreiro sagrado da Ordem de Lumen. Defende os segredos do Templo.",
        tipo="elite",
        frases=[
            "Em nome da Luz, eu te julgo!",
            "Portador do Vazio! Você não passará!",
            "*brilha com energia sagrada*",
            "A Ordem de Lumen não recua!",
        ],
        drops={
            "Fragmento de Luz": 0.8,
            "Poção de Vida Grande": 0.5,
        },
    )


def criar_adepto_noctra() -> Enemy:
    return Enemy(
        nome="Adepto de Noctra",
        emoji="🌙",
        hp_max=70,
        hp=70,
        ataque=24,
        defesa=6,
        xp_recompensa=90,
        descricao="Um feiticeiro do Círculo de Noctra, mestre de magia proibida.",
        tipo="elite",
        frases=[
            "As sombras te envolverão!",
            "Noctra me deu poder além da compreensão!",
            "*teleporta-se nas sombras*",
            "O Pergaminho das Sombras é nosso por direito!",
        ],
        drops={
            "Pergaminho das Sombras": 0.7,
            "Poção de Mana": 0.5,
        },
    )


# ─────────────────────────────────────────
#  Tabela de Encontros por Zona
# ─────────────────────────────────────────

INIMIGOS_POR_ZONA: Dict[str, List] = {
    "floresta": [criar_goblin, criar_goblin_xamã, criar_bruxa_floresta],
    "planicie": [criar_goblin, criar_orc, criar_orc_capitão],
    "ruinas": [criar_sombra_vazia, criar_orc_capitão, criar_adepto_noctra],
    "templo": [criar_guardiao_lumen, criar_sombra_vazia],
    "covil": [criar_orc, criar_sombra_vazia],
}


def inimigo_aleatorio(zona: str = "floresta", nivel_jogador: int = 1) -> Enemy:
    """Retorna um inimigo aleatório da zona especificada."""
    fabricas = INIMIGOS_POR_ZONA.get(zona, [criar_goblin])
    fabrica = random.choice(fabricas)
    inimigo = fabrica()

    # Leve escalonamento pelo nível do jogador (mínimo)
    if nivel_jogador > 3:
        bonus = (nivel_jogador - 3) * 2
        inimigo.hp_max += bonus * 3
        inimigo.hp = inimigo.hp_max
        inimigo.ataque += bonus
    return inimigo
