import os
import random
from dataclasses import dataclass, field
from typing import List, Optional, Tuple

import pandas as pd
import streamlit as st

try:
    import pygame
    HAS_PYGAME = True
except ImportError:
    HAS_PYGAME = False

try:
    import plotly.graph_objects as go
    HAS_PLOTLY = True
except ImportError:
    HAS_PLOTLY = False


GRID_COLS = 20
GRID_ROWS = 16
CELL_SIZE = 28
HUD_HEIGHT = 48
FPS = 10

PALETTES: List[Tuple[str, str, str, Tuple[int, int, int], Tuple[int, int, int]]] = [
    ("Esmeralda", "#22c55e", "#15803d", (34, 197, 94), (21, 128, 61)),
    ("Ciano", "#22d3ee", "#0891b2", (34, 211, 238), (8, 145, 178)),
    ("Âmbar", "#fbbf24", "#d97706", (251, 191, 36), (217, 119, 6)),
    ("Ametista", "#c084fc", "#7e22ce", (192, 132, 252), (126, 34, 206)),
    ("Coral", "#fb7185", "#e11d48", (251, 113, 133), (225, 29, 72)),
]

FRUITS: List[Tuple[str, str, Tuple[int, int, int]]] = [
    ("Maçã", "#ef4444", (239, 68, 68)),
    ("Mirtilo", "#3b82f6", (59, 130, 246)),
    ("Banana", "#eab308", (234, 179, 8)),
    ("Uva", "#a855f7", (168, 85, 247)),
    ("Kiwi", "#84cc16", (132, 204, 22)),
    ("Laranja", "#f97316", (249, 115, 22)),
]


@dataclass
class Fruit:
    col: int
    row: int
    name: str
    hex_color: str
    rgb_color: Tuple[int, int, int]


@dataclass
class SnakeState:
    snake: List[Tuple[int, int]] = field(default_factory=list)
    direction: Tuple[int, int] = (1, 0)
    palette_idx: int = 0
    score: int = 0
    fruits: List[Fruit] = field(default_factory=list)
    game_over: bool = False
    death_reason: str = ""

    def reset(self, keep_palette: bool = True) -> None:
        p_idx = self.palette_idx if keep_palette else 0
        mid_c = GRID_COLS // 2
        mid_r = GRID_ROWS // 2
        self.snake = [(mid_c, mid_r), (mid_c - 1, mid_r), (mid_c - 2, mid_r)]
        self.direction = (1, 0)
        self.palette_idx = p_idx
        self.score = 0
        self.fruits = []
        self.game_over = False
        self.death_reason = ""
        self.ensure_fruits(3)

    def cycle_color(self) -> None:
        self.palette_idx = (self.palette_idx + 1) % len(PALETTES)

    @property
    def palette_name(self) -> str:
        return PALETTES[self.palette_idx][0]

    @property
    def head_hex(self) -> str:
        return PALETTES[self.palette_idx][1]

    @property
    def body_hex(self) -> str:
        return PALETTES[self.palette_idx][2]

    @property
    def head_rgb(self) -> Tuple[int, int, int]:
        return PALETTES[self.palette_idx][3]

    @property
    def body_rgb(self) -> Tuple[int, int, int]:
        return PALETTES[self.palette_idx][4]

    def set_direction(self, dx: int, dy: int) -> None:
        if (dx, dy) != (-self.direction[0], -self.direction[1]):
            self.direction = (dx, dy)

    def ensure_fruits(self, count: int = 3) -> None:
        occupied = set(self.snake) | {(f.col, f.row) for f in self.fruits}
        free = [
            (c, r)
            for r in range(GRID_ROWS)
            for c in range(GRID_COLS)
            if (c, r) not in occupied
        ]
        random.shuffle(free)
        while len(self.fruits) < count and free:
            c, r = free.pop()
            name, hex_c, rgb_c = random.choice(FRUITS)
            self.fruits.append(Fruit(col=c, row=r, name=name, hex_color=hex_c, rgb_color=rgb_c))

    def step(self) -> None:
        if self.game_over:
            return

        head_c, head_r = self.snake[0]
        new_c = (head_c + self.direction[0]) % GRID_COLS
        new_r = (head_r + self.direction[1]) % GRID_ROWS
        new_head = (new_c, new_r)

        eaten: Optional[Fruit] = None
        for f in self.fruits:
            if (f.col, f.row) == new_head:
                eaten = f
                break

        body_check = self.snake if eaten is not None else self.snake[:-1]
        if new_head in body_check:
            self.game_over = True
            self.death_reason = "A cobrinha colidiu com o próprio corpo!"
            return

        self.snake.insert(0, new_head)
        if eaten is not None:
            self.score += 1
            self.fruits.remove(eaten)
            self.ensure_fruits(3)
        else:
            self.snake.pop()


