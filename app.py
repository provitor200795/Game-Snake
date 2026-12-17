import streamlit as st
import streamlit.components.v1 as components
import pandas as pd

st.set_page_config(
    page_title="Labirinto das Cobrinhas 3D",
    page_icon="🐍",
    layout="centered",
    initial_sidebar_state="collapsed"
)

st.markdown("""
    <style>
        .main {
            background-color: #0e1117;
            color: #ffffff;
            padding-left: 0.5rem;
            padding-right: 0.5rem;
        }
        h1 {
            text-align: center;
            color: #00ffcc;
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
            font-size: clamp(1.5rem, 5vw, 2.2rem);
            margin-bottom: 4px;
        }
        .subtitle {
            text-align: center;
            color: #a0a0a0;
            font-size: clamp(0.8rem, 3.2vw, 0.95rem);
            margin-bottom: 14px;
        }
        .stDataFrame {
            border-radius: 10px;
            overflow: hidden;
        }
    </style>
""", unsafe_allow_html=True)

st.title("🐍 Labirinto das Cobrinhas")
st.markdown(
    '<p class="subtitle">Deslize ou use as <b>Setas</b> para mover • <b>A</b>: Mudar cor • <b>B</b>: Reiniciar • <b>P</b>: Pausar</p>',
    unsafe_allow_html=True
)

with st.expander("🍎 Ver tabela de frutas, riscos e controles", expanded=False):
    df_frutas = pd.DataFrame([
        {"Item": "🍎 Maçã", "Pontos": 1, "Efeito": "+1 segmento"},
        {"Item": "🍌 Banana", "Pontos": 1, "Efeito": "+1 segmento"},
        {"Item": "🍇 Uva", "Pontos": 1, "Efeito": "+1 segmento"},
        {"Item": "🍓 Morango", "Pontos": 1, "Efeito": "+1 segmento"},
        {"Item": "🍒 Cereja", "Pontos": 1, "Efeito": "+1 segmento"},
        {"Item": "🍉 Melancia", "Pontos": 1, "Efeito": "+1 segmento"},
        {"Item": "🌟 Fruta Bônus", "Pontos": 3, "Efeito": "+3 segmentos (tempo limitado)"},
        {"Item": "🟥 Bloco Móvel", "Pontos": 0, "Efeito": "Colisão encerra o jogo (Fases 2 e 3)"},
    ])
    st.dataframe(df_frutas, use_container_width=True, hide_index=True)

