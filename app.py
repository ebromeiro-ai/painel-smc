import streamlit as st
import streamlit.components.v1 as components
import yfinance as yf
import pandas as pd
import numpy as np
import plotly.graph_objects as go
from plotly.subplots import make_subplots

st.set_page_config(page_title="Painel SMC Pro", layout="wide", initial_sidebar_state="collapsed")

# Estilo CSS Dark Profissional e Cards Responsivos
st.markdown("""
<style>
    .stApp { background-color: #0e1117; color: #fafafa; }
    .banner-venda {
        background: linear-gradient(90deg, #8b0000 0%, #d32f2f 100%);
        color: white; padding: 16px 20px; border-radius: 10px;
        border-left: 8px solid #ff5252; margin-bottom: 14px;
        box-shadow: 0 4px 12px rgba(211, 47, 47, 0.35);
    }
    .banner-compra {
        background: linear-gradient(90deg, #004d26 0%, #008947 100%);
        color: white; padding: 16px 20px; border-radius: 10px;
        border-left: 8px solid #00e676; margin-bottom: 14px;
        box-shadow: 0 4px 12px rgba(0, 200, 83, 0.35);
    }
    .banner-neutro {
        background-color: #1e222d; color: #b2b5be; padding: 16px 20px;
        border-radius: 10px; border-left: 8px solid #787b86; margin-bottom: 14px;
    }
    .grid-plano {
        display: grid; grid-template-columns: repeat(auto-fit, minmax(135px, 1fr));
        gap: 10px; margin-bottom: 14px;
    }
    .card-valor {
        background-color: #161a25; border: 1px solid #2a2e39;
        border-radius: 8px; padding: 10px 12px; text-align: center;
    }
    .card-titulo { font-size: 11px; color: #9ca3af; margin-bottom: 4px; text-transform: uppercase; font-weight: 600; }
    .card-numero { font-size: 18px; font-weight: 800; color: #ffffff; }
    .grid-mtf {
        display: grid; grid-template-columns: repeat(4, 1fr);
        gap: 10px; margin-bottom: 14px;
    }
    .card-mtf {
        background-color: #131722; border: 1px solid #2a2e39;
        border-radius: 8px; padding: 10px; text-align: center; font-size: 12px;
    }
    .card-risco-destaque {
        background-color: #161a25; border: 1px solid #3b82f6;
        border-radius: 10px; padding: 14px; text-align: center;
    }
</style>
""", unsafe_allow_html=True)

st.markdown("### 🎯 Painel SMC & Fluxo Quantitativo")

