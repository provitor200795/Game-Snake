import streamlit as st
import streamlit.components.v1 as components
import pandas as pd

# Configuração da página do Streamlit
st.set_page_config(
    page_title="Labirinto das Cobrinhas 3D",
    page_icon="🐍",
    layout="centered",
    initial_sidebar_state="collapsed"
)

# Estilo customizado para deixar o app com visual limpo no Streamlit
st.markdown("""
    <style>
        .main {
            background-color: #0e1117;
            color: #ffffff;
        }
        h1 {
            text-align: center;
            color: #00ffcc;
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
            margin-bottom: 0px;
        }
        .subtitle {
            text-align: center;
            color: #a0a0a0;
            font-size: 0.95rem;
            margin-bottom: 20px;
        }
        .stDataFrame {
            border-radius: 10px;
            overflow: hidden;
        }
    </style>
""", unsafe_allow_html=True)

st.title("🐍 Labirinto das Cobrinhas")
st.markdown('<p class="subtitle">Use as <b>Setas Direcionais</b> para mover | <b>Tecla A</b>: Mudar cor | <b>Tecla B</b>: Reiniciar</p>', unsafe_allow_html=True)

# Tabela de referência de frutas usando Pandas
with st.expander("🍎 Ver tabela de frutas e controles", expanded=False):
    df_frutas = pd.DataFrame([
        {"Fruta": "🍎 Maçã", "Pontos": 1, "Efeito": "Aumenta tamanho"},
        {"Fruta": "🍌 Banana", "Pontos": 1, "Efeito": "Aumenta tamanho"},
        {"Fruta": "🍇 Uva", "Pontos": 1, "Efeito": "Aumenta tamanho"},
        {"Fruta": "🍓 Morango", "Pontos": 1, "Efeito": "Aumenta tamanho"},
        {"Fruta": "🍒 Cereja", "Pontos": 1, "Efeito": "Aumenta tamanho"},
        {"Fruta": "🍉 Melancia", "Pontos": 1, "Efeito": "Aumenta tamanho"},
    ])
    st.dataframe(df_frutas, use_container_width=True, hide_index=True)