def build_board_html(state: SnakeState) -> str:
    fruit_map = {(f.col, f.row): f for f in state.fruits}
    snake_set = set(state.snake)
    head = state.snake[0] if state.snake else (-1, -1)

    cells_html: List[str] = []
    for r in range(GRID_ROWS):
        for c in range(GRID_COLS):
            bg = "#0f172a"
            content = ""
            if (c, r) == head:
                bg = state.head_hex
                content = "●"
            elif (c, r) in snake_set:
                bg = state.body_hex
            elif (c, r) in fruit_map:
                f = fruit_map[(c, r)]
                content = f"<span style='color:{f.hex_color};font-size:16px;'>◆</span>"

            cells_html.append(
                f"<div style='width:24px;height:24px;background:{bg};border:1px solid #1e293b;"
                f"display:flex;align-items:center;justify-content:center;color:#ffffff;"
                f"font-size:12px;border-radius:4px;'>{content}</div>"
            )

    grid_style = (
        f"display:grid;grid-template-columns:repeat({GRID_COLS}, 24px);"
        f"gap:1px;background:#1e293b;padding:6px;border-radius:8px;width:fit-content;"
    )
    return f"<div style='{grid_style}'>{''.join(cells_html)}</div>"


def build_3d_df(state: SnakeState) -> pd.DataFrame:
    rows = []
    for idx, (c, r) in enumerate(state.snake):
        rows.append({
            "X": c,
            "Y": r,
            "Z": 1.6 if idx == 0 else 1.0,
            "Elemento": "Cabeça" if idx == 0 else "Corpo",
            "Detalhe": state.palette_name,
        })
    for f in state.fruits:
        rows.append({
            "X": f.col,
            "Y": f.row,
            "Z": 1.3,
            "Elemento": "Fruta",
            "Detalhe": f.name,
        })
    return pd.DataFrame(rows)