# ==============================================================================
# 1. RELÓGIO CIRCULAR 24H COM NOMES CURVOS DENTRO DAS FAIXAS (ESTILO FOREX24HR)
# ==============================================================================
with st.expander("🕒 Relógio Mundial 24h, Sessões Institucionais & Cripto 24/7", expanded=True):
    relogio_html = """
    <!DOCTYPE html>
    <html>
    <head>
    <style>
        body {
            margin: 0; padding: 14px 20px; background-color: #0b0e14; color: #e5e7eb;
            font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
            display: flex; flex-wrap: wrap; align-items: center; justify-content: center; gap: 36px;
            border-radius: 12px; border: 1px solid #1f2937;
        }
        .clock-box { position: relative; width: 390px; height: 390px; }
        canvas { width: 390px; height: 390px; }
        .info-box { flex: 1; min-width: 290px; max-width: 520px; padding: 4px 10px; }
        .status-header { font-size: 17px; font-weight: 800; margin-bottom: 8px; color: #ffffff; }
        .golden-pill {
            background: #161b26; border: 1px solid #374151; border-radius: 8px;
            padding: 8px 12px; font-size: 12px; color: #fbbf24; margin-bottom: 10px;
        }
        .markets-list {
            background: #111622; border: 1px solid #1f2937; border-radius: 10px; padding: 8px 14px;
        }
        .market-row {
            display: flex; justify-content: space-between; align-items: center;
            padding: 5px 0; border-bottom: 1px solid #1f2937; font-size: 12.5px;
        }
        .market-row:last-child { border-bottom: none; }
        .dot { height: 8px; width: 8px; border-radius: 50%; display: inline-block; margin-right: 8px; }
        .dot-open { background-color: #00e676; box-shadow: 0 0 8px #00e676; }
        .dot-crypto { background-color: #f59e0b; box-shadow: 0 0 8px #f59e0b; }
        .dot-closed { background-color: #4b5563; }
        .badge-open { color: #00e676; font-weight: 700; font-size: 11.5px; }
        .badge-crypto { color: #fbbf24; font-weight: 700; font-size: 11.5px; }
        .badge-closed { color: #9ca3af; font-size: 11.5px; }
        .legend { display: flex; gap: 14px; font-size: 11px; color: #9ca3af; margin-top: 6px; justify-content: center; }
    </style>
    </head>
    <body>
        <div>
            <div class="clock-box">
                <canvas id="forexClock" width="390" height="390"></canvas>
            </div>
            <div class="legend">
                <span><i class="dot dot-open"></i>Aberto</span>
                <span><i class="dot dot-crypto"></i>Cripto 24/7</span>
                <span><i class="dot dot-closed"></i>Fechado</span>
                <span>🕒 Horário Brasília (BRT)</span>
            </div>
        </div>

        <div class="info-box">
            <div class="status-header" id="mainStatus">Carregando sessões...</div>
            <div class="golden-pill" id="goldenStatus">Calculando janela Londres–Nova York...</div>
            <div class="markets-list" id="marketsList"></div>
        </div>

    <script>
    // Praças financeiras com horário BRT, raio do arco e rótulo curvo dentro da faixa
    const mercados = [
        { nome: "🇧🇷 Brasil (B3)",       label: "BRAZIL",    inicio: 9.0,  fim: 18.0, raio: 54 },
        { nome: "🇦🇺 Sydney (ASX)",      label: "AUSTRALIA", inicio: 19.0, fim: 4.0,  raio: 69 },
        { nome: "🇯🇵 Tóquio (TSE)",      label: "JAPAN",     inicio: 21.0, fim: 6.0,  raio: 84 },
        { nome: "🇨🇳 Xangai (SSE)",      label: "CHINA",     inicio: 22.5, fim: 4.0,  raio: 99 },
        { nome: "🇩🇪 Frankfurt (XETRA)", label: "FRANKFURT", inicio: 4.0,  fim: 13.0, raio: 114 },
        { nome: "🇬🇧 Londres (LSE)",     label: "LONDON",    inicio: 5.0,  fim: 14.0, raio: 129 },
        { nome: "🇺🇸 Nova York (NYSE)",  label: "NEW YORK",  inicio: 10.0, fim: 19.0, raio: 144 }
    ];

    function estaAberto(diaSemana, horaDec, m) {
        if (diaSemana === 6) return false;
        if (diaSemana === 5 && horaDec >= 19.0) return false;
        if (diaSemana === 0 && horaDec < 19.0) return false;
        return m.inicio < m.fim ? (horaDec >= m.inicio && horaDec < m.fim) : (horaDec >= m.inicio || horaDec < m.fim);
    }

    function horaParaAngulo(h) {
        return ((h / 24) * Math.PI * 2) - (Math.PI / 2);
    }

    // Desenha texto curvo letra por letra acompanhando o raio da faixa
    function desenharTextoCurvo(ctx, texto, cx, cy, raio, anguloCentro, aberto) {
        ctx.save();
        ctx.font = "bold 8.5px sans-serif";
        ctx.fillStyle = aberto ? "#06110a" : "#d1d5db";
        ctx.textAlign = "center";
        ctx.textBaseline = "middle";

        // Verifica se o texto está na metade inferior (entre 0 e PI) para inverter e manter leitura natural
        let angNorm = ((anguloCentro % (Math.PI * 2)) + Math.PI * 2) % (Math.PI * 2);
        const naMetadeInferior = (angNorm > 0.15 && angNorm < Math.PI - 0.15);

        const passoAngular = 6.2 / raio; // espaçamento proporcional entre caracteres
        const larguraTotal = (texto.length - 1) * passoAngular;

        for (let i = 0; i < texto.length; i++) {
            const offset = naMetadeInferior
                ? (larguraTotal / 2) - (i * passoAngular)
                : -(larguraTotal / 2) + (i * passoAngular);
            const ang = anguloCentro + offset;

            ctx.save();
            ctx.translate(cx + Math.cos(ang) * raio, cy + Math.sin(ang) * raio);
            ctx.rotate(naMetadeInferior ? ang - Math.PI / 2 : ang + Math.PI / 2);
            ctx.fillText(texto[i], 0, 0);
            ctx.restore();
        }
        ctx.restore();
    }

    function atualizarRelogio() {
        const agora = new Date();
        const dia = agora.getDay();
        const h = agora.getHours();
        const min = agora.getMinutes();
        const seg = agora.getSeconds();
        const horaDec = h + min / 60 + seg / 3600;

        const canvas = document.getElementById("forexClock");
        const ctx = canvas.getContext("2d");
        const cx = 195, cy = 195;

        ctx.clearRect(0, 0, 390, 390);

        // Fundo circular escuro estilo Forex24hr
        ctx.beginPath();
        ctx.arc(cx, cy, 188, 0, Math.PI * 2);
        ctx.fillStyle = "#0e1218";
        ctx.fill();
        ctx.lineWidth = 2;
        ctx.strokeStyle = "#1f2937";
        ctx.stroke();

        // Linhas radiais sutis de hora em hora
        for (let i = 0; i < 24; i++) {
            const ang = horaParaAngulo(i);
            ctx.beginPath();
            ctx.moveTo(cx + Math.cos(ang) * 40, cy + Math.sin(ang) * 40);
            ctx.lineTo(cx + Math.cos(ang) * 165, cy + Math.sin(ang) * 165);
            ctx.strokeStyle = "rgba(255,255,255,0.04)";
            ctx.lineWidth = 1;
            ctx.stroke();

            // Tracinho externo da hora
            ctx.beginPath();
            ctx.moveTo(cx + Math.cos(ang) * 164, cy + Math.sin(ang) * 164);
            ctx.lineTo(cx + Math.cos(ang) * 169, cy + Math.sin(ang) * 169);
            ctx.strokeStyle = "#6b7280";
            ctx.lineWidth = 1.5;
            ctx.stroke();

            // Números externos das 24 horas (0 a 23)
            ctx.fillStyle = "#ffffff";
            ctx.font = "bold 12px sans-serif";
            ctx.textAlign = "center";
            ctx.textBaseline = "middle";
            ctx.fillText(i.toString(), cx + Math.cos(ang) * 178, cy + Math.sin(ang) * 178);

            // Números internos dos minutos a cada 2 horas (5, 10, 15... 60)
            if (i % 2 === 0) {
                const minLabel = i === 0 ? "60" : String((i / 2) * 5);
                ctx.fillStyle = "#6b7280";
                ctx.font = "bold 9px sans-serif";
                ctx.fillText(minLabel, cx + Math.cos(ang) * 156, cy + Math.sin(ang) * 156);
            }
        }

        // Arcos concêntricos das bolsas + nome curvo dentro de cada faixa
        let abertosCount = 0;
        let listaHTML = `
            <div class="market-row" style="background: rgba(245, 158, 11, 0.08); padding: 6px; border-radius: 6px; margin-bottom: 4px;">
                <span><i class="dot dot-crypto"></i><b>₿ Cripto (BTC-USD, ETH-USD, SOL-USD)</b></span>
                <span class="badge-crypto">● ABERTO 24/7</span>
            </div>
        `;
        let lonAberto = false, nyAberto = false;

        mercados.forEach(m => {
            const aberto = estaAberto(dia, horaDec, m);
            if (aberto) abertosCount++;
            if (m.nome.includes("Londres") && aberto) lonAberto = true;
            if (m.nome.includes("Nova York") && aberto) nyAberto = true;

            const angIni = horaParaAngulo(m.inicio);
            const angFim = horaParaAngulo(m.fim);

            ctx.beginPath();
            ctx.arc(cx, cy, m.raio, angIni, angFim);
            ctx.lineWidth = 11.5;
            ctx.lineCap = "butt";
            ctx.strokeStyle = aberto ? "#00e676" : "#222936";
            ctx.stroke();

            // Calcula o ângulo central da faixa para posicionar o nome do país dentro dela
            const duracao = m.inicio < m.fim ? (m.fim - m.inicio) : (24 - m.inicio + m.fim);
            const horaMeio = (m.inicio + duracao / 2) % 24;
            desenharTextoCurvo(ctx, m.label, cx, cy, m.raio, horaParaAngulo(horaMeio), aberto);

            const horaStr = `${String(Math.floor(m.inicio)).padStart(2,'0')}:00 - ${String(Math.floor(m.fim)).padStart(2,'0')}:00`;
            listaHTML += `
                <div class="market-row">
                    <span><i class="dot ${aberto ? 'dot-open' : 'dot-closed'}"></i><b>${m.nome}</b></span>
                    <span class="${aberto ? 'badge-open' : 'badge-closed'}">${aberto ? 'ABERTO AGORA' : horaStr + ' BRT'}</span>
                </div>
            `;
        });

        document.getElementById("marketsList").innerHTML = listaHTML;

        const mainStatus = document.getElementById("mainStatus");
        const goldenStatus = document.getElementById("goldenStatus");
        const horaAtualStr = `${String(h).padStart(2,'0')}:${String(min).padStart(2,'0')}:${String(seg).padStart(2,'0')}`;

        if (abertosCount === 0) {
            mainStatus.innerHTML = `🛑 Bolsas fechadas | ₿ Cripto Ativo (${horaAtualStr})`;
            goldenStatus.innerHTML = "💡 Forex/Ouro pausados até Dom 19:00 BRT. Use BTC-USD, ETH-USD ou SOL-USD para operar agora.";
        } else {
            mainStatus.innerHTML = `🟢 ${abertosCount} bolsa(s) aberta(s) + Cripto 24/7 (${horaAtualStr})`;
            if (lonAberto && nyAberto) {
                goldenStatus.innerHTML = "🔥 GOLDEN HOURS ATIVAS: Sobreposição Londres + Nova York (10:00–14:00 BRT) — Liquidez Máxima!";
                goldenStatus.style.color = "#00e676";
            } else {
                goldenStatus.innerHTML = "⚡ Golden Hours (Overlap Londres–Nova York) ocorrem diariamente das 10:00 às 14:00 BRT.";
                goldenStatus.style.color = "#fbbf24";
            }
        }

        // Ponteiro das Horas (24h - branco grosso)
        const angHora = horaParaAngulo(horaDec);
        ctx.beginPath();
        ctx.moveTo(cx, cy);
        ctx.lineTo(cx + Math.cos(angHora) * 105, cy + Math.sin(angHora) * 105);
        ctx.lineWidth = 4.5;
        ctx.lineCap = "round";
        ctx.strokeStyle = "#ffffff";
        ctx.stroke();

        // Ponteiro dos Minutos (60m - branco longo)
        const angMin = ((min + seg / 60) / 60) * Math.PI * 2 - (Math.PI / 2);
        ctx.beginPath();
        ctx.moveTo(cx, cy);
        ctx.lineTo(cx + Math.cos(angMin) * 148, cy + Math.sin(angMin) * 148);
        ctx.lineWidth = 3;
        ctx.strokeStyle = "#f3f4f6";
        ctx.stroke();

        // Ponteiro dos Segundos (Laranja fino com contrapeso)
        const angSeg = (seg / 60) * Math.PI * 2 - (Math.PI / 2);
        ctx.beginPath();
        ctx.moveTo(cx - Math.cos(angSeg) * 24, cy - Math.sin(angSeg) * 24);
        ctx.lineTo(cx + Math.cos(angSeg) * 160, cy + Math.sin(angSeg) * 160);
        ctx.lineWidth = 1.5;
        ctx.strokeStyle = "#f59e0b";
        ctx.stroke();

        // Pino central
        ctx.beginPath();
        ctx.arc(cx, cy, 4.5, 0, Math.PI * 2);
        ctx.fillStyle = "#f59e0b";
        ctx.fill();
        ctx.beginPath();
        ctx.arc(cx, cy, 1.8, 0, Math.PI * 2);
        ctx.fillStyle = "#0e1218";
        ctx.fill();
    }

    setInterval(atualizarRelogio, 1000);
    atualizarRelogio();
    </script>
    </body>
    </html>
    """
    components.html(relogio_html, height=435)