# Motor do jogo embutido (HTML5 Canvas com estética 3D / sombreamento + JS)
# Isso garante 60 FPS reais no navegador e compatibilidade total com GitHub / Streamlit Cloud.
game_html = """
<!DOCTYPE html>
<html lang="pt-BR">
<head>
<meta charset="UTF-8">
<style>
    * { box-sizing: border-box; user-select: none; }
    body {
        margin: 0;
        padding: 0;
        background: transparent;
        display: flex;
        flex-direction: column;
        align-items: center;
        font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
        color: #fff;
    }
    .hud {
        width: 520px;
        display: flex;
        justify-content: space-between;
        align-items: center;
        background: linear-gradient(145deg, #1a1f2e, #12151f);
        padding: 12px 20px;
        border-radius: 12px;
        margin-bottom: 12px;
        border: 1px solid #2d354d;
        box-shadow: 0 6px 15px rgba(0,0,0,0.4);
    }
    .hud-item {
        font-size: 16px;
        font-weight: 600;
    }
    .hud-value {
        color: #00ffcc;
        font-size: 20px;
        margin-left: 6px;
    }
    .color-badge {
        display: inline-block;
        width: 14px;
        height: 14px;
        border-radius: 50%;
        vertical-align: middle;
        margin-left: 6px;
        border: 2px solid #fff;
    }
    .game-container {
        position: relative;
        width: 520px;
        height: 520px;
        border-radius: 14px;
        overflow: hidden;
        box-shadow: 0 12px 30px rgba(0, 0, 0, 0.7), 0 0 15px rgba(0, 255, 204, 0.15);
        border: 2px solid #2d354d;
    }
    canvas {
        display: block;
        background: #0d111a;
    }
    .overlay {
        position: absolute;
        top: 0;
        left: 0;
        width: 100%;
        height: 100%;
        background: rgba(10, 12, 18, 0.88);
        backdrop-filter: blur(4px);
        display: none;
        flex-direction: column;
        justify-content: center;
        align-items: center;
        text-align: center;
        padding: 20px;
    }
    .overlay h2 {
        font-size: 40px;
        margin: 0 0 10px 0;
        color: #ff4b6e;
        text-shadow: 0 0 12px rgba(255, 75, 110, 0.6);
    }
    .overlay p {
        font-size: 20px;
        margin: 0 0 25px 0;
        color: #e0e0e0;
    }
    .btn-restart {
        background: linear-gradient(135deg, #00ffcc, #00b894);
        color: #0e1117;
        border: none;
        padding: 14px 32px;
        font-size: 18px;
        font-weight: bold;
        border-radius: 8px;
        cursor: pointer;
        transition: transform 0.15s, box-shadow 0.15s;
        box-shadow: 0 4px 15px rgba(0, 255, 204, 0.4);
    }
    .btn-restart:hover {
        transform: translateY(-2px);
        box-shadow: 0 6px 20px rgba(0, 255, 204, 0.6);
    }
    .controls-hint {
        margin-top: 12px;
        font-size: 13px;
        color: #9aa0b8;
        display: flex;
        gap: 15px;
    }
    .key {
        background: #232a3d;
        border: 1px solid #3c4663;
        border-radius: 4px;
        padding: 2px 6px;
        color: #fff;
        font-weight: bold;
    }
</style>
</head>
<body>

<div class="hud">
    <div class="hud-item">Placar: <span id="score" class="hud-value">0</span></div>
    <div class="hud-item">Recorde: <span id="highScore" class="hud-value">0</span></div>
    <div class="hud-item">Cor: <span id="colorName">Esmeralda</span><span id="colorDot" class="color-badge" style="background:#00ff88;"></span></div>
</div>

<div class="game-container">
    <canvas id="gameCanvas" width="520" height="520"></canvas>
    <div id="gameOverOverlay" class="overlay">
        <h2>Fim de Jogo!</h2>
        <p id="finalScoreText">Você colidiu com a cobrinha.<br>Placar final: 0</p>
        <button class="btn-restart" onclick="resetGame()">🔄 Reiniciar Jogo (Tecla B)</button>
    </div>
</div>

<div class="controls-hint">
    <span><span class="key">↑ ↓ ← →</span> Mover</span>
    <span><span class="key">A</span> Trocar cor</span>
    <span><span class="key">B</span> Reiniciar</span>
</div>

<script>
    const canvas = document.getElementById("gameCanvas");
    const ctx = canvas.getContext("2d");
    const scoreEl = document.getElementById("score");
    const highScoreEl = document.getElementById("highScore");
    const colorNameEl = document.getElementById("colorName");
    const colorDotEl = document.getElementById("colorDot");
    const overlay = document.getElementById("gameOverOverlay");
    const finalScoreText = document.getElementById("finalScoreText");

    const TILE_COUNT = 20;
    const TILE_SIZE = canvas.width / TILE_COUNT;

    // Paleta de cores para a tecla A
    const SNAKE_COLORS = [
        { name: "Esmeralda", head: "#00ff88", body: "#00b862", border: "#005e32" },
        { name: "Ciano Neon", head: "#00e5ff", body: "#0097a7", border: "#004d56" },
        { name: "Roxo", head: "#d500f9", body: "#8e24aa", border: "#4a148c" },
        { name: "Dourado", head: "#ffd600", body: "#ff9100", border: "#8c5000" },
        { name: "Rubi", head: "#ff1744", body: "#c51162", border: "#66002b" },
        { name: "Branco Gelo", head: "#ffffff", body: "#b0bec5", border: "#546e7a" }
    ];

    // Frutas variadas
    const FRUITS = ["🍎", "🍌", "🍇", "🍓", "🍒", "🍉", "🍊", "🍍"];

    // Paredes internas do labirinto (blocos 3D com relevo)
    const MAZE_WALLS = [
        // Canto superior esquerdo
        {x: 3, y: 3}, {x: 4, y: 3}, {x: 5, y: 3}, {x: 3, y: 4}, {x: 3, y: 5},
        // Canto superior direito
        {x: 16, y: 3}, {x: 15, y: 3}, {x: 14, y: 3}, {x: 16, y: 4}, {x: 16, y: 5},
        // Canto inferior esquerdo
        {x: 3, y: 16}, {x: 4, y: 16}, {x: 5, y: 16}, {x: 3, y: 15}, {x: 3, y: 14},
        // Canto inferior direito
        {x: 16, y: 16}, {x: 15, y: 16}, {x: 14, y: 16}, {x: 16, y: 15}, {x: 16, y: 14},
        // Barreiras centrais
        {x: 9, y: 7}, {x: 10, y: 7},
        {x: 9, y: 12}, {x: 10, y: 12}
    ];

    let colorIndex = 0;
    let snake = [];
    let direction = { x: 1, y: 0 };
    let nextDirection = { x: 1, y: 0 };
    let food = { x: 0, y: 0, emoji: "🍎" };
    let score = 0;
    let highScore = 0;
    let gameOver = false;
    let gameLoopInterval;

    function isWall(x, y) {
        return MAZE_WALLS.some(w => w.x === x && w.y === y);
    }

    function spawnFood() {
        let valid = false;
        while (!valid) {
            const x = Math.floor(Math.random() * TILE_COUNT);
            const y = Math.floor(Math.random() * TILE_COUNT);
            const onSnake = snake.some(seg => seg.x === x && seg.y === y);
            if (!onSnake && !isWall(x, y)) {
                food = {
                    x,
                    y,
                    emoji: FRUITS[Math.floor(Math.random() * FRUITS.length)]
                };
                valid = true;
            }
        }
    }

    function updateColorHUD() {
        const c = SNAKE_COLORS[colorIndex];
        colorNameEl.textContent = c.name;
        colorDotEl.style.background = c.head;
    }

    function resetGame() {
        snake = [
            { x: 10, y: 10 },
            { x: 9, y: 10 },
            { x: 8, y: 10 }
        ];
        direction = { x: 1, y: 0 };
        nextDirection = { x: 1, y: 0 };
        score = 0;
        gameOver = false;
        scoreEl.textContent = score;
        overlay.style.display = "none";
        spawnFood();
        updateColorHUD();

        if (gameLoopInterval) clearInterval(gameLoopInterval);
        gameLoopInterval = setInterval(gameStep, 125);
        draw();
    }

    function triggerGameOver() {
        gameOver = true;
        clearInterval(gameLoopInterval);
        if (score > highScore) {
            highScore = score;
            highScoreEl.textContent = highScore;
        }
        finalScoreText.innerHTML = `A cobrinha colidiu!<br>Placar final: <b>${score}</b>`;
        overlay.style.display = "flex";
    }

    function gameStep() {
        if (gameOver) return;

        direction = nextDirection;
        let head = {
            x: snake[0].x + direction.x,
            y: snake[0].y + direction.y
        };

        // Passagem nas bordas externas (wrap-around)
        if (head.x < 0) head.x = TILE_COUNT - 1;
        if (head.x >= TILE_COUNT) head.x = 0;
        if (head.y < 0) head.y = TILE_COUNT - 1;
        if (head.y >= TILE_COUNT) head.y = 0;

        // Se bater na parede interna do labirinto, desvia ou encerra
        // Mantendo a regra pedida: encerra ao colidir consigo mesma (e também protege/encerra em paredes)
        if (snake.some(seg => seg.x === head.x && seg.y === head.y)) {
            triggerGameOver();
            return;
        }

        if (isWall(head.x, head.y)) {
            triggerGameOver();
            return;
        }

        snake.unshift(head);

        // Comeu fruta
        if (head.x === food.x && head.y === food.y) {
            score += 1;
            scoreEl.textContent = score;
            spawnFood();
        } else {
            snake.pop();
        }

        draw();
    }

    function draw3DRect(x, y, size, colorMain, colorDark, colorLight) {
        const px = x * size;
        const py = y * size;
        const depth = 4;

        // Sombra / base 3D
        ctx.fillStyle = colorDark;
        ctx.fillRect(px + 1, py + 1, size - 2, size - 2);

        // Face superior elevada
        ctx.fillStyle = colorMain;
        ctx.fillRect(px + 1, py + 1, size - 2 - depth/2, size - 2 - depth/2);

        // Brilho superior esquerdo
        ctx.fillStyle = colorLight;
        ctx.fillRect(px + 2, py + 2, size - 6, 3);
        ctx.fillRect(px + 2, py + 2, 3, size - 6);
    }

    function draw() {
        // Fundo em grade xadrez escura
        for (let r = 0; r < TILE_COUNT; r++) {
            for (let c = 0; c < TILE_COUNT; c++) {
                ctx.fillStyle = (r + c) % 2 === 0 ? "#111622" : "#0e121c";
                ctx.fillRect(c * TILE_SIZE, r * TILE_SIZE, TILE_SIZE, TILE_SIZE);
            }
        }

        // Desenhar paredes do labirinto com visual 3D
        for (const w of MAZE_WALLS) {
            draw3DRect(w.x, w.y, TILE_SIZE, "#394466", "#1e2438", "#586899");
        }

        // Desenhar fruta variada com sombra
        ctx.save();
        ctx.font = `${TILE_SIZE - 4}px Arial`;
        ctx.textAlign = "center";
        ctx.textBaseline = "middle";
        ctx.shadowColor = "rgba(0,0,0,0.6)";
        ctx.shadowBlur = 6;
        ctx.fillText(
            food.emoji,
            food.x * TILE_SIZE + TILE_SIZE / 2,
            food.y * TILE_SIZE + TILE_SIZE / 2 + 1
        );
        ctx.restore();

        // Desenhar cobrinha com efeito 3D
        const currentColor = SNAKE_COLORS[colorIndex];
        snake.forEach((seg, index) => {
            const isHead = index === 0;
            const main = isHead ? currentColor.head : currentColor.body;
            draw3DRect(seg.x, seg.y, TILE_SIZE, main, currentColor.border, "rgba(255,255,255,0.35)");

            // Olhos na cabeça
            if (isHead) {
                ctx.fillStyle = "#0e1117";
                const cx = seg.x * TILE_SIZE;
                const cy = seg.y * TILE_SIZE;
                ctx.beginPath();
                ctx.arc(cx + 8, cy + 8, 2.2, 0, Math.PI * 2);
                ctx.arc(cx + 17, cy + 8, 2.2, 0, Math.PI * 2);
                ctx.fill();
            }
        });
    }

    window.addEventListener("keydown", (e) => {
        const key = e.key.toLowerCase();

        // Evita rolagem da página ao usar as setas
        if (["arrowup", "arrowdown", "arrowleft", "arrowright", " "].includes(key)) {
            e.preventDefault();
        }

        // Movimento pelas setas direcionais
        if (key === "arrowup" && direction.y === 0) {
            nextDirection = { x: 0, y: -1 };
        } else if (key === "arrowdown" && direction.y === 0) {
            nextDirection = { x: 0, y: 1 };
        } else if (key === "arrowleft" && direction.x === 0) {
            nextDirection = { x: -1, y: 0 };
        } else if (key === "arrowright" && direction.x === 0) {
            nextDirection = { x: 1, y: 0 };
        }

        // Tecla A: Trocar cor da cobrinha
        if (key === "a") {
            colorIndex = (colorIndex + 1) % SNAKE_COLORS.length;
            updateColorHUD();
            draw();
        }

        // Tecla B: Reiniciar o jogo
        if (key === "b") {
            resetGame();
        }
    });

    // Inicia o jogo automaticamente
    resetGame();
</script>
</body>
</html>
"""

# Renderiza o jogo no Streamlit
components.html(game_html, height=650, scrolling=False)
