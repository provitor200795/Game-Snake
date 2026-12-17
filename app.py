import os
import random
from dataclasses import dataclass, field
from typing import List, Optional, Tuple

import numpy as np
import pandas as pd
import pygame
import streamlit as st

# Suporte opcional a visualização 3D (PyDeck ou Plotly) sem quebrar se ausente
try:
    import pydeck as pdk
    HAS_PYDECK = True
except ImportError:
    HAS_PYDECK = False

try:
    import plotly.graph_objects as go
    HAS_PLOTLY = True
except ImportError:
    HAS_PLOTLY = False


# ==============================================================================
# CONFIGURAÇÕES E CONSTANTES DO JOGO
# ==============================================================================
GRID_COLS = 25
GRID_ROWS = 21
CELL_SIZE = 26
HUD_HEIGHT = 48
WINDOW_WIDTH = GRID_COLS * CELL_SIZE
WINDOW_HEIGHT = GRID_ROWS * CELL_SIZE + HUD_HEIGHT
FPS = 10

SNAKE_PALETTES: List[Tuple[str, Tuple[int, int, int], Tuple[int, int, int]]] = [
    ("Esmeralda", (34, 197, 94), (21, 128, 61)),
    ("Ciano Elétrico", (34, 211, 238), (8, 145, 178)),
    ("Âmbar Solar", (251, 191, 36), (217, 119, 6)),
    ("Ametista", (192, 132, 252), (126, 34, 206)),
    ("Coral Neon", (251, 113, 133), (225, 29, 72)),
]

FRUIT_TYPES: List[Tuple[str, Tuple[int, int, int]]] = [
    ("Maçã", (239, 68, 68)),
    ("Mirtilo", (59, 130, 246)),
    ("Banana", (250, 204, 21)),
    ("Uva", (168, 85, 247)),
    ("Kiwi", (132, 204, 22)),
    ("Laranja", (249, 115, 22)),
]

# Labirinto fixo (1 = parede, 0 = livre). Bordas são paredes.
BASE_MAZE: List[List[int]] = [
    [1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1],
    [1,0,0,0,0,0,0,0,0,0,0,1,0,0,0,0,0,0,0,0,0,0,0,0,1],
    [1,0,1,1,0,1,1,1,0,1,0,1,0,1,0,1,1,1,0,1,1,0,1,0,1],
    [1,0,1,0,0,0,0,0,0,1,0,0,0,1,0,0,0,0,0,0,1,0,1,0,1],
    [1,0,1,0,1,1,0,1,0,1,1,1,0,1,1,1,0,1,0,1,1,0,1,0,1],
    [1,0,0,0,0,0,0,1,0,0,0,0,0,0,0,0,0,1,0,0,0,0,0,0,1],
    [1,0,1,1,0,1,0,1,1,0,1,1,0,1,1,0,1,1,0,1,0,1,1,0,1],
    [1,0,0,0,0,1,0,0,0,0,0,0,0,0,0,0,0,0,0,1,0,0,0,0,1],
    [1,1,1,0,1,1,1,0,1,1,0,1,0,1,0,1,1,0,1,1,1,0,1,1,1],
    [1,0,0,0,0,0,0,0,1,0,0,0,0,0,0,0,1,0,0,0,0,0,0,0,1],
    [1,0,1,1,0,1,1,0,0,0,1,1,0,1,1,0,0,0,1,1,0,1,1,0,1],
    [1,0,0,0,0,0,0,0,1,0,0,0,0,0,0,0,1,0,0,0,0,0,0,0,1],
    [1,1,1,0,1,1,1,0,1,1,0,1,0,1,0,1,1,0,1,1,1,0,1,1,1],
    [1,0,0,0,0,1,0,0,0,0,0,0,0,0,0,0,0,0,0,1,0,0,0,0,1],
    [1,0,1,1,0,1,0,1,1,0,1,1,0,1,1,0,1,1,0,1,0,1,1,0,1],
    [1,0,0,0,0,0,0,1,0,0,0,0,0,0,0,0,0,1,0,0,0,0,0,0,1],
    [1,0,1,0,1,1,0,1,0,1,1,1,0,1,1,1,0,1,0,1,1,0,1,0,1],
    [1,0,1,0,0,0,0,0,0,1,0,0,0,1,0,0,0,0,0,0,1,0,1,0,1],
    [1,0,1,1,0,1,1,1,0,1,0,1,0,1,0,1,1,1,0,1,1,0,1,0,1],
    [1,0,0,0,0,0,0,0,0,0,0,1,0,0,0,0,0,0,0,0,0,0,0,0,1],
    [1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1],
]