# ==============================================================================
# 2. BARRA LATERAL: SELETOR RÁPIDO DE ATIVOS E CALIBRAGEM
# ==============================================================================
st.sidebar.header("⚙️ Configurações do Ativo")
ativos_favoritos = [
    "BTC-USD (Bitcoin 24/7)",
    "ETH-USD (Ethereum 24/7)",
    "SOL-USD (Solana 24/7)",
    "EURUSD=X (Euro / Dólar)",
    "GC=F (Ouro XAU/USD)",
    "PETR4.SA (Petrobras)",
    "VALE3.SA (Vale)",
    "Outro (Digitar Código)"
]
escolha_ativo = st.sidebar.selectbox("Ativo Rápido", ativos_favoritos, index=0)
if "Outro" in escolha_ativo:
    ativo = st.sidebar.text_input("Digite o Código Yahoo Finance", value="GBPUSD=X")
else:
    ativo = escolha_ativo.split(" ")[0]

intervalo = st.sidebar.selectbox("Tempo Gráfico (Timeframe)", ["1m", "5m", "15m", "1h", "1d"], index=2)

opcoes_periodo = {
    "1m": ["1d", "5d"],
    "5m": ["5d", "1mo"],
    "15m": ["5d", "1mo"],
    "1h": ["1mo", "3mo", "6mo"],
    "1d": ["3mo", "6mo", "1y", "2y"]
}
periodo = st.sidebar.selectbox("Período Histórico", opcoes_periodo[intervalo], index=len(opcoes_periodo[intervalo]) - 1)

