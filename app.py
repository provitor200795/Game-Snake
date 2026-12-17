import os
import random
from dataclasses import dataclass, field
from datetime import datetime
from typing import List, Optional, Tuple

import pandas as pd
import pygame

# Configurações da janela e grade
CELL_SIZE = 28
GRID_COLS = 24
GRID_ROWS = 18
HUD_HEIGHT = 52
WIDTH = GRID_COLS * CELL_SIZE
HEIGHT = GRID_ROWS * CELL_SIZE + HUD_HEIGHT
FPS = 10
HISTORY_FILE = "historico_partidas.csv"

SNAKE_COLORS: List[Tuple[str, Tuple[int, int, int], Tuple[int, int, int]]] = [
    ("Verde Esmeralda", (74, 222, 128), (22, 163, 74)),
    ("Azul Ciano", (56, 189, 248), (2, 132, 199)),
    ("Amarelo Ouro", (253, 224, 71), (202, 138, 4)),
    ("Roxo Neon", (216, 180, 254), (147, 51, 234)),
    ("Laranja Vivo", (251, 146, 60), (234, 88, 12)),
]

FRUITS: List[Tuple[str, Tuple[int, int, int]]] = [
    ("Maçã", (239, 68, 68)),
    ("Mirtilo", (59, 130, 246)),
    ("Banana", (250, 204, 21)),
    ("Uva", (168, 85, 247)),
    ("Kiwi", (132, 204, 22)),
    ("Laranja", (249, 115, 22)),
]


@dataclass
class FruitItem:
    col: int
    row: int
    name: str
    color: Tuple[int, int, int]


@dataclass
class SnakeGame:
    snake: List[Tuple[int, int]] = field(default_factory=list)
    direction: Tuple[int, int] = (1, 0)
    queued_direction: Tuple[int, int] = (1, 0)
    color_index: int = 0
    score: int = 0
    fruits: List[FruitItem] = field(default_factory=list)
    game_over: bool = False
    recorded_end: bool = False
    history_df: pd.DataFrame = field(
        default_factory=lambda: pd.DataFrame(
            columns=["data_hora", "pontuacao", "tamanho_final", "cor_cobrinha"]
        )
    )

    def __post_init__(self) -> None:
        self.load_history()
        self.reset(keep_color=False)

    def load_history(self) -> None:
        if os.path.exists(HISTORY_FILE):
            try:
                loaded = pd.read_csv(HISTORY_FILE)
                expected_cols = ["data_hora", "pontuacao", "tamanho_final", "cor_cobrinha"]
                if list(loaded.columns) == expected_cols:
                    self.history_df = loaded
            except Exception:
                pass

    def save_run_to_history(self) -> None:
        if self.recorded_end:
            return
        new_row = pd.DataFrame(
            [
                {
                    "data_hora": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                    "pontuacao": self.score,
                    "tamanho_final": len(self.snake),
                    "cor_cobrinha": self.color_name,
                }
            ]
        )
        self.history_df = pd.concat([self.history_df, new_row], ignore_index=True)
        self.recorded_end = True
        try:
            self.history_df.to_csv(HISTORY_FILE, index=False)
        except Exception:
            pass

    @property
    def best_score(self) -> int:
        if self.history_df.empty or "pontuacao" not in self.history_df.columns:
            return self.score
        return max(self.score, int(self.history_df["pontuacao"].max()))

    @property
    def color_name(self) -> str:
        return SNAKE_COLORS[self.color_index][0]

    @property
    def head_color(self) -> Tuple[int, int, int]:
        return SNAKE_COLORS[self.color_index][1]

    @property
    def body_color(self) -> Tuple[int, int, int]:
        return SNAKE_COLORS[self.color_index][2]

    def cycle_color(self) -> None:
        self.color_index = (self.color_index + 1) % len(SNAKE_COLORS)

    def reset(self, keep_color: bool = True) -> None:
        idx = self.color_index if keep_color else 0
        center_c = GRID_COLS // 2
        center_r = GRID_ROWS // 2
        self.snake = [(center_c, center_r), (center_c - 1, center_r), (center_c - 2, center_r)]
        self.direction = (1, 0)
        self.queued_direction = (1, 0)
        self.color_index = idx
        self.score = 0
        self.fruits = []
        self.game_over = False
        self.recorded_end = False
        self.spawn_fruits(target_count=3)

    def set_direction(self, dx: int, dy: int) -> None:
        if (dx, dy) != (-self.direction[0], -self.direction[1]):
            self.queued_direction = (dx, dy)

    def spawn_fruits(self, target_count: int = 3) -> None:
        occupied = set(self.snake) | {(f.col, f.row) for f in self.fruits}
        available = [
            (c, r)
            for r in range(GRID_ROWS)
            for c in range(GRID_COLS)
            if (c, r) not in occupied
        ]
        random.shuffle(available)
        while len(self.fruits) < target_count and available:
            col, row = available.pop()
            name, color = random.choice(FRUITS)
            self.fruits.append(FruitItem(col=col, row=row, name=name, color=color))

    def update(self) -> None:
        if self.game_over:
            return

        self.direction = self.queued_direction
        head_c, head_r = self.snake[0]
        # Movimentação contínua nas bordas (wrap-around) para focar na colisão com o próprio corpo
        new_c = (head_c + self.direction[0]) % GRID_COLS
        new_r = (head_r + self.direction[1]) % GRID_ROWS
        new_head = (new_c, new_r)

        eaten: Optional[FruitItem] = None
        for fruit in self.fruits:
            if (fruit.col, fruit.row) == new_head:
                eaten = fruit
                break

        body_check = self.snake if eaten is not None else self.snake[:-1]
        if new_head in body_check:
            self.game_over = True
            self.save_run_to_history()
            return

        self.snake.insert(0, new_head)
        if eaten is not None:
            self.score += 1
            self.fruits.remove(eaten)
            self.spawn_fruits(target_count=3)
        else:
            self.snake.pop()