@dataclass
class Fruit:
    col: int
    row: int
    name: str
    color: Tuple[int, int, int]


@dataclass
class GameState:
    snake: List[Tuple[int, int]] = field(default_factory=list)
    direction: Tuple[int, int] = (1, 0)
    next_direction: Tuple[int, int] = (1, 0)
    palette_idx: int = 0
    score: int = 0
    fruits: List[Fruit] = field(default_factory=list)
    game_over: bool = False
    death_reason: str = ""
    steps: int = 0

    def reset(self, keep_palette: bool = True) -> None:
        p_idx = self.palette_idx if keep_palette else 0
        self.snake = [(12, 9), (11, 9), (10, 9)]
        self.direction = (1, 0)
        self.next_direction = (1, 0)
        self.palette_idx = p_idx
        self.score = 0
        self.fruits = []
        self.game_over = False
        self.death_reason = ""
        self.steps = 0
        self.ensure_fruits(count=3)

    def cycle_color(self) -> None:
        self.palette_idx = (self.palette_idx + 1) % len(SNAKE_PALETTES)

    @property
    def palette_name(self) -> str:
        return SNAKE_PALETTES[self.palette_idx][0]

    @property
    def head_color(self) -> Tuple[int, int, int]:
        return SNAKE_PALETTES[self.palette_idx][1]

    @property
    def body_color(self) -> Tuple[int, int, int]:
        return SNAKE_PALETTES[self.palette_idx][2]

    def is_wall(self, col: int, row: int) -> bool:
        if row < 0 or row >= GRID_ROWS or col < 0 or col >= GRID_COLS:
            return True
        return BASE_MAZE[row][col] == 1

    def occupied_cells(self) -> set:
        occ = set(self.snake)
        for f in self.fruits:
            occ.add((f.col, f.row))
        return occ

    def spawn_fruit(self) -> Optional[Fruit]:
        occ = self.occupied_cells()
        free_cells = [
            (c, r)
            for r in range(GRID_ROWS)
            for c in range(GRID_COLS)
            if not self.is_wall(c, r) and (c, r) not in occ
        ]
        if not free_cells:
            return None
        col, row = random.choice(free_cells)
        name, color = random.choice(FRUIT_TYPES)
        return Fruit(col=col, row=row, name=name, color=color)

    def ensure_fruits(self, count: int = 3) -> None:
        while len(self.fruits) < count:
            f = self.spawn_fruit()
            if f is None:
                break
            self.fruits.append(f)

    def queue_direction(self, dx: int, dy: int) -> None:
        # Evita inversão direta de 180 graus sobre o próprio pescoço
        if (dx, dy) != (-self.direction[0], -self.direction[1]):
            self.next_direction = (dx, dy)

    def step(self) -> None:
        if self.game_over:
            return

        self.direction = self.next_direction
        head_c, head_r = self.snake[0]
        new_c = head_c + self.direction[0]
        new_r = head_r + self.direction[1]

        # Se bater em parede do labirinto, desvia ou bloqueia sem encerrar por colisão própria
        # (Regra solicitada: "quando colidir com ela mesma o jogo se encerra")
        if self.is_wall(new_c, new_r):
            # Tenta deslizar perpendicularmente se possível, senão aguarda nova direção
            perp_options = [
                (self.direction[1], self.direction[0]),
                (-self.direction[1], -self.direction[0]),
            ]
            moved = False
            for pdx, pdy in perp_options:
                tc, tr = head_c + pdx, head_r + pdy
                if not self.is_wall(tc, tr) and (tc, tr) not in self.snake[:-1]:
                    self.direction = (pdx, pdy)
                    self.next_direction = (pdx, pdy)
                    new_c, new_r = tc, tr
                    moved = True
                    break
            if not moved:
                return

        new_head = (new_c, new_r)

        # Verifica se vai comer fruta
        eaten_fruit: Optional[Fruit] = None
        for f in self.fruits:
            if (f.col, f.row) == new_head:
                eaten_fruit = f
                break

        will_grow = eaten_fruit is not None
        body_to_check = self.snake if will_grow else self.snake[:-1]

        # Colisão com a própria cobrinha encerra o jogo
        if new_head in body_to_check:
            self.game_over = True
            self.death_reason = "A cobrinha colidiu com o próprio corpo!"
            return

        self.snake.insert(0, new_head)
        self.steps += 1

        if eaten_fruit is not None:
            self.score += 1
            self.fruits.remove(eaten_fruit)
            self.ensure_fruits(count=3)
        else:
            self.snake.pop()