st.sidebar.subheader("🎛️ Calibragem dos Indicadores")
hilo_len = st.sidebar.slider("Período HiLo Activator", 5, 34, 13)
swing_len = st.sidebar.slider("Sensibilidade SMC (Topos/Fundos)", 4, 15, 7)
adx_min = st.sidebar.slider("ADX Mínimo (Força)", 15, 40, 20)
mult_atr = st.sidebar.number_input("Multiplicador Stop Loss (ATR)", value=1.5, step=0.5)
rr_alvo = st.sidebar.number_input("Alvo Stop Gain (Risco x Retorno)", value=2.5, step=0.5)
velas_zoom = st.sidebar.slider("Velas Visíveis no Zoom Inicial", 40, 200, 90)

@st.cache_data(ttl=60)
def carregar_dados(ticker, per, interv):
    df = yf.download(ticker, period=per, interval=interv, progress=False)
    if hasattr(df.columns, "levels"):
        df.columns = df.columns.get_level_values(0)
    df.dropna(inplace=True)
    return df

def calcular_indicadores(df, p_hilo):
    high_low = df["High"] - df["Low"]
    high_close = (df["High"] - df["Close"].shift()).abs()
    low_close = (df["Low"] - df["Close"].shift()).abs()
    tr = pd.concat([high_low, high_close, low_close], axis=1).max(axis=1)
    df["ATR"] = tr.ewm(alpha=1/14, adjust=False).mean()

    up_move = df["High"].diff()
    down_move = -df["Low"].diff()
    plus_dm = np.where((up_move > down_move) & (up_move > 0), up_move, 0.0)
    minus_dm = np.where((down_move > up_move) & (down_move > 0), down_move, 0.0)
    plus_di = 100 * pd.Series(plus_dm, index=df.index).ewm(alpha=1/14, adjust=False).mean() / df["ATR"]
    minus_di = 100 * pd.Series(minus_dm, index=df.index).ewm(alpha=1/14, adjust=False).mean() / df["ATR"]
    dx = (abs(plus_di - minus_di) / (plus_di + minus_di).replace(0, np.nan)) * 100
    df["ADX"] = dx.ewm(alpha=1/14, adjust=False).mean()

    sma_high = df["High"].rolling(p_hilo).mean()
    sma_low = df["Low"].rolling(p_hilo).mean()
    hilo = np.zeros(len(df))
    estados = np.zeros(len(df))
    estado = 1
    for i in range(1, len(df)):
        if df["Close"].iloc[i] > sma_high.iloc[i - 1]:
            estado = 1
        elif df["Close"].iloc[i] < sma_low.iloc[i - 1]:
            estado = -1
        hilo[i] = sma_low.iloc[i] if estado == 1 else sma_high.iloc[i]
        estados[i] = estado

    df["HILO"] = hilo
    df["HILO_ESTADO"] = estados
    df["HILO_ALTA"] = np.where(df["HILO_ESTADO"] == 1, df["HILO"], np.nan)
    df["HILO_BAIXA"] = np.where(df["HILO_ESTADO"] == -1, df["HILO"], np.nan)
    return df