def run_game() -> None:
    pygame.init()
    pygame.display.set_caption("Jogo da Cobrinha — Setas: Mover | A: Cor | B: Reiniciar")
    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    clock = pygame.time.Clock()

    font_hud = pygame.font.SysFont("arial", 18, bold=True)
    font_title = pygame.font.SysFont("arial", 34, bold=True)
    font_info = pygame.font.SysFont("arial", 19, bold=False)
    font_btn = pygame.font.SysFont("arial", 20, bold=True)

    game = SnakeGame()
    restart_btn_rect = pygame.Rect(WIDTH // 2 - 110, HEIGHT // 2 + 48, 220, 44)

    running = True
    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_UP:
                    game.set_direction(0, -1)
                elif event.key == pygame.K_DOWN:
                    game.set_direction(0, 1)
                elif event.key == pygame.K_LEFT:
                    game.set_direction(-1, 0)
                elif event.key == pygame.K_RIGHT:
                    game.set_direction(1, 0)
                elif event.key == pygame.K_a:
                    game.cycle_color()
                elif event.key == pygame.K_b:
                    game.reset(keep_color=True)
            elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                if game.game_over and restart_btn_rect.collidepoint(event.pos):
                    game.reset(keep_color=True)

        game.update()

        # Fundo e barra superior de placar
        screen.fill((15, 23, 42))
        pygame.draw.rect(screen, (30, 41, 59), (0, 0, WIDTH, HUD_HEIGHT))
        pygame.draw.line(screen, (51, 65, 85), (0, HUD_HEIGHT), (WIDTH, HUD_HEIGHT), 2)

        hud_str = (
            f"Placar: {game.score}   |   Recorde: {game.best_score}   |   "
            f"Cor [A]: {game.color_name}   |   Reiniciar [B]"
        )
        screen.blit(font_hud.render(hud_str, True, (248, 250, 252)), (14, 15))

        # Grade sutil do tabuleiro
        for r in range(GRID_ROWS):
            for c in range(GRID_COLS):
                cell_rect = pygame.Rect(
                    c * CELL_SIZE,
                    HUD_HEIGHT + r * CELL_SIZE,
                    CELL_SIZE,
                    CELL_SIZE,
                )
                pygame.draw.rect(screen, (24, 35, 56), cell_rect, 1)

        # Frutas variadas
        for fruit in game.fruits:
            cx = fruit.col * CELL_SIZE + CELL_SIZE // 2
            cy = HUD_HEIGHT + fruit.row * CELL_SIZE + CELL_SIZE // 2
            pygame.draw.circle(screen, fruit.color, (cx, cy), CELL_SIZE // 2 - 4)
            pygame.draw.circle(screen, (255, 255, 255), (cx - 3, cy - 3), 2)

        # Cobrinha
        for idx, (c, r) in enumerate(game.snake):
            seg_rect = pygame.Rect(
                c * CELL_SIZE + 2,
                HUD_HEIGHT + r * CELL_SIZE + 2,
                CELL_SIZE - 4,
                CELL_SIZE - 4,
            )
            seg_color = game.head_color if idx == 0 else game.body_color
            pygame.draw.rect(screen, seg_color, seg_rect, border_radius=6)

        # Tela de Fim de Jogo com botão de reiniciar
        if game.game_over:
            overlay = pygame.Surface((WIDTH, HEIGHT - HUD_HEIGHT), pygame.SRCALPHA)
            overlay.fill((15, 23, 42, 210))
            screen.blit(overlay, (0, HUD_HEIGHT))

            over_txt = font_title.render("FIM DE JOGO", True, (248, 113, 113))
            score_txt = font_info.render(
                f"Você colidiu com o próprio corpo! Pontuação: {game.score}",
                True,
                (241, 245, 249),
            )
            hint_txt = font_info.render(
                "Clique no botão abaixo ou pressione a tecla [B]",
                True,
                (148, 163, 184),
            )

            screen.blit(over_txt, over_txt.get_rect(center=(WIDTH // 2, HEIGHT // 2 - 48)))
            screen.blit(score_txt, score_txt.get_rect(center=(WIDTH // 2, HEIGHT // 2 - 8)))
            screen.blit(hint_txt, hint_txt.get_rect(center=(WIDTH // 2, HEIGHT // 2 + 22)))

            mouse_pos = pygame.mouse.get_pos()
            hovered = restart_btn_rect.collidepoint(mouse_pos)
            btn_color = (34, 197, 94) if hovered else (22, 163, 74)
            pygame.draw.rect(screen, btn_color, restart_btn_rect, border_radius=8)
            btn_label = font_btn.render("Reiniciar Jogo", True, (255, 255, 255))
            screen.blit(btn_label, btn_label.get_rect(center=restart_btn_rect.center))

        pygame.display.flip()
        clock.tick(FPS)

    pygame.quit()


if __name__ == "__main__":
    run_game()