def launch_local_pygame(state: SnakeState) -> None:
    if not HAS_PYGAME:
        st.error("A biblioteca `pygame` não está instalada neste ambiente.")
        return

    try:
        pygame.init()
        width = GRID_COLS * CELL_SIZE
        height = GRID_ROWS * CELL_SIZE + HUD_HEIGHT
        pygame.display.set_caption("Jogo da Cobrinha — Setas: Mover | A: Cor | B: Reiniciar")
        screen = pygame.display.set_mode((width, height))
        clock = pygame.time.Clock()
        font = pygame.font.SysFont("arial", 18, bold=True)

        running = True
        while running:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    running = False
                elif event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_UP:
                        state.set_direction(0, -1)
                    elif event.key == pygame.K_DOWN:
                        state.set_direction(0, 1)
                    elif event.key == pygame.K_LEFT:
                        state.set_direction(-1, 0)
                    elif event.key == pygame.K_RIGHT:
                        state.set_direction(1, 0)
                    elif event.key == pygame.K_a:
                        state.cycle_color()
                    elif event.key == pygame.K_b:
                        state.reset(keep_palette=True)

            state.step()
            screen.fill((15, 23, 42))
            pygame.draw.rect(screen, (30, 41, 59), (0, 0, width, HUD_HEIGHT))
            hud = f"Placar: {state.score} | Cor [A]: {state.palette_name} | Reiniciar [B]"
            screen.blit(font.render(hud, True, (248, 250, 252)), (12, 14))

            for f in state.fruits:
                cx = f.col * CELL_SIZE + CELL_SIZE // 2
                cy = HUD_HEIGHT + f.row * CELL_SIZE + CELL_SIZE // 2
                pygame.draw.circle(screen, f.rgb_color, (cx, cy), CELL_SIZE // 2 - 4)

            for idx, (c, r) in enumerate(state.snake):
                rect = pygame.Rect(
                    c * CELL_SIZE + 2,
                    HUD_HEIGHT + r * CELL_SIZE + 2,
                    CELL_SIZE - 4,
                    CELL_SIZE - 4,
                )
                pygame.draw.rect(screen, state.head_rgb if idx == 0 else state.body_rgb, rect, border_radius=5)

            if state.game_over:
                msg = font.render(f"FIM DE JOGO! Pontos: {state.score} — Pressione [B]", True, (248, 113, 113))
                screen.blit(msg, (width // 2 - msg.get_width() // 2, height // 2))

            pygame.display.flip()
            clock.tick(FPS)

        pygame.quit()
    except pygame.error as exc:
        st.warning(
            f"Sem interface gráfica disponível neste servidor ({exc}). "
            "Usa os controlos na página web ou executa localmente no teu computador."
        )


def main() -> None:
    st.set_page_config(page_title="Jogo da Cobrinha", page_icon="🐍", layout="wide")

    if "snake_state" not in st.session_state:
        st.session_state.snake_state = SnakeState()
        st.session_state.snake_state.reset(keep_palette=False)

    state: SnakeState = st.session_state.snake_state

    st.title("🐍 Jogo da Cobrinha")
    st.caption(
        "Na janela Pygame local: **Setas** movem | **A** troca a cor | **B** reinicia. "
        "Na web: usa os botões de movimento, **Cor (A)** e **Reiniciar (B)**."
    )

    m1, m2, m3, m4 = st.columns(4)
    m1.metric("Placar", f"{state.score} pts")
    m2.metric("Tamanho", len(state.snake))
    m3.metric("Cor Atual [A]", state.palette_name)
    m4.metric("Estado", "Fim de Jogo" if state.game_over else "Ativo")

    c_btn1, c_btn2, c_btn3, c_btn4 = st.columns(4)
    with c_btn1:
        if st.button("Passo (Avançar)", type="primary", use_container_width=True):
            state.step()
            st.rerun()
    with c_btn2:
        if st.button("Cor [A]", use_container_width=True):
            state.cycle_color()
            st.rerun()
    with c_btn3:
        if st.button("Reiniciar [B]", use_container_width=True):
            state.reset(keep_palette=True)
            st.rerun()
    with c_btn4:
        open_pg = st.button("Abrir Pygame (Local)", use_container_width=True)

    if state.game_over:
        st.error(f"**Fim de Jogo** — {state.death_reason} Pontuação: **{state.score}**.")
        if st.button("Reiniciar Jogo", key="btn_gameover_restart", type="primary"):
            state.reset(keep_palette=True)
            st.rerun()

    col_board, col_pad = st.columns([2, 1])
    with col_board:
        st.markdown(build_board_html(state), unsafe_allow_html=True)

    with col_pad:
        st.markdown("**Direção (Setas)**")
        _, u_col, _ = st.columns(3)
        with u_col:
            if st.button("↑", use_container_width=True):
                state.set_direction(0, -1)
                state.step()
                st.rerun()
        l_col, d_col, r_col = st.columns(3)
        with l_col:
            if st.button("←", use_container_width=True):
                state.set_direction(-1, 0)
                state.step()
                st.rerun()
        with d_col:
            if st.button("↓", use_container_width=True):
                state.set_direction(0, 1)
                state.step()
                st.rerun()
        with r_col:
            if st.button("→", use_container_width=True):
                state.set_direction(1, 0)
                state.step()
                st.rerun()

        st.markdown("**Frutas Variadas (1 pt cada)**")
        df_fruits = pd.DataFrame([{"Fruta": f.name, "X": f.col, "Y": f.row} for f in state.fruits])
        st.dataframe(df_fruits, hide_index=True, use_container_width=True)

    df_3d = build_3d_df(state)
    if HAS_PLOTLY and not df_3d.empty:
        fig = go.Figure(
            data=[
                go.Scatter3d(
                    x=df_3d["X"],
                    y=df_3d["Y"],
                    z=df_3d["Z"],
                    mode="markers",
                    text=df_3d["Elemento"] + " - " + df_3d["Detalhe"],
                    marker=dict(size=8),
                )
            ]
        )
        fig.update_layout(height=320, margin=dict(l=0, r=0, b=0, t=10))
        st.plotly_chart(fig, use_container_width=True)

    if open_pg:
        launch_local_pygame(state)
        st.rerun()


if __name__ == "__main__":
    main()