def detectar_smc_mitigado(df, janela):
    obs = []
    topos, fundos = [], []
    for i in range(janela, len(df) - janela):
        if df["High"].iloc[i] == df["High"].iloc[i - janela : i + janela + 1].max():
            topos.append((df.index[i], df["High"].iloc[i]))
            for k in range(i, max(i - 3, 0), -1):
                if df["Close"].iloc[k] > df["Open"].iloc[k]:
                    topo_ob = df["High"].iloc[k]
                    fundo_ob = df["Low"].iloc[k]
                    futuro = df.iloc[i + 1:]
                    rompido = futuro[futuro["Close"] > topo_ob]
                    obs.append({"tipo": -1, "data": df.index[k], "top": topo_ob, "bottom": fundo_ob, "ativo": rompido.empty})
                    break
        if df["Low"].iloc[i] == df["Low"].iloc[i - janela : i + janela + 1].min():
            fundos.append((df.index[i], df["Low"].iloc[i]))
            for k in range(i, max(i - 3, 0), -1):
                if df["Close"].iloc[k] < df["Open"].iloc[k]:
                    topo_ob = df["High"].iloc[k]
                    fundo_ob = df["Low"].iloc[k]
                    futuro = df.iloc[i + 1:]
                    rompido = futuro[futuro["Close"] < fundo_ob]
                    obs.append({"tipo": 1, "data": df.index[k], "top": topo_ob, "bottom": fundo_ob, "ativo": rompido.empty})
                    break
    return [o for o in obs if o["ativo"]], topos, fundos

@st.cache_data(ttl=120)
def analisar_multitimeframe(ticker, p_hilo, adx_filtro):
    tfs = [("1m", "1d"), ("5m", "5d"), ("15m", "5d"), ("1h", "1mo")]
    res = []
    for tf, per in tfs:
        d = carregar_dados(ticker, per, tf)
        if not d.empty and len(d) > p_hilo + 15:
            d = calcular_indicadores(d, p_hilo)
            est = d["HILO_ESTADO"].iloc[-1]
            adx_v = d["ADX"].iloc[-1]
            if est == 1:
                cor = "#00e676"
                txt = "🟢 ALTA"
            else:
                cor = "#ff5252"
                txt = "🔴 BAIXA"
            forca = "Forte" if adx_v >= adx_filtro else "Fraco"
            res.append((tf, txt, cor, f"ADX {adx_v:.0f} ({forca})"))
        else:
            res.append((tf, "⚪ N/D", "#9ca3af", "-"))
    return res

def simular_backtest(df, gatilhos, mult_sl, mult_tp):
    wins, losses = 0, 0
    for idx_time, row in gatilhos.iterrows():
        pos_idx = df.index.get_loc(idx_time)
        if isinstance(pos_idx, slice):
            pos_idx = pos_idx.start
        if pos_idx >= len(df) - 2:
            continue
        ent = row["Close"]
        r = row["ATR"] * mult_sl
        if r <= 0:
            continue
        futuro = df.iloc[pos_idx + 1 : pos_idx + 50]
        if row["Sinal"] == "COMPRA":
            sl, tp = ent - r, ent + (r * mult_tp)
            for _, f_row in futuro.iterrows():
                if f_row["Low"] <= sl:
                    losses += 1
                    break
                if f_row["High"] >= tp:
                    wins += 1
                    break
        else:
            sl, tp = ent + r, ent - (r * mult_tp)
            for _, f_row in futuro.iterrows():
                if f_row["High"] >= sl:
                    losses += 1
                    break
                if f_row["Low"] <= tp:
                    wins += 1
                    break
    total = wins + losses
    win_rate = (wins / total * 100) if total > 0 else 0.0
    saldo_r = (wins * mult_tp) - losses
    return total, wins, losses, win_rate, saldo_r