game_html = """
<!DOCTYPE html>
<html lang="pt-BR">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0, maximum-scale=1.0, user-scalable=no">
<style>
    * {
        box-sizing: border-box;
        user-select: none;
        -webkit-user-select: none;
        -webkit-tap-highlight-color: transparent;
    }
    body {
        margin: 0;
        padding: 4px 8px 16px 8px;
        background: transparent;
        display: flex;
        flex-direction: column;
        align-items: center;
        font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
        color: #fff;
        overflow-x: hidden;
    }
    .wrapper {
        width: 100%;
        max-width: 540px;
        display: flex;
        flex-direction: column;
        align-items: center;
        gap: 9px;
    }
    .hud {
        width: 100%;
        display: flex;
        justify-content: space-between;
        align-items: center;
        flex-wrap: wrap;
        gap: 8px;
        background: linear-gradient(145deg, #1a1f2e, #12151f);
        padding: 10px 14px;
        border-radius: 12px;
        border: 1px solid #2d354d;
        box-shadow: 0 6px 15px rgba(0,0,0,0.4);
    }
    .hud-item {
        font-size: clamp(12.5px, 3.4vw, 14.5px);
        font-weight: 600;
        display: flex;
        align-items: center;
    }
    .hud-value {
        color: #00ffcc;
        font-size: clamp(15px, 4vw, 18px);
        margin-left: 5px;
    }
    .bonus-banner {
        width: 100%;
        display: none;
        justify-content: space-between;
        align-items: center;
        background: linear-gradient(90deg, rgba(255, 209, 102, 0.16), rgba(0, 255, 204, 0.14));
        border: 1px solid rgba(255, 209, 102, 0.5);
        border-radius: 10px;
        padding: 6px 12px;
        font-size: 12.5px;
        font-weight: 700;
        color: #ffd166;
    }
    .bonus-banner.active {
        display: flex;
    }
    .bonus-timer-pill {
        background: rgba(14, 17, 23, 0.85);
        border: 1px solid rgba(255, 209, 102, 0.45);
        border-radius: 999px;
        padding: 2px 9px;
        color: #fff;
        font-variant-numeric: tabular-nums;
    }
    .color-badge {
        display: inline-block;
        width: 13px;
        height: 13px;
        border-radius: 50%;
        margin-left: 5px;
        border: 2px solid #fff;
        flex-shrink: 0;
    }
    .stage-bar {
        width: 100%;
        display: flex;
        align-items: center;
        justify-content: space-between;
        gap: 8px;
        background: #141926;
        padding: 7px 12px;
        border-radius: 10px;
        border: 1px solid #273047;
        flex-wrap: wrap;
    }
    .stage-label {
        font-size: 12px;
        font-weight: 700;
        color: #b8c2d9;
        text-transform: uppercase;
        letter-spacing: 0.4px;
    }
    .stage-buttons {
        display: flex;
        gap: 6px;
        align-items: center;
        flex-wrap: wrap;
    }
    .stage-btn {
        background: #1e263b;
        color: #d7deed;
        border: 1px solid #354366;
        border-radius: 7px;
        padding: 5px 10px;
        font-size: 12px;
        font-weight: 700;
        cursor: pointer;
        transition: all 0.15s ease;
    }
    .stage-btn:hover {
        border-color: #00ffcc;
    }
    .stage-btn.active {
        background: linear-gradient(135deg, #00ffcc, #00b894);
        color: #0e1117;
        border-color: #00ffcc;
        box-shadow: 0 0 10px rgba(0, 255, 204, 0.35);
    }
    .utility-buttons {
        display: flex;
        gap: 6px;
        align-items: center;
    }
    .pause-btn {
        background: #1d263b;
        color: #ffd166;
        border: 1px solid #594c2e;
        border-radius: 7px;
        padding: 5px 10px;
        font-size: 12px;
        font-weight: 700;
        cursor: pointer;
        transition: all 0.15s ease;
    }
    .pause-btn.paused {
        background: #2b2618;
        color: #00ffcc;
        border-color: #2e5954;
    }
    .pause-btn:disabled {
        opacity: 0.45;
        cursor: not-allowed;
    }
    .mute-btn {
        background: #1e2b2b;
        color: #00ffcc;
        border: 1px solid #2e5954;
        border-radius: 7px;
        padding: 5px 10px;
        font-size: 12px;
        font-weight: 700;
        cursor: pointer;
        transition: all 0.15s ease;
    }
    .mute-btn.muted {
        background: #2b1e24;
        color: #ff7b93;
        border-color: #613543;
    }
    .game-container {
        position: relative;
        width: 100%;
        aspect-ratio: 1 / 1;
        max-width: 540px;
        border-radius: 14px;
        overflow: hidden;
        box-shadow: 0 12px 30px rgba(0, 0, 0, 0.7), 0 0 15px rgba(0, 255, 204, 0.15);
        border: 2px solid #2d354d;
        touch-action: none;
    }
    canvas {
        display: block;
        width: 100%;
        height: 100%;
        background: #0d111a;
        touch-action: none;
    }
    .overlay {
        position: absolute;
        inset: 0;
        background: rgba(10, 12, 18, 0.93);
        backdrop-filter: blur(5px);
        display: none;
        flex-direction: column;
        justify-content: center;
        align-items: center;
        text-align: center;
        padding: 16px;
        gap: 9px;
    }
    .overlay.active {
        display: flex;
    }
    .overlay h2 {
        font-size: clamp(23px, 6.2vw, 34px);
        margin: 0;
        color: #00ffcc;
        text-shadow: 0 0 12px rgba(0, 255, 204, 0.35);
    }
    .overlay.paused-box h2 {
        color: #ffd166;
        text-shadow: 0 0 12px rgba(255, 209, 102, 0.45);
    }
    .overlay.gameover h2 {
        color: #ff4b6e;
        text-shadow: 0 0 12px rgba(255, 75, 110, 0.6);
    }
    .overlay p {
        font-size: clamp(13px, 3.5vw, 15px);
        margin: 0;
        color: #d7deed;
        max-width: 420px;
        line-height: 1.4;
    }
    .start-stage-box {
        width: 100%;
        max-width: 390px;
        background: rgba(255, 255, 255, 0.04);
        border: 1px solid rgba(255, 255, 255, 0.12);
        border-radius: 10px;
        padding: 9px 12px;
        display: flex;
        flex-direction: column;
        gap: 6px;
    }
    .start-stage-title {
        font-size: 12px;
        font-weight: 700;
        color: #9fb0d4;
        text-align: left;
    }
    .start-rules {
        background: rgba(255, 255, 255, 0.04);
        border: 1px solid rgba(255, 255, 255, 0.1);
        border-radius: 10px;
        padding: 9px 13px;
        font-size: clamp(12px, 3.2vw, 13.5px);
        color: #b8c2d9;
        width: 100%;
        max-width: 390px;
        text-align: left;
    }
    .start-rules div {
        margin: 3px 0;
    }
    .btn-primary {
        background: linear-gradient(135deg, #00ffcc, #00b894);
        color: #0e1117;
        border: none;
        padding: 11px 24px;
        font-size: clamp(14px, 3.8vw, 16px);
        font-weight: bold;
        border-radius: 8px;
        cursor: pointer;
        box-shadow: 0 4px 15px rgba(0, 255, 204, 0.4);
        margin-top: 2px;
    }
    .btn-primary:active {
        transform: scale(0.97);
    }
    .btn-secondary {
        background: #232c42;
        color: #e6ecf8;
        border: 1px solid #3c4a6e;
        padding: 7px 14px;
        font-size: 13px;
        font-weight: 600;
        border-radius: 8px;
        cursor: pointer;
    }

    .touch-controls {
        width: 100%;
        display: flex;
        justify-content: space-between;
        align-items: center;
        gap: 12px;
        padding: 4px 2px;
    }
    .dpad {
        display: grid;
        grid-template-columns: repeat(3, 52px);
        grid-template-rows: repeat(3, 46px);
        gap: 5px;
    }
    .dpad-btn {
        background: #1b2234;
        border: 1px solid #354161;
        border-radius: 10px;
        color: #fff;
        font-size: 18px;
        font-weight: bold;
        display: flex;
        align-items: center;
        justify-content: center;
        cursor: pointer;
        touch-action: manipulation;
        box-shadow: 0 3px 0 #0d111a;
    }
    .dpad-btn:active {
        background: #00ffcc;
        color: #0e1117;
        transform: translateY(2px);
        box-shadow: 0 1px 0 #0d111a;
    }
    .dpad-empty {
        visibility: hidden;
    }
    .action-buttons {
        display: flex;
        flex-direction: column;
        gap: 10px;
    }
    .action-btn {
        min-width: 118px;
        padding: 11px 14px;
        border-radius: 10px;
        font-size: 13px;
        font-weight: bold;
        cursor: pointer;
        touch-action: manipulation;
        border: 1px solid rgba(255,255,255,0.18);
        color: #fff;
        box-shadow: 0 3px 0 rgba(0,0,0,0.45);
    }
    .action-btn:active {
        transform: translateY(2px);
        box-shadow: 0 1px 0 rgba(0,0,0,0.45);
    }
    .btn-a {
        background: linear-gradient(135deg, #2b3a67, #1d2645);
    }
    .btn-b {
        background: linear-gradient(135deg, #6b2737, #471823);
    }
    .footer-meta {
        width: 100%;
        display: flex;
        flex-direction: column;
        align-items: center;
        gap: 6px;
    }
    .controls-hint {
        font-size: 12px;
        color: #9aa0b8;
        text-align: center;
        display: flex;
        flex-wrap: wrap;
        justify-content: center;
        gap: 10px;
    }
    .key {
        background: #232a3d;
        border: 1px solid #3c4663;
        border-radius: 4px;
        padding: 1px 5px;
        color: #fff;
        font-weight: bold;
    }
    .btn-reset-record {
        background: transparent;
        color: #7c87a6;
        border: 1px solid rgba(124, 135, 166, 0.25);
        border-radius: 6px;
        padding: 3px 9px;
        font-size: 11px;
        font-weight: 600;
        cursor: pointer;
        transition: color 0.15s ease, border-color 0.15s ease, background 0.15s ease;
    }
    .btn-reset-record:hover {
        color: #ff8fa3;
        border-color: rgba(255, 143, 163, 0.45);
        background: rgba(255, 75, 110, 0.08);
    }
    .btn-reset-record.confirming {
        color: #ffd166;
        border-color: rgba(255, 209, 102, 0.65);
        background: rgba(255, 209, 102, 0.12);
    }
    @media (max-width: 400px) {
        .dpad {
            grid-template-columns: repeat(3, 46px);
            grid-template-rows: repeat(3, 42px);
        }
        .action-btn {
            min-width: 104px;
            padding: 10px 10px;
            font-size: 12px;
        }
    }
</style>
</head>
<body>

<div class="wrapper">
    <div class="hud">
        <div class="hud-item">Placar: <span id="score" class="hud-value">0</span></div>
        <div class="hud-item">Recorde: <span id="highScore" class="hud-value">0</span></div>
        <div class="hud-item">Fase: <span id="hudStage" class="hud-value">1</span></div>
        <div class="hud-item">Vel: <span id="hudSpeed" class="hud-value">1.0x</span></div>
        <div class="hud-item">Cor: <span id="colorName">Esmeralda</span><span id="colorDot" class="color-badge" style="background:#00ff88;"></span></div>
    </div>

    <div id="bonusBanner" class="bonus-banner" aria-live="polite">
        <span id="bonusText">🌟 Fruta Bônus (+3 pts, +3 tam)!</span>
        <span id="bonusTimer" class="bonus-timer-pill">7.0s</span>
    </div>

    <div class="stage-bar" aria-label="Seletor de fases, pausa e som">
        <div class="stage-buttons">
            <span class="stage-label">Fase:</span>
            <button type="button" class="stage-btn active" data-stage="1" onclick="selectStage(1)">1</button>
            <button type="button" class="stage-btn" data-stage="2" onclick="selectStage(2)">2</button>
            <button type="button" class="stage-btn" data-stage="3" onclick="selectStage(3)">3</button>
        </div>
        <div class="utility-buttons">
            <button type="button" class="pause-btn" id="btnPause" onclick="togglePause()" disabled>⏸ Pausar</button>
            <button type="button" class="mute-btn" id="btnMute" onclick="toggleMute()">🔊 Som: Ligado</button>
        </div>
    </div>

    <div class="game-container" id="gameContainer">
        <canvas id="gameCanvas" width="520" height="520"></canvas>

        <!-- Tela de Início -->
        <div id="startOverlay" class="overlay active">
            <h2>Labirinto das Cobrinhas</h2>
            <p>Cenário 26×26 com barreiras 3D, blocos móveis nas fases 2 e 3, frutas bônus e aceleração a partir de 10 frutas.</p>

            <div class="start-stage-box">
                <span class="start-stage-title">Escolha a Fase Inicial:</span>
                <div class="stage-buttons" style="justify-content: center;">
                    <button type="button" class="stage-btn active" data-stage="1" onclick="selectStage(1)">Fase 1</button>
                    <button type="button" class="stage-btn" data-stage="2" onclick="selectStage(2)">Fase 2</button>
                    <button type="button" class="stage-btn" data-stage="3" onclick="selectStage(3)">Fase 3</button>
                </div>
            </div>

            <div class="start-rules">
                <div>🕹️ <b>Mover:</b> Setas, deslize no mapa ou D-Pad</div>
                <div>🟥 <b>Fases 2 e 3:</b> Blocos móveis patrulham o mapa</div>
                <div>🌟 <b>Bônus:</b> A cada 5 frutas, +3 pts e +3 segmentos</div>
                <div>⏸️ <b>Pausar:</b> Botão Pausar ou tecla <b>P</b></div>
            </div>
            <button type="button" class="btn-secondary" onclick="cycleColor()">🎨 Cor atual: <span id="startColorLabel">Esmeralda</span></button>
            <button type="button" class="btn-primary" onclick="startNewGame()">▶ Iniciar Jogo</button>
        </div>

        <!-- Tela de Pausa -->
        <div id="pauseOverlay" class="overlay paused-box">
            <h2>Jogo Pausado</h2>
            <p>A partida está pausada.<br>Clique em retomar ou aperte <b>P</b> para continuar.</p>
            <button type="button" class="btn-primary" onclick="togglePause()">▶ Retomar Jogo (Tecla P)</button>
        </div>

        <!-- Tela de Fim de Jogo -->
        <div id="gameOverOverlay" class="overlay gameover">
            <h2>Fim de Jogo!</h2>
            <p id="finalScoreText">A cobrinha colidiu!<br>Placar final: <b>0</b></p>
            <button type="button" class="btn-primary" onclick="startNewGame()">🔄 Reiniciar Jogo (Tecla B)</button>
        </div>
    </div>

    <div class="touch-controls" aria-label="Controles de toque">
        <div class="dpad">
            <div class="dpad-empty"></div>
            <button type="button" class="dpad-btn" id="btnUp" aria-label="Cima">↑</button>
            <div class="dpad-empty"></div>

            <button type="button" class="dpad-btn" id="btnLeft" aria-label="Esquerda">←</button>
            <div class="dpad-empty"></div>
            <button type="button" class="dpad-btn" id="btnRight" aria-label="Direita">→</button>

            <div class="dpad-empty"></div>
            <button type="button" class="dpad-btn" id="btnDown" aria-label="Baixo">↓</button>
            <div class="dpad-empty"></div>
        </div>

        <div class="action-buttons">
            <button type="button" class="action-btn btn-a" id="btnActionA">🎨 Tecla A: Cor</button>
            <button type="button" class="action-btn btn-b" id="btnActionB">🔄 Tecla B: Reiniciar</button>
        </div>
    </div>

    <div class="footer-meta">
        <div class="controls-hint">
            <span>Deslize ou <span class="key">↑ ↓ ← →</span> Mover</span>
            <span><span class="key">P</span> Pausar</span>
            <span><span class="key">A</span> Trocar cor</span>
            <span><span class="key">B</span> Reiniciar</span>
        </div>
        <button type="button" class="btn-reset-record" id="btnResetRecord" onclick="resetHighScore()" title="Clique duas vezes para zerar o recorde salvo no navegador">
            🗑 Zerar recorde
        </button>
    </div>
</div>

<script>
    const canvas = document.getElementById("gameCanvas");
    const gameContainer = document.getElementById("gameContainer");
    const ctx = canvas.getContext("2d");
    const scoreEl = document.getElementById("score");
    const highScoreEl = document.getElementById("highScore");
    const hudStageEl = document.getElementById("hudStage");
    const hudSpeedEl = document.getElementById("hudSpeed");
    const colorNameEl = document.getElementById("colorName");
    const colorDotEl = document.getElementById("colorDot");
    const startColorLabel = document.getElementById("startColorLabel");
    const startOverlay = document.getElementById("startOverlay");
    const pauseOverlay = document.getElementById("pauseOverlay");
    const gameOverOverlay = document.getElementById("gameOverOverlay");
    const finalScoreText = document.getElementById("finalScoreText");
    const btnPause = document.getElementById("btnPause");
    const btnMute = document.getElementById("btnMute");
    const btnResetRecord = document.getElementById("btnResetRecord");
    const bonusBanner = document.getElementById("bonusBanner");
    const bonusText = document.getElementById("bonusText");
    const bonusTimer = document.getElementById("bonusTimer");

    const TILE_COUNT = 26;
    const TILE_SIZE = canvas.width / TILE_COUNT;
    const SPEEDUP_START_FRUITS = 10;
    const STEP_DECREMENT_MS = 3;
    const MIN_STEP_MS = 55;
    const BONUS_EVERY_FRUITS = 5;
    const BONUS_POINTS = 3;
    const BONUS_GROWTH_SEGMENTS = 3;
    const BONUS_DURATION_MS = 7000;
    const RESET_CONFIRM_TIMEOUT_MS = 4000;
    const HIGH_SCORE_STORAGE_KEY = "labirinto_cobrinhas_high_score";
    const MUTE_STORAGE_KEY = "labirinto_cobrinhas_muted";

    let audioCtx = null;
    let isMuted = loadMutePref();

    function loadMutePref() {
        try {
            return window.localStorage.getItem(MUTE_STORAGE_KEY) === "true";
        } catch (err) {
            return false;
        }
    }

    function saveMutePref(muted) {
        try {
            window.localStorage.setItem(MUTE_STORAGE_KEY, String(muted));
        } catch (err) {}
    }

    function ensureAudioContext() {
        if (isMuted) return null;
        const AudioContextClass = window.AudioContext || window.webkitAudioContext;
        if (!AudioContextClass) return null;
        if (!audioCtx) {
            audioCtx = new AudioContextClass();
        }
        if (audioCtx.state === "suspended") {
            audioCtx.resume().catch(() => {});
        }
        return audioCtx;
    }

    function updateMuteButton() {
        btnMute.textContent = isMuted ? "🔇 Som: Mudo" : "🔊 Som: Ligado";
        btnMute.classList.toggle("muted", isMuted);
    }

    function toggleMute() {
        isMuted = !isMuted;
        saveMutePref(isMuted);
        updateMuteButton();
        if (!isMuted) {
            ensureAudioContext();
            playTone(587.33, 0.08, "sine", 0.12);
        }
    }

    function playTone(freq, duration, type = "sine", gainPeak = 0.14, delay = 0, endFreq = null) {
        const ctxAudio = ensureAudioContext();
        if (!ctxAudio) return;

        const now = ctxAudio.currentTime + delay;
        const osc = ctxAudio.createOscillator();
        const gain = ctxAudio.createGain();

        osc.type = type;
        osc.frequency.setValueAtTime(freq, now);
        if (endFreq !== null) {
            osc.frequency.exponentialRampToValueAtTime(Math.max(20, endFreq), now + duration);
        }

        gain.gain.setValueAtTime(0.0001, now);
        gain.gain.linearRampToValueAtTime(gainPeak, now + 0.012);
        gain.gain.exponentialRampToValueAtTime(0.0001, now + duration);

        osc.connect(gain);
        gain.connect(ctxAudio.destination);

        osc.start(now);
        osc.stop(now + duration + 0.02);
    }

    function playEatSound() {
        playTone(523.25, 0.09, "triangle", 0.16, 0, 783.99);
        playTone(783.99, 0.11, "sine", 0.14, 0.06, 1046.5);
    }

    function playBonusCollectSound() {
        playTone(659.25, 0.08, "triangle", 0.16, 0, 880);
        playTone(880, 0.09, "sine", 0.16, 0.06, 1174.66);
        playTone(1174.66, 0.14, "triangle", 0.18, 0.12, 1567.98);
    }

    function playBonusExpireSound() {
        playTone(392.0, 0.09, "sine", 0.09, 0, 293.66);
    }

    function playColorSound() {
        playTone(440, 0.07, "sine", 0.12, 0, 554.37);
        playTone(659.25, 0.08, "triangle", 0.1, 0.05);
    }

    function playPauseSound(pausing) {
        if (pausing) {
            playTone(493.88, 0.08, "sine", 0.1, 0, 392.0);
        } else {
            playTone(392.0, 0.08, "sine", 0.1, 0, 523.25);
        }
    }

    function playResetRecordSound() {
        playTone(330, 0.07, "sine", 0.08, 0, 246.94);
    }

    function playGameOverSound() {
        playTone(311.13, 0.16, "sawtooth", 0.15, 0, 220);
        playTone(220, 0.18, "sawtooth", 0.14, 0.14, 146.83);
        playTone(146.83, 0.28, "triangle", 0.16, 0.3, 73.42);
    }

    updateMuteButton();

    const SNAKE_COLORS = [
        { name: "Esmeralda", head: "#00ff88", body: "#00b862", border: "#005e32" },
        { name: "Ciano Neon", head: "#00e5ff", body: "#0097a7", border: "#004d56" },
        { name: "Roxo", head: "#d500f9", body: "#8e24aa", border: "#4a148c" },
        { name: "Dourado", head: "#ffd600", body: "#ff9100", border: "#8c5000" },
        { name: "Rubi", head: "#ff1744", body: "#c51162", border: "#66002b" },
        { name: "Branco Gelo", head: "#ffffff", body: "#b0bec5", border: "#546e7a" }
    ];

    const FRUITS = ["🍎", "🍌", "🍇", "🍓", "🍒", "🍉", "🍊", "🍍"];
    const BONUS_FRUITS = ["🌟", "👑", "💎"];

    const STAGE_1_WALLS = [
        {x: 3, y: 3}, {x: 4, y: 3}, {x: 5, y: 3}, {x: 6, y: 3},
        {x: 3, y: 4}, {x: 3, y: 5}, {x: 3, y: 6},

        {x: 22, y: 3}, {x: 21, y: 3}, {x: 20, y: 3}, {x: 19, y: 3},
        {x: 22, y: 4}, {x: 22, y: 5}, {x: 22, y: 6},

        {x: 3, y: 22}, {x: 4, y: 22}, {x: 5, y: 22}, {x: 6, y: 22},
        {x: 3, y: 21}, {x: 3, y: 20}, {x: 3, y: 19},

        {x: 22, y: 22}, {x: 21, y: 22}, {x: 20, y: 22}, {x: 19, y: 22},
        {x: 22, y: 21}, {x: 22, y: 20}, {x: 22, y: 19},

        {x: 10, y: 5}, {x: 11, y: 5}, {x: 12, y: 5}, {x: 13, y: 5}, {x: 14, y: 5}, {x: 15, y: 5},
        {x: 10, y: 20}, {x: 11, y: 20}, {x: 12, y: 20}, {x: 13, y: 20}, {x: 14, y: 20}, {x: 15, y: 20},

        {x: 7, y: 9}, {x: 7, y: 10}, {x: 7, y: 11},
        {x: 18, y: 14}, {x: 18, y: 15}, {x: 18, y: 16},

        {x: 11, y: 9}, {x: 12, y: 9},
        {x: 13, y: 16}, {x: 14, y: 16},

        {x: 4, y: 12}, {x: 5, y: 12},
        {x: 20, y: 13}, {x: 21, y: 13}
    ];

    const STAGE_2_WALLS = [
        ...STAGE_1_WALLS,
        {x: 8, y: 7}, {x: 9, y: 7}, {x: 10, y: 7},
        {x: 15, y: 18}, {x: 16, y: 18}, {x: 17, y: 18},

        {x: 14, y: 8}, {x: 15, y: 8}, {x: 15, y: 9}, {x: 15, y: 10},
        {x: 10, y: 15}, {x: 10, y: 16}, {x: 10, y: 17}, {x: 11, y: 17},

        {x: 2, y: 15}, {x: 2, y: 16}, {x: 2, y: 17},
        {x: 23, y: 8}, {x: 23, y: 9}, {x: 23, y: 10},

        {x: 12, y: 2}, {x: 13, y: 2},
        {x: 12, y: 23}, {x: 13, y: 23}
    ];

    const STAGE_3_WALLS = [
        ...STAGE_2_WALLS,
        {x: 6, y: 6}, {x: 7, y: 6}, {x: 8, y: 6},
        {x: 17, y: 19}, {x: 18, y: 19}, {x: 19, y: 19},

        {x: 18, y: 6}, {x: 18, y: 7}, {x: 19, y: 7},
        {x: 6, y: 18}, {x: 7, y: 18}, {x: 7, y: 19},

        {x: 12, y: 11}, {x: 13, y: 11},
        {x: 12, y: 14}, {x: 13, y: 14},

        {x: 5, y: 9}, {x: 5, y: 10},
        {x: 20, y: 15}, {x: 20, y: 16},

        {x: 8, y: 13}, {x: 17, y: 12},
        {x: 13, y: 7}, {x: 12, y: 18}
    ];

    const STAGE_MOVERS_BLUEPRINTS = {
        1: [],
        2: [
            { x: 8, y: 11, vx: 1, vy: 0 }
        ],
        3: [
            { x: 8, y: 10, vx: 1, vy: 0 },
            { x: 16, y: 11, vx: 0, vy: 1 }
        ]
    };

    const STAGE_CONFIGS = {
        1: { walls: STAGE_1_WALLS, baseSpeedMs: 120 },
        2: { walls: STAGE_2_WALLS, baseSpeedMs: 110 },
        3: { walls: STAGE_3_WALLS, baseSpeedMs: 100 }
    };

    function loadHighScore() {
        try {
            const saved = window.localStorage.getItem(HIGH_SCORE_STORAGE_KEY);
            const parsed = parseInt(saved, 10);
            return Number.isFinite(parsed) && parsed > 0 ? parsed : 0;
        } catch (err) {
            return 0;
        }
    }

    function saveHighScore(value) {
        try {
            window.localStorage.setItem(HIGH_SCORE_STORAGE_KEY, String(value));
        } catch (err) {}
    }

    function clearSavedHighScore() {
        try {
            window.localStorage.removeItem(HIGH_SCORE_STORAGE_KEY);
        } catch (err) {}
    }

    let currentStage = 1;
    let colorIndex = 0;
    let snake = [];
    let direction = { x: 1, y: 0 };
    let nextDirection = { x: 1, y: 0 };
    let food = { x: 18, y: 13, emoji: "🍎" };
    let bonusFood = null;
    let bonusCountdownInterval = null;
    let movingBlocks = [];
    let pendingGrowth = 0;
    let fruitsEaten = 0;
    let score = 0;
    let highScore = loadHighScore();
    let pendingResetConfirm = false;
    let resetConfirmTimer = null;
    let gameState = "start";
    let gameLoopInterval;

    highScoreEl.textContent = highScore;

    function updateResetRecordButton() {
        if (pendingResetConfirm) {
            btnResetRecord.textContent = "⚠️ Confirmar zerar recorde?";
            btnResetRecord.classList.add("confirming");
        } else {
            btnResetRecord.textContent = "🗑 Zerar recorde";
            btnResetRecord.classList.remove("confirming");
        }
    }

    function cancelResetConfirmation() {
        pendingResetConfirm = false;
        if (resetConfirmTimer) {
            clearTimeout(resetConfirmTimer);
            resetConfirmTimer = null;
        }
        updateResetRecordButton();
    }

    function createStageMovers(stageNum) {
        const list = STAGE_MOVERS_BLUEPRINTS[stageNum] || [];
        return list.map(m => ({ ...m }));
    }

    function isMovingBlock(x, y) {
        return movingBlocks.some(m => m.x === x && m.y === y);
    }

    function canMoverOccupy(x, y, moverIndex) {
        if (x < 0 || x >= TILE_COUNT || y < 0 || y >= TILE_COUNT) return false;
        if (isWall(x, y)) return false;
        if (food.x === x && food.y === y) return false;
        if (bonusFood && bonusFood.x === x && bonusFood.y === y) return false;
        if (movingBlocks.some((other, idx) => idx !== moverIndex && other.x === x && other.y === y)) {
            return false;
        }
        return true;
    }

    function advanceMovingBlocks() {
        for (let i = 0; i < movingBlocks.length; i++) {
            const m = movingBlocks[i];
            let nx = m.x + m.vx;
            let ny = m.y + m.vy;

            if (!canMoverOccupy(nx, ny, i)) {
                m.vx = -m.vx;
                m.vy = -m.vy;
                nx = m.x + m.vx;
                ny = m.y + m.vy;
                if (!canMoverOccupy(nx, ny, i)) {
                    continue;
                }
            }
            m.x = nx;
            m.y = ny;
        }
    }

    function resetHighScore() {
        ensureAudioContext();
        if (!pendingResetConfirm) {
            pendingResetConfirm = true;
            updateResetRecordButton();
            if (resetConfirmTimer) clearTimeout(resetConfirmTimer);
            resetConfirmTimer = setTimeout(() => {
                cancelResetConfirmation();
            }, RESET_CONFIRM_TIMEOUT_MS);
            return;
        }

        cancelResetConfirmation();
        highScore = 0;
        highScoreEl.textContent = highScore;
        clearSavedHighScore();
        playResetRecordSound();
    }

    function updateBonusUI() {
        if (!bonusFood || bonusFood.remainingMs <= 0) {
            bonusBanner.classList.remove("active");
            return;
        }
        bonusBanner.classList.add("active");
        bonusText.textContent = `${bonusFood.emoji} Fruta Bônus (+${bonusFood.points} pts, +${bonusFood.growth} tam)!`;
        bonusTimer.textContent = `${(bonusFood.remainingMs / 1000).toFixed(1)}s`;
    }

    function clearBonusFood() {
        bonusFood = null;
        if (bonusCountdownInterval) {
            clearInterval(bonusCountdownInterval);
            bonusCountdownInterval = null;
        }
        updateBonusUI();
    }

    function spawnBonusFood() {
        let valid = false;
        let attempts = 0;
        while (!valid && attempts < 2000) {
            attempts++;
            const x = Math.floor(Math.random() * TILE_COUNT);
            const y = Math.floor(Math.random() * TILE_COUNT);
            const onSnake = snake.some(seg => seg.x === x && seg.y === y);
            const onNormalFood = food.x === x && food.y === y;
            if (!onSnake && !onNormalFood && !isWall(x, y) && !isMovingBlock(x, y)) {
                bonusFood = {
                    x,
                    y,
                    emoji: BONUS_FRUITS[Math.floor(Math.random() * BONUS_FRUITS.length)],
                    points: BONUS_POINTS,
                    growth: BONUS_GROWTH_SEGMENTS,
                    remainingMs: BONUS_DURATION_MS,
                    lastTickAt: Date.now()
                };
                valid = true;
            }
        }
        if (bonusFood) {
            startBonusTimer();
            updateBonusUI();
            draw();
        }
    }

    function startBonusTimer() {
        if (bonusCountdownInterval) clearInterval(bonusCountdownInterval);
        if (!bonusFood) return;
        bonusFood.lastTickAt = Date.now();
        bonusCountdownInterval = setInterval(() => {
            if (!bonusFood) {
                clearInterval(bonusCountdownInterval);
                bonusCountdownInterval = null;
                return;
            }
            if (gameState !== "playing") {
                bonusFood.lastTickAt = Date.now();
                return;
            }
            const now = Date.now();
            const elapsed = now - bonusFood.lastTickAt;
            bonusFood.lastTickAt = now;
            bonusFood.remainingMs = Math.max(0, bonusFood.remainingMs - elapsed);

            if (bonusFood.remainingMs <= 0) {
                clearBonusFood();
                playBonusExpireSound();
                draw();
            } else {
                updateBonusUI();
                draw();
            }
        }, 100);
    }

    function updatePauseControls() {
        const canPause = gameState === "playing" || gameState === "paused";
        btnPause.disabled = !canPause;
        if (gameState === "paused") {
            btnPause.textContent = "▶ Retomar";
            btnPause.classList.add("paused");
            pauseOverlay.classList.add("active");
        } else {
            btnPause.textContent = "⏸ Pausar";
            btnPause.classList.remove("paused");
            pauseOverlay.classList.remove("active");
        }
    }

    function togglePause() {
        ensureAudioContext();
        if (gameState === "playing") {
            if (bonusFood) {
                const now = Date.now();
                bonusFood.remainingMs = Math.max(0, bonusFood.remainingMs - (now - bonusFood.lastTickAt));
            }
            gameState = "paused";
            if (gameLoopInterval) clearInterval(gameLoopInterval);
            updatePauseControls();
            playPauseSound(true);
        } else if (gameState === "paused") {
            if (bonusFood) {
                bonusFood.lastTickAt = Date.now();
            }
            gameState = "playing";
            updatePauseControls();
            playPauseSound(false);
            rescheduleGameLoop();
        }
    }

    function syncHighScoreIfNeeded() {
        if (score > highScore) {
            highScore = score;
            highScoreEl.textContent = highScore;
            saveHighScore(highScore);
        }
    }

    function getCurrentIntervalMs() {
        const baseMs = STAGE_CONFIGS[currentStage].baseSpeedMs;
        if (fruitsEaten < SPEEDUP_START_FRUITS) {
            return baseMs;
        }
        const extraFruits = fruitsEaten - SPEEDUP_START_FRUITS + 1;
        return Math.max(MIN_STEP_MS, baseMs - extraFruits * STEP_DECREMENT_MS);
    }

    function updateSpeedHUD() {
        const baseMs = STAGE_CONFIGS[currentStage].baseSpeedMs;
        const currentMs = getCurrentIntervalMs();
        const multiplier = (baseMs / currentMs).toFixed(1);
        hudSpeedEl.textContent = `${multiplier}x`;
    }

    function rescheduleGameLoop() {
        if (gameLoopInterval) clearInterval(gameLoopInterval);
        if (gameState === "playing") {
            gameLoopInterval = setInterval(gameStep, getCurrentIntervalMs());
        }
        updateSpeedHUD();
    }

    function getActiveWalls() {
        return STAGE_CONFIGS[currentStage].walls;
    }

    function isWall(x, y) {
        return getActiveWalls().some(w => w.x === x && w.y === y);
    }

    function syncStageButtons() {
        hudStageEl.textContent = currentStage;
        document.querySelectorAll(".stage-btn").forEach(btn => {
            const btnStage = Number(btn.getAttribute("data-stage"));
            btn.classList.toggle("active", btnStage === currentStage);
        });
    }

    function findSafeSpawn() {
        const candidates = [
            [{ x: 11, y: 13 }, { x: 10, y: 13 }, { x: 9, y: 13 }],
            [{ x: 11, y: 12 }, { x: 10, y: 12 }, { x: 9, y: 12 }],
            [{ x: 11, y: 15 }, { x: 10, y: 15 }, { x: 9, y: 15 }],
            [{ x: 6, y: 13 }, { x: 5, y: 13 }, { x: 4, y: 13 }]
        ];
        for (const seq of candidates) {
            if (!seq.some(pt => isWall(pt.x, pt.y) || isMovingBlock(pt.x, pt.y))) {
                return seq;
            }
        }
        return [{ x: 1, y: 13 }, { x: 1, y: 12 }, { x: 1, y: 11 }];
    }

    function selectStage(stageNum) {
        ensureAudioContext();
        if (!STAGE_CONFIGS[stageNum]) return;
        currentStage = stageNum;
        syncStageButtons();
        if (gameState === "playing" || gameState === "paused") {
            startNewGame();
        } else {
            resetBoardState();
            gameOverOverlay.classList.remove("active");
            updatePauseControls();
            draw();
        }
    }

    function setMoveDirection(dir) {
        ensureAudioContext();
        if (gameState !== "playing") return;
        if (dir === "up" && direction.y === 0) nextDirection = { x: 0, y: -1 };
        else if (dir === "down" && direction.y === 0) nextDirection = { x: 0, y: 1 };
        else if (dir === "left" && direction.x === 0) nextDirection = { x: -1, y: 0 };
        else if (dir === "right" && direction.x === 0) nextDirection = { x: 1, y: 0 };
    }

    function cycleColor() {
        colorIndex = (colorIndex + 1) % SNAKE_COLORS.length;
        updateColorHUD();
        playColorSound();
        draw();
    }

    function spawnFood() {
        let valid = false;
        let attempts = 0;
        while (!valid && attempts < 2000) {
            attempts++;
            const x = Math.floor(Math.random() * TILE_COUNT);
            const y = Math.floor(Math.random() * TILE_COUNT);
            const onSnake = snake.some(seg => seg.x === x && seg.y === y);
            const onBonus = bonusFood && bonusFood.x === x && bonusFood.y === y;
            if (!onSnake && !onBonus && !isWall(x, y) && !isMovingBlock(x, y)) {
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
        startColorLabel.textContent = c.name;
    }

    function resetBoardState() {
        cancelResetConfirmation();
        clearBonusFood();
        movingBlocks = createStageMovers(currentStage);
        snake = findSafeSpawn();
        direction = { x: 1, y: 0 };
        nextDirection = { x: 1, y: 0 };
        pendingGrowth = 0;
        fruitsEaten = 0;
        score = 0;
        scoreEl.textContent = score;
        highScoreEl.textContent = highScore;
        spawnFood();
        updateColorHUD();
        syncStageButtons();
        updateSpeedHUD();
    }

    function showStartScreen() {
        gameState = "start";
        if (gameLoopInterval) clearInterval(gameLoopInterval);
        resetBoardState();
        gameOverOverlay.classList.remove("active");
        pauseOverlay.classList.remove("active");
        startOverlay.classList.add("active");
        updatePauseControls();
        draw();
    }

    function startNewGame() {
        ensureAudioContext();
        resetBoardState();
        gameState = "playing";
        startOverlay.classList.remove("active");
        pauseOverlay.classList.remove("active");
        gameOverOverlay.classList.remove("active");
        updatePauseControls();
        rescheduleGameLoop();
        draw();
    }

    function triggerGameOver() {
        gameState = "gameover";
        clearInterval(gameLoopInterval);
        clearBonusFood();
        updatePauseControls();
        playGameOverSound();
        syncHighScoreIfNeeded();
        finalScoreText.innerHTML = `A cobrinha colidiu na <b>Fase ${currentStage}</b>!<br>Placar final: <b>${score}</b>`;
        gameOverOverlay.classList.add("active");
    }

    function gameStep() {
        if (gameState !== "playing") return;

        advanceMovingBlocks();

        direction = nextDirection;
        let head = {
            x: snake[0].x + direction.x,
            y: snake[0].y + direction.y
        };

        if (head.x < 0) head.x = TILE_COUNT - 1;
        if (head.x >= TILE_COUNT) head.x = 0;
        if (head.y < 0) head.y = TILE_COUNT - 1;
        if (head.y >= TILE_COUNT) head.y = 0;

        if (snake.some(seg => seg.x === head.x && seg.y === head.y)) {
            triggerGameOver();
            return;
        }

        if (isWall(head.x, head.y) || isMovingBlock(head.x, head.y)) {
            triggerGameOver();
            return;
        }

        const ateNormalFood = head.x === food.x && head.y === food.y;
        const ateBonusFood = bonusFood && head.x === bonusFood.x && head.y === bonusFood.y;

        snake.unshift(head);

        if (ateNormalFood) {
            score += 1;
            fruitsEaten += 1;
            pendingGrowth += 1;
            playEatSound();
            spawnFood();
            if (fruitsEaten % BONUS_EVERY_FRUITS === 0 && !bonusFood) {
                spawnBonusFood();
            }
        }

        if (ateBonusFood) {
            score += bonusFood.points;
            pendingGrowth += bonusFood.growth;
            playBonusCollectSound();
            clearBonusFood();
        }

        if (pendingGrowth > 0) {
            pendingGrowth -= 1;
        } else {
            snake.pop();
        }

        if (snake.some(seg => isMovingBlock(seg.x, seg.y))) {
            draw();
            triggerGameOver();
            return;
        }

        if (ateNormalFood || ateBonusFood) {
            scoreEl.textContent = score;
            syncHighScoreIfNeeded();

            if (ateNormalFood && fruitsEaten >= SPEEDUP_START_FRUITS) {
                rescheduleGameLoop();
            } else {
                updateSpeedHUD();
            }
        }

        draw();
    }

    function draw3DRect(x, y, size, colorMain, colorDark, colorLight) {
        const px = x * size;
        const py = y * size;
        const depth = Math.max(2.5, size * 0.18);

        ctx.fillStyle = colorDark;
        ctx.fillRect(px + 1, py + 1, size - 2, size - 2);

        ctx.fillStyle = colorMain;
        ctx.fillRect(px + 1, py + 1, size - 2 - depth / 2, size - 2 - depth / 2);

        ctx.fillStyle = colorLight;
        ctx.fillRect(px + 2, py + 2, size - 5, Math.max(2, size * 0.12));
        ctx.fillRect(px + 2, py + 2, Math.max(2, size * 0.12), size - 5);
    }

    function draw() {
        for (let r = 0; r < TILE_COUNT; r++) {
            for (let c = 0; c < TILE_COUNT; c++) {
                ctx.fillStyle = (r + c) % 2 === 0 ? "#111622" : "#0e121c";
                ctx.fillRect(c * TILE_SIZE, r * TILE_SIZE, TILE_SIZE, TILE_SIZE);
            }
        }

        const wallPalette = currentStage === 1
            ? { main: "#394466", dark: "#1e2438", light: "#586899" }
            : currentStage === 2
            ? { main: "#465582", dark: "#222a45", light: "#6f83bf" }
            : { main: "#5a3d7a", dark: "#2c1c3d", light: "#8b64b5" };

        for (const w of getActiveWalls()) {
            draw3DRect(w.x, w.y, TILE_SIZE, wallPalette.main, wallPalette.dark, wallPalette.light);
        }

        for (const m of movingBlocks) {
            draw3DRect(m.x, m.y, TILE_SIZE, "#ff5c77", "#7a1c2e", "#ffa3b2");
        }

        ctx.save();
        ctx.font = `${Math.floor(TILE_SIZE - 2)}px Arial`;
        ctx.textAlign = "center";
        ctx.textBaseline = "middle";
        ctx.shadowColor = "rgba(0,0,0,0.65)";
        ctx.shadowBlur = 5;
        ctx.fillText(
            food.emoji,
            food.x * TILE_SIZE + TILE_SIZE / 2,
            food.y * TILE_SIZE + TILE_SIZE / 2 + 1
        );
        ctx.restore();

        if (bonusFood && bonusFood.remainingMs > 0) {
            const bx = bonusFood.x * TILE_SIZE;
            const by = bonusFood.y * TILE_SIZE;
            const ratio = Math.max(0, Math.min(1, bonusFood.remainingMs / BONUS_DURATION_MS));

            ctx.save();
            ctx.fillStyle = "rgba(255, 209, 102, 0.18)";
            ctx.fillRect(bx + 1, by + 1, TILE_SIZE - 2, TILE_SIZE - 2);

            ctx.fillStyle = "rgba(0, 0, 0, 0.55)";
            ctx.fillRect(bx + 2, by + TILE_SIZE - 4, TILE_SIZE - 4, 3);
            ctx.fillStyle = ratio > 0.35 ? "#ffd166" : "#ff4b6e";
            ctx.fillRect(bx + 2, by + TILE_SIZE - 4, (TILE_SIZE - 4) * ratio, 3);

            ctx.font = `${Math.floor(TILE_SIZE - 1)}px Arial`;
            ctx.textAlign = "center";
            ctx.textBaseline = "middle";
            ctx.shadowColor = "rgba(255, 209, 102, 0.85)";
            ctx.shadowBlur = 9;
            ctx.fillText(
                bonusFood.emoji,
                bx + TILE_SIZE / 2,
                by + TILE_SIZE / 2
            );
            ctx.restore();
        }

        const currentColor = SNAKE_COLORS[colorIndex];
        snake.forEach((seg, index) => {
            const isHead = index === 0;
            const main = isHead ? currentColor.head : currentColor.body;
            draw3DRect(seg.x, seg.y, TILE_SIZE, main, currentColor.border, "rgba(255,255,255,0.35)");

            if (isHead) {
                ctx.fillStyle = "#0e1117";
                const cx = seg.x * TILE_SIZE;
                const cy = seg.y * TILE_SIZE;
                const r = Math.max(1.6, TILE_SIZE * 0.1);
                ctx.beginPath();
                ctx.arc(cx + TILE_SIZE * 0.32, cy + TILE_SIZE * 0.32, r, 0, Math.PI * 2);
                ctx.arc(cx + TILE_SIZE * 0.68, cy + TILE_SIZE * 0.32, r, 0, Math.PI * 2);
                ctx.fill();
            }
        });
    }

    window.addEventListener("keydown", (e) => {
        const key = e.key.toLowerCase();
        if (["arrowup", "arrowdown", "arrowleft", "arrowright", " "].includes(key)) {
            e.preventDefault();
        }
        if (gameState === "start" && (key === "enter" || key === " ")) {
            startNewGame();
            return;
        }
        if (key === "p") {
            togglePause();
        } else if (key === "arrowup") setMoveDirection("up");
        else if (key === "arrowdown") setMoveDirection("down");
        else if (key === "arrowleft") setMoveDirection("left");
        else if (key === "arrowright") setMoveDirection("right");
        else if (key === "1") selectStage(1);
        else if (key === "2") selectStage(2);
        else if (key === "3") selectStage(3);
        else if (key === "a") cycleColor();
        else if (key === "b") startNewGame();
    });

    let touchStartX = 0;
    let touchStartY = 0;
    const SWIPE_THRESHOLD = 20;

    gameContainer.addEventListener("touchstart", (e) => {
        ensureAudioContext();
        if (gameState !== "playing") return;
        if (e.touches.length === 1) {
            touchStartX = e.touches[0].clientX;
            touchStartY = e.touches[0].clientY;
            e.preventDefault();
        }
    }, { passive: false });

    gameContainer.addEventListener("touchmove", (e) => {
        if (gameState !== "playing") return;
        if (e.touches.length === 1) {
            const dx = e.touches[0].clientX - touchStartX;
            const dy = e.touches[0].clientY - touchStartY;

            if (Math.abs(dx) > SWIPE_THRESHOLD || Math.abs(dy) > SWIPE_THRESHOLD) {
                if (Math.abs(dx) > Math.abs(dy)) {
                    setMoveDirection(dx > 0 ? "right" : "left");
                } else {
                    setMoveDirection(dy > 0 ? "down" : "up");
                }
                touchStartX = e.touches[0].clientX;
                touchStartY = e.touches[0].clientY;
            }
            e.preventDefault();
        }
    }, { passive: false });

    document.getElementById("btnUp").addEventListener("click", () => setMoveDirection("up"));
    document.getElementById("btnDown").addEventListener("click", () => setMoveDirection("down"));
    document.getElementById("btnLeft").addEventListener("click", () => setMoveDirection("left"));
    document.getElementById("btnRight").addEventListener("click", () => setMoveDirection("right"));
    document.getElementById("btnActionA").addEventListener("click", cycleColor);
    document.getElementById("btnActionB").addEventListener("click", startNewGame);

    showStartScreen();
</script>
</body>
</html>
"""

components.html(game_html, height=965, scrolling=False)
