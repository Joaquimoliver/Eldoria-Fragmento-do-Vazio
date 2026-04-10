✦ Eldoria: Fragmento do Vazio ✦
Eldoria: Fragmento do Vazio é um RPG de aventura baseado em texto (CLI) desenvolvido em Python. O jogo foca-se numa experiência narrativa rica, com combates por turnos, sistema de progressão de personagem, gestão de inventário e escolhas que moldam o destino do mundo através de um sistema de Karma.

🌌 Sobre o Jogo
Em Eldoria, assume o papel de um Portador que desperta num mundo à beira do colapso. Enfrenta criaturas sombrias, explora ruínas antigas e decide se vais restaurar a luz ou deixar que as sombras consumam tudo.

Principais Características:
Classes de Personagem: Escolhe entre diferentes arquétipos (como Guerreiro ou Mago), cada um com habilidades únicas e atributos específicos.

Combate por Turnos: Sistema estratégico com ataques, habilidades especiais, uso de itens e mecânicas de defesa.

Sistema de Karma: As tuas escolhas narrativas influenciam a tua moralidade, afetando o desenrolar da história e o final do jogo.

Progressão: Ganha XP em combate para subir de nível, aumentar os teus atributos e desbloquear novas habilidades no SKILLS_DATABASE.

Gestão de Inventário: Recolhe poções e itens raros derrotando inimigos ou explorando zonas.

Sistema de Save: Suporte para múltiplos slots de gravação, permitindo continuar a jornada a qualquer momento.

🛠️ Tecnologias Utilizadas
Linguagem: Python 3.x

Bibliotecas:

colorama: Para uma interface de terminal colorida e imersiva.

json: Para persistência de dados (sistema de saves).

dataclasses: Para organização eficiente dos dados de jogadores e inimigos.

🚀 Como Jogar
Pré-requisitos
Certifica-te de que tens o Python instalado no teu sistema. Além disso, é necessário instalar a biblioteca colorama.

Instala as dependências:

Bash
pip install -r requirements.txt
Inicia o jogo:

Bash
python main.py
📁 Estrutura do Projeto
main.py: Ponto de entrada do jogo e gestão de menus principais.

player.py: Define a estrutura do jogador, classes e evolução de níveis.

combat.py: Motor de combate, cálculos de dano e interface de batalha.

story.py: Controla o fluxo narrativo, capítulos e eventos de escolha.

enemies.py: Base de dados de inimigos e lógica de inteligência artificial simples.

inventory.py: Sistema de gestão de itens, consumíveis e equipamentos.

save_system.py: Lógica para ler/escrever ficheiros JSON na pasta /saves.

📖 Exemplo de Jogabilidade
O jogo utiliza um efeito de "digitação" para aumentar a imersão na leitura. Durante o combate, terás opções como:

Atacar: Ataque básico que não consome mana.

Habilidades: Golpes poderosos ou magias (ex: Golpe Poderoso, Bola de Fogo).

Mochila: Uso de consumíveis para recuperar HP ou Mana.

Defender: Reduz o dano recebido no próximo turno do inimigo.

Desenvolvido por: [Joaquim]
Eldoria aguarda o teu retorno, Portador.