if ativo:
    df = carregar_dados(ativo, periodo, intervalo)

    if df.empty or len(df) < 35:
        st.error("Sem dados suficientes neste tempo gráfico. Tente selecionar outro período ou ativo.")
    else:
        df = calcular_indicadores(df, hilo_len)
        obs, topos, fundos = detectar_smc_mitigado(df, swing_len)

        df["Sinal"] = "NEUTRO"
        compra = (df["Close"] > df["HILO"]) & (df["ADX"] > adx_min) & (df["HILO"] > 0)
        venda = (df["Close"] < df["HILO"]) & (df["ADX"] > adx_min) & (df["HILO"] > 0)
        df.loc[compra, "Sinal"] = "COMPRA"
        df.loc[venda, "Sinal"] = "VENDA"

        df["Mudanca_Sinal"] = df["Sinal"] != df["Sinal"].shift(1)
        gatilhos_unicos = df[(df["Sinal"] != "NEUTRO") & (df["Mudanca_Sinal"])]

        decimais = 5 if df["Close"].iloc[-1] < 10 else 2

        # Barra de Confluência Multi-Timeframe
        mtf_dados = analisar_multitimeframe(ativo, hilo_len, adx_min)
        cards_mtf = "".join([
            f'<div class="card-mtf" style="border-top: 3px solid {tf_cor};">'
            f'<div style="color: #9ca3af; font-weight: 700;">TIMEFRAME {tf_nome.upper()}</div>'
            f'<div style="font-size: 14px; font-weight: 800; color: {tf_cor}; margin: 2px 0;">{tf_txt}</div>'
            f'<div style="font-size: 11px; color: #9ca3af;">{tf_adx}</div>'
            f'</div>'
            for tf_nome, tf_txt, tf_cor, tf_adx in mtf_dados
        ])
        st.markdown(f'<div class="grid-mtf">{cards_mtf}</div>', unsafe_allow_html=True)

        inicio_zoom_calc = max(0, len(df) - velas_zoom)
        df_recente = df.iloc[inicio_zoom_calc:]
        topos_recentes = [t[1] for t in topos if t[0] >= df_recente.index[0]]
        fundos_recentes = [f[1] for f in fundos if f[0] >= df_recente.index[0]]

        topo_ref = topos_recentes[-1] if topos_recentes else df_recente["High"].max()
        fundo_ref = fundos_recentes[-1] if fundos_recentes else df_recente["Low"].min()
        amplitude_fib = abs(topo_ref - fundo_ref)

        tem_plano = not gatilhos_unicos.empty
        if tem_plano:
            gatilho_exato = gatilhos_unicos.iloc[-1]
            data_sinal = gatilhos_unicos.index[-1]
            direcao = gatilho_exato["Sinal"]
            entrada = gatilho_exato["Close"]
            risco = gatilho_exato["ATR"] * mult_atr
            adx_agora = df["ADX"].iloc[-1]
            hilo_favor = (direcao == "COMPRA" and df["HILO_ESTADO"].iloc[-1] == 1) or (direcao == "VENDA" and df["HILO_ESTADO"].iloc[-1] == -1)

            if direcao == "COMPRA":
                stop_loss = entrada - risco
                alvo_parcial = entrada + (risco * 1.5)
                stop_gain = entrada + (risco * rr_alvo)
                expansao_1618 = max(topo_ref, entrada) + (amplitude_fib * 0.618)
                saida_tecnica = f"Perda do HiLo ({df['HILO'].iloc[-1]:.{decimais}f})"
                classe_banner = "banner-compra" if hilo_favor else "banner-neutro"
                status_forca = "FORÇA CONFIRMADA" if adx_agora >= adx_min else f"ACOMPANHANDO POSIÇÃO (ADX {adx_agora:.1f})"
                icone_dir = f"🟢 {direcao} — {status_forca}" if hilo_favor else "⚪ POSIÇÃO ENCERRADA (HILO VIROU)"
            else:
                stop_loss = entrada + risco
                alvo_parcial = entrada - (risco * 1.5)
                stop_gain = entrada - (risco * rr_alvo)
                expansao_1618 = min(fundo_ref, entrada) - (amplitude_fib * 0.618)
                saida_tecnica = f"Superação do HiLo ({df['HILO'].iloc[-1]:.{decimais}f})"
                classe_banner = "banner-venda" if hilo_favor else "banner-neutro"
                status_forca = "FORÇA CONFIRMADA" if adx_agora >= adx_min else f"ACOMPANHANDO POSIÇÃO (ADX {adx_agora:.1f})"
                icone_dir = f"🔴 {direcao} — {status_forca}" if hilo_favor else "⚪ POSIÇÃO ENCERRADA (HILO VIROU)"

            st.markdown(f'<div class="{classe_banner}"><div style="font-size: 20px; font-weight: 800; letter-spacing: 0.5px;">{icone_dir}</div><div style="font-size: 13px; opacity: 0.95; margin-top: 4px;">Ativo: <b>{ativo.upper()}</b> ({intervalo}) &nbsp;|&nbsp; Gatilho: <b>{data_sinal.strftime("%d/%m %H:%M")}</b> &nbsp;|&nbsp; Trailing Stop: <b>{saida_tecnica}</b></div></div>', unsafe_allow_html=True)

            st.markdown(
                f'<div class="grid-plano">'
                f'<div class="card-valor"><div class="card-titulo">Preço Atual</div><div class="card-numero">{df["Close"].iloc[-1]:.{decimais}f}</div></div>'
                f'<div class="card-valor" style="border-color: #00bcd4;"><div class="card-titulo" style="color: #00e5ff;">Entrada (Gatilho)</div><div class="card-numero" style="color: #00e5ff;">{entrada:.{decimais}f}</div></div>'
                f'<div class="card-valor" style="border-color: #ff5252;"><div class="card-titulo" style="color: #ff5252;">Stop Loss</div><div class="card-numero" style="color: #ff5252;">{stop_loss:.{decimais}f}</div></div>'
                f'<div class="card-valor" style="border-color: #fbbf24;"><div class="card-titulo" style="color: #fbbf24;">Parcial 50% (1.5x)</div><div class="card-numero" style="color: #fbbf24;">{alvo_parcial:.{decimais}f}</div></div>'
                f'<div class="card-valor" style="border-color: #00e676;"><div class="card-titulo" style="color: #00e676;">Stop Gain ({rr_alvo}x)</div><div class="card-numero" style="color: #00e676;">{stop_gain:.{decimais}f}</div></div>'
                f'<div class="card-valor" style="border-color: #e040fb;"><div class="card-titulo" style="color: #ea80fc;">Expansão 161.8%</div><div class="card-numero" style="color: #ea80fc;">{expansao_1618:.{decimais}f}</div></div>'
                f'</div>',
                unsafe_allow_html=True
            )
        else:
            entrada = df["Close"].iloc[-1]
            stop_loss = entrada - (df["ATR"].iloc[-1] * mult_atr)
            stop_gain = entrada + (df["ATR"].iloc[-1] * mult_atr * rr_alvo)
            expansao_1618 = stop_gain
            st.markdown('<div class="banner-neutro"><div style="font-size: 18px; font-weight: 700;">⚪ AGUARDANDO PRIMEIRO GATILHO</div><div style="font-size: 13px; margin-top: 4px;">Nenhum sinal direcional registrado no período selecionado.</div></div>', unsafe_allow_html=True)

        # Gráfico Interativo de Alta Nitidez
        fig = make_subplots(rows=2, cols=1, shared_xaxes=True, vertical_spacing=0.04, row_heights=[0.78, 0.22])

        inicio_plot = max(hilo_len, 15)
        df_plot = df.iloc[inicio_plot:]

        fig.add_trace(go.Candlestick(
            x=df_plot.index, open=df_plot["Open"], high=df_plot["High"],
            low=df_plot["Low"], close=df_plot["Close"], name="Preço",
            increasing_line_color="#00e676", decreasing_line_color="#ff5252",
            increasing_fillcolor="#00e676", decreasing_fillcolor="#ff5252"
        ), row=1, col=1)

        fig.add_trace(go.Scatter(
            x=df_plot.index, y=df_plot["HILO_ALTA"], mode="lines", name=f"HiLo Alta ({hilo_len})",
            line=dict(color="#00e676", width=2.2), connectgaps=False
        ), row=1, col=1)

        fig.add_trace(go.Scatter(
            x=df_plot.index, y=df_plot["HILO_BAIXA"], mode="lines", name=f"HiLo Baixa ({hilo_len})",
            line=dict(color="#ff5252", width=2.2), connectgaps=False
        ), row=1, col=1)

        for ob in obs[-6:]:
            cor_ob = "rgba(0, 230, 118, 0.18)" if ob["tipo"] == 1 else "rgba(255, 82, 82, 0.18)"
            borda_ob = "rgba(0, 230, 118, 0.45)" if ob["tipo"] == 1 else "rgba(255, 82, 82, 0.45)"
            fig.add_shape(
                type="rect", x0=ob["data"], x1=df_plot.index[-1], y0=ob["bottom"], y1=ob["top"],
                fillcolor=cor_ob, line=dict(color=borda_ob, width=1), row=1, col=1
            )

        if tem_plano:
            pos_entrada = "bottom left" if direcao == "VENDA" else "top left"
            pos_stop = "top left" if direcao == "VENDA" else "bottom left"

            niveis = [
                (entrada, "#00e5ff", "solid", f"ENTRADA: {entrada:.{decimais}f}", pos_entrada),
                (stop_loss, "#ff5252", "dash", f"STOP LOSS: {stop_loss:.{decimais}f}", pos_stop),
                (stop_gain, "#00e676", "dash", f"STOP GAIN: {stop_gain:.{decimais}f}", "top left"),
                (expansao_1618, "#ea80fc", "dot", f"EXPANSÃO 161.8%: {expansao_1618:.{decimais}f}", "bottom left")
            ]
            for valor, cor, estilo, texto, pos in niveis:
                fig.add_hline(
                    y=valor, line_color=cor, line_dash=estilo, line_width=1.6,
                    annotation_text=texto, annotation_position=pos,
                    annotation_font=dict(color=cor, size=11), row=1, col=1
                )

        fig.add_trace(go.Scatter(
            x=df_plot.index, y=df_plot["ADX"], mode="lines", name="ADX (14)", line=dict(color="#ffd600", width=1.6)
        ), row=2, col=1)
        fig.add_hline(y=adx_min, line_dash="dash", line_color="#787b86", row=2, col=1)

        idx_zoom_ini = max(0, len(df_plot) - velas_zoom)
        data_zoom_ini = df_plot.index[idx_zoom_ini]
        data_zoom_fim = df_plot.index[-1] + (df_plot.index[-1] - df_plot.index[-2]) * 4

        df_zoom = df_plot.iloc[idx_zoom_ini:]
        y_min = min(df_zoom["Low"].min(), stop_gain if tem_plano else df_zoom["Low"].min()) * 0.999
        y_max = max(df_zoom["High"].max(), stop_loss if tem_plano else df_zoom["High"].max()) * 1.001

        fig.update_layout(
            height=550,
            paper_bgcolor="#0e1117",
            plot_bgcolor="#131722",
            font=dict(color="#d1d4dc"),
            xaxis_rangeslider_visible=False,
            margin=dict(l=5, r=5, t=25, b=10),
            legend=dict(orientation="h", yanchor="bottom", y=1.01, xanchor="left", x=0),
            xaxis=dict(range=[data_zoom_ini, data_zoom_fim], gridcolor="#1e222d"),
            xaxis2=dict(range=[data_zoom_ini, data_zoom_fim], gridcolor="#1e222d"),
            yaxis=dict(range=[y_min, y_max], gridcolor="#1e222d", side="right"),
            yaxis2=dict(gridcolor="#1e222d", side="right")
        )

        st.plotly_chart(fig, use_container_width=True, config={"displayModeBar": False})

        # ==============================================================================
        # 3. CALCULADORA DE RISCO, TAMANHO DE LOTE E SAÍDA PARCIAL
        # ==============================================================================
        st.markdown("---")
        st.markdown("#### 🧮 Calculadora de Risco, Tamanho de Lote & Saída Parcial")

        default_contrato = 2 if "-USD" in ativo.upper() or ".SA" in ativo.upper() else (1 if "GC=F" in ativo.upper() else 0)
        col_r1, col_r2, col_r3 = st.columns(3)
        with col_r1:
            capital = st.number_input("💰 Banca / Saldo ($ ou R$)", min_value=10.0, value=1000.0, step=100.0)
        with col_r2:
            risco_pct = st.number_input("⚠️ Risco por Operação (%)", min_value=0.1, max_value=20.0, value=1.0, step=0.25)
        with col_r3:
            tipo_contrato = st.selectbox(
                "📊 Tipo de Contrato",
                ["Forex (1 Lote = 100.000 unid.)", "Ouro XAU/USD (1 Lote = 100 oz)", "Cripto / Ações (Unidades Diretas)"],
                index=default_contrato
            )

        risco_dinheiro = capital * (risco_pct / 100.0)
        distancia_stop = abs(entrada - stop_loss)

        if distancia_stop > 0:
            unidades_totais = risco_dinheiro / distancia_stop
            if "Forex" in tipo_contrato:
                lote_final = unidades_totais / 100000.0
                label_lote = f"{lote_final:.2f} Lotes"
                label_parcial = f"{lote_final/2:.2f} Lotes"
            elif "Ouro" in tipo_contrato:
                lote_final = unidades_totais / 100.0
                label_lote = f"{lote_final:.2f} Lotes"
                label_parcial = f"{lote_final/2:.2f} Lotes"
            else:
                label_lote = f"{unidades_totais:.4f} Unid."
                label_parcial = f"{unidades_totais/2:.4f} Unid."
        else:
            label_lote = "0.00"
            label_parcial = "0.00"

        lucro_estimado = risco_dinheiro * rr_alvo

        st.markdown(
            f'<div class="grid-plano" style="margin-top: 10px;">'
            f'<div class="card-risco-destaque" style="border-color: #ff5252;"><div class="card-titulo" style="color: #ff5252;">Risco Máximo (Stop Loss)</div><div class="card-numero" style="color: #ff5252;">- {risco_dinheiro:.2f}</div></div>'
            f'<div class="card-risco-destaque" style="border-color: #3b82f6; background-color: #172033;"><div class="card-titulo" style="color: #60a5fa;">Tamanho Total da Ordem</div><div class="card-numero" style="color: #60a5fa;">{label_lote}</div></div>'
            f'<div class="card-risco-destaque" style="border-color: #fbbf24;"><div class="card-titulo" style="color: #fbbf24;">Parcial 50% (Alvo 1.5x)</div><div class="card-numero" style="color: #fbbf24;">{label_parcial} (+{risco_dinheiro*0.75:.2f})</div></div>'
            f'<div class="card-risco-destaque" style="border-color: #00e676;"><div class="card-titulo" style="color: #00e676;">Alvo Final ({rr_alvo}x)</div><div class="card-numero" style="color: #00e676;">+ {lucro_estimado:.2f}</div></div>'
            f'</div>',
            unsafe_allow_html=True
        )

        # ==============================================================================
        # 4. PLACAR DE BACKTEST DA CALIBRAGEM + HISTÓRICO DOS ÚLTIMOS GATILHOS
        # ==============================================================================
        total_ops, wins, losses, win_rate, saldo_r = simular_backtest(df, gatilhos_unicos, mult_atr, rr_alvo)
        cor_saldo = "#00e676" if saldo_r >= 0 else "#ff5252"

        st.markdown("#### 📊 Auditoria de Performance (Backtest da Calibragem Atual)")
        st.markdown(
            f'<div class="grid-plano">'
            f'<div class="card-valor"><div class="card-titulo">Sinais Testados</div><div class="card-numero">{total_ops} ops ({wins}W / {losses}L)</div></div>'
            f'<div class="card-valor"><div class="card-titulo">Taxa de Acerto (Win Rate)</div><div class="card-numero" style="color: #00e5ff;">{win_rate:.1f}%</div></div>'
            f'<div class="card-valor" style="border-color: {cor_saldo};"><div class="card-titulo">Resultado Acumulado</div><div class="card-numero" style="color: {cor_saldo};">{saldo_r:+.1f} R (Riscos)</div></div>'
            f'</div>',
            unsafe_allow_html=True
        )

        st.markdown("#### 📜 Histórico dos Últimos Gatilhos (Viradas de Tendência)")
        if not gatilhos_unicos.empty:
            hist = gatilhos_unicos[["Sinal", "Close", "ADX", "ATR"]].tail(10).iloc[::-1].copy()
            hist.index = hist.index.strftime("%d/%m/%Y %H:%M")
            hist["Sinal"] = hist["Sinal"].map({"COMPRA": "🟢 COMPRA", "VENDA": "🔴 VENDA"})
            hist["Close"] = hist["Close"].map(lambda x: f"{x:.{decimais}f}")
            hist["ADX"] = hist["ADX"].map(lambda x: f"{x:.1f}")
            hist["ATR"] = hist["ATR"].map(lambda x: f"{x:.{decimais}f}")
            hist.columns = ["Direção", "Preço Gatilho", "Força ADX", "Volatilidade ATR"]
            st.dataframe(hist, use_container_width=True)
        else:
            st.caption("Nenhuma virada recente registrada no período selecionado.")