def build_3d_dataframe(state: GameState) -> pd.DataFrame:
    """Gera um DataFrame Pandas com coordenadas 3D (X, Y, Z/Altura) de paredes, cobrinha e frutas."""
    rows = []
    for r in range(GRID_ROWS):
        for c in range(GRID_COLS):
            if state.is_wall(c, r):
                rows.append({
                    "col": c,
                    "row": r,
                    "z_altura": 2.5,
                    "tipo": "Labirinto (Parede)",
                    "detalhe": "Bloqueio",
                })

    for idx, (c, r) in enumerate(state.snake):
        is_head = idx == 0
        rows.append({
            "col": c,
            "row": r,
            "z_altura": 1.6 if is_head else 1.0,
            "tipo": "Cobrinha (Cabeça)" if is_head else "Cobrinha (Corpo)",
            "detalhe": f"{state.palette_name} #{idx + 1}",
        })

    for f in state.fruits:
        rows.append({
            "col": f.col,
            "row": f.row,
            "z_altura": 1.3,
            "tipo": "Fruta",
            "detalhe": f.name,
        })

    return pd.DataFrame(rows)


def render_pygame_window(state: GameState) -> None:
    """Executa o loop interativo do Pygame com setas, tecla A (cor) e tecla B (reiniciar)."""
    os.environ.setdefault("SDL_VIDEO_WINDOW_POS", "80,80")
    pygame.init()
    pygame.display.set_caption("Labirinto das Cobrinhas — Setas: Mover | A: Cor | B: Reiniciar")
    screen = pygame.display.set_mode((WINDOW_WIDTH, WINDOW_HEIGHT))
    clock = pygame.time.Clock()
    font_hud = pygame.font.SysFont("arial", 18, bold=True)
    font_over = pygame.font.SysFont("arial", 28, bold=True)
    font_sub = pygame.font.SysFont("arial", 16, bold=False)

    running = True
    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_UP:
                    state.queue_direction(0, -1)
                elif event.key == pygame.K_DOWN:
                    state.queue_direction(0, 1)
                elif event.key == pygame.K_LEFT:
                    state.queue_direction(-1, 0)
                elif event.key == pygame.K_RIGHT:
                    state.queue_direction(1, 0)
                elif event.key == pygame.K_a:
                    state.cycle_color()
                elif event.key == pygame.K_b:
                    state.reset(keep_palette=True)

        state.step()

        # Fundo e HUD superior
        screen.fill((15, 23, 42))
        pygame.draw.rect(screen, (30, 41, 59), (0, 0, WINDOW_WIDTH, HUD_HEIGHT))
        hud_text = (
            f"Placar: {state.score}   |   Cor [A]: {state.palette_name}   |   "
            f"Tamanho: {len(state.snake)}   |   Reiniciar [B]"
        )
        screen.blit(font_hud.render(hud_text, True, (248, 250, 252)), (14, 13))

        # Desenho do labirinto e pisos
        for r in range(GRID_ROWS):
            for c in range(GRID_COLS):
                rect = pygame.Rect(
                    c * CELL_SIZE,
                    HUD_HEIGHT + r * CELL_SIZE,
                    CELL_SIZE,
                    CELL_SIZE,
                )
                if state.is_wall(c, r):
                    pygame.draw.rect(screen, (51, 65, 85), rect)
                    pygame.draw.rect(screen, (71, 85, 105), rect, 1)
                else:
                    pygame.draw.rect(screen, (15, 23, 42), rect)
                    pygame.draw.rect(screen, (23, 33, 54), rect, 1)

        # Desenho das frutas variadas
        for f in state.fruits:
            cx = f.col * CELL_SIZE + CELL_SIZE // 2
            cy = HUD_HEIGHT + f.row * CELL_SIZE + CELL_SIZE // 2
            radius = CELL_SIZE // 2 - 3
            pygame.draw.circle(screen, f.color, (cx, cy), radius)
            pygame.draw.circle(screen, (255, 255, 255), (cx - 3, cy - 3), 2)

        # Desenho da cobrinha
        for idx, (c, r) in enumerate(state.snake):
            seg_rect = pygame.Rect(
                c * CELL_SIZE + 2,
                HUD_HEIGHT + r * CELL_SIZE + 2,
                CELL_SIZE - 4,
                CELL_SIZE - 4,
            )
            color = state.head_color if idx == 0 else state.body_color
            pygame.draw.rect(screen, color, seg_rect, border_radius=6)

        # Overlay de Fim de Jogo
        if state.game_over:
            overlay = pygame.Surface((WINDOW_WIDTH, WINDOW_HEIGHT - HUD_HEIGHT), pygame.SRCALPHA)
            overlay.fill((15, 23, 42, 200))
            screen.blit(overlay, (0, HUD_HEIGHT))

            msg_over = font_over.render("FIM DE JOGO", True, (248, 113, 113))
            msg_reason = font_sub.render(state.death_reason, True, (226, 232, 240))
            msg_score = font_sub.render(f"Pontuação final: {state.score}", True, (250, 204, 21))
            msg_restart = font_sub.render(
                "Pressione [B] na janela ou clique em Reiniciar no painel",
                True,
                (148, 163, 184),
            )

            center_y = HUD_HEIGHT + (WINDOW_HEIGHT - HUD_HEIGHT) // 2
            screen.blit(msg_over, msg_over.get_rect(center=(WINDOW_WIDTH // 2, center_y - 45)))
            screen.blit(msg_reason, msg_reason.get_rect(center=(WINDOW_WIDTH // 2, center_y - 10)))
            screen.blit(msg_score, msg_score.get_rect(center=(WINDOW_WIDTH // 2, center_y + 18)))
            screen.blit(msg_restart, msg_restart.get_rect(center=(WINDOW_WIDTH // 2, center_y + 48)))

        pygame.display.flip()
        clock.tick(FPS)

    pygame.quit()


# ==============================================================================
# INTERFACE STREAMLIT + PANDAS + VISUALIZAÇÃO 3D
# ==============================================================================
def main() -> None:
    st.set_page_config(
        page_title="Labirinto das Cobrinhas (Streamlit + Pygame + 3D)",
        page_icon="🐍",
        layout="wide",
    )

    if "game_state" not in st.session_state:
        gs = GameState()
        gs.reset(keep_palette=False)
        st.session_state.game_state = gs

    state: GameState = st.session_state.game_state

    st.title("🐍 Labirinto das Cobrinhas")
    st.caption(
        "Controles na janela Pygame: **Setas** movimentam a cobrinha | "
        "**Tecla A** troca a cor da cobrinha | **Tecla B** reinicia o jogo."
    )

    # Placar e controles principais no Streamlit
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Placar", f"{state.score} pts")
    c2.metric("Tamanho da Cobrinha", len(state.snake))
    c3.metric("Cor Atual [A]", state.palette_name)
    c4.metric("Status", "FIM DE JOGO" if state.game_over else "Em andamento")

    btn_col1, btn_col2, btn_col3 = st.columns([1, 1, 2])
    with btn_col1:
        if st.button("🔄 Reiniciar", type="primary", use_container_width=True):
            state.reset(keep_palette=True)
            st.rerun()
    with btn_col2:
        if st.button("🎨 Trocar Cor [A]", use_container_width=True):
            state.cycle_color()
            st.rerun()
    with btn_col3:
        launch_pygame = st.button("🎮 Abrir Janela Interativa (Pygame)", use_container_width=True)

    if state.game_over:
        st.error(f"**FIM DE JOGO** — {state.death_reason} Pontuação: **{state.score}**.")
        if st.button("🔁 Reiniciar Agora", key="restart_game_over", type="primary"):
            state.reset(keep_palette=True)
            st.rerun()

    # Frutas ativas no labirinto
    st.subheader("🍓 Frutas Variadas no Labirinto")
    if state.fruits:
        df_fruits = pd.DataFrame([
            {"Fruta": f.name, "Coluna (X)": f.col, "Linha (Y)": f.row, "Valor": "1 pt"}
            for f in state.fruits
        ])
        st.dataframe(df_fruits, use_container_width=True, hide_index=True)

    # Visualização 3D com Pandas + coordenadas espaciais
    st.subheader("🧊 Mapa 3D do Labirinto (Pandas 3D)")
    df_3d = build_3d_dataframe(state)

    if HAS_PLOTLY and not df_3d.empty:
        color_map = {
            "Labirinto (Parede)": "#475569",
            "Cobrinha (Cabeça)": "#22c55e",
            "Cobrinha (Corpo)": "#16a34a",
            "Fruta": "#f97316",
        }
        fig = go.Figure()
        for tipo, grupo in df_3d.groupby("tipo"):
            fig.add_trace(
                go.Scatter3d(
                    x=grupo["col"],
                    y=grupo["row"],
                    z=grupo["z_altura"],
                    mode="markers",
                    name=tipo,
                    text=grupo["detalhe"],
                    marker=dict(
                        size=9 if "Cobrinha" in tipo or "Fruta" in tipo else 6,
                        color=color_map.get(tipo, "#38bdf8"),
                        opacity=0.9,
                    ),
                )
            )
        fig.update_layout(
            scene=dict(
                xaxis_title="X (Coluna)",
                yaxis_title="Y (Linha)",
                zaxis_title="Z (Altura 3D)",
            ),
            height=420,
            margin=dict(l=0, r=0, b=0, t=20),
        )
        st.plotly_chart(fig, use_container_width=True)
    elif HAS_PYDECK and not df_3d.empty:
        # Projeção em coordenadas locais escaladas para ColumnLayer 3D do PyDeck
        df_deck = df_3d.copy()
        df_deck["lon"] = -47.458 + df_deck["col"] * 0.0002
        df_deck["lat"] = -23.501 - df_deck["row"] * 0.0002
        df_deck["elev"] = df_deck["z_altura"] * 25.0
        layer = pdk.Layer(
            "ColumnLayer",
            data=df_deck,
            get_position=["lon", "lat"],
            get_elevation="elev",
            radius=8,
            pickable=True,
            auto_highlight=True,
        )
        view = pdk.ViewState(latitude=-23.503, longitude=-47.455, zoom=15, pitch=50)
        st.pydeck_chart(pdk.Deck(layers=[layer], initial_view_state=view))
    else:
        st.dataframe(df_3d.head(30), use_container_width=True, hide_index=True)

    # Se o usuário clicou para abrir a janela Pygame local
    if launch_pygame:
        try:
            render_pygame_window(state)
            st.rerun()
        except pygame.error as exc:
            st.warning(
                f"Não foi possível abrir a janela gráfica do Pygame neste ambiente ({exc}). "
                "Execute localmente em um computador com interface gráfica para jogar com setas, A e B."
            )


if __name__ == "__main__":
    main()
