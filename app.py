import streamlit as st
import streamlit.components.v1 as components
import yfinance as yf
import pandas as pd
import numpy as np
import plotly.graph_objects as go
from plotly.subplots import make_subplots

st.set_page_config(page_title="Terminal SMC Pro | Cockpit Institucional", layout="wide", initial_sidebar_state="collapsed")

# ==============================================================================
# ESTILO GLASSMORPHISM & TIPOGRAFIA INSTITUCIONAL (JETBRAINS MONO)
# ==============================================================================
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;600;700;800&family=JetBrains+Mono:wght@600;700;800&display=swap');

    .stApp {
        background: radial-gradient(circle at top right, #111827 0%, #090d16 55%, #06090f 100%);
        color: #f3f4f6;
        font-family: 'Inter', sans-serif;
    }
    .mono { font-family: 'JetBrains Mono', monospace; }

    .header-cockpit {
        display: flex; justify-content: space-between; align-items: center;
        background: rgba(17, 24, 39, 0.75); backdrop-filter: blur(10px);
        border: 1px solid rgba(55, 65, 81, 0.6); border-radius: 12px;
        padding: 10px 18px; margin-bottom: 12px;
    }
    .badge-live {
        background: rgba(0, 230, 118, 0.14); color: #00e676;
        border: 1px solid rgba(0, 230, 118, 0.45); padding: 4px 10px;
        border-radius: 20px; font-size: 11px; font-weight: 700; letter-spacing: 0.6px;
    }

    /* Banners de Sinal com Brilho Direcional */
    .banner-venda {
        background: linear-gradient(90deg, rgba(139, 0, 0, 0.9) 0%, rgba(211, 47, 47, 0.85) 100%);
        color: white; padding: 13px 18px; border-radius: 10px;
        border-left: 6px solid #ff5252; margin-bottom: 12px;
        box-shadow: 0 0 22px rgba(255, 82, 82, 0.25);
    }
    .banner-compra {
        background: linear-gradient(90deg, rgba(0, 77, 38, 0.92) 0%, rgba(0, 137, 71, 0.85) 100%);
        color: white; padding: 13px 18px; border-radius: 10px;
        border-left: 6px solid #00e676; margin-bottom: 12px;
        box-shadow: 0 0 22px rgba(0, 230, 118, 0.25);
    }
    .banner-neutro {
        background: rgba(30, 34, 45, 0.8); color: #9ca3af; padding: 13px 18px;
        border-radius: 10px; border-left: 6px solid #6b7280; margin-bottom: 12px;
    }

    /* Cards Glassmorphism */
    .grid-plano {
        display: grid; grid-template-columns: repeat(6, 1fr);
        gap: 8px; margin-bottom: 12px;
    }
    .card-valor {
        background: rgba(22, 27, 38, 0.78); backdrop-filter: blur(8px);
        border: 1px solid rgba(75, 85, 99, 0.45);
        border-radius: 8px; padding: 9px 10px; text-align: center;
    }
    .card-titulo { font-size: 10px; color: #9ca3af; margin-bottom: 3px; text-transform: uppercase; font-weight: 700; letter-spacing: 0.4px; }
    .card-numero { font-family: 'JetBrains Mono', monospace; font-size: 16px; font-weight: 800; color: #ffffff; }

    .grid-mtf {
        display: grid; grid-template-columns: repeat(4, 1fr);
        gap: 8px; margin-bottom: 12px;
    }
    .card-mtf {
        background: rgba(19, 23, 34, 0.85); border: 1px solid rgba(55, 65, 81, 0.6);
        border-radius: 8px; padding: 7px 8px; text-align: center; font-size: 11.5px;
    }

    /* Painel Lateral de Execução (Cockpit Direito) */
    .cockpit-box {
        background: rgba(17, 24, 39, 0.78); backdrop-filter: blur(10px);
        border: 1px solid rgba(55, 65, 81, 0.65); border-radius: 12px;
        padding: 12px 14px; margin-bottom: 12px;
    }
    .cockpit-title {
        font-size: 12px; font-weight: 800; text-transform: uppercase;
        letter-spacing: 0.7px; color: #93c5fd; margin-bottom: 8px;
        border-bottom: 1px solid rgba(55, 65, 81, 0.6); padding-bottom: 6px;
    }
    .exec-grid {
        display: grid; grid-template-columns: 1fr 1fr; gap: 8px; margin-top: 8px;
    }
    .exec-card {
        background: rgba(15, 23, 42, 0.9); border: 1px solid #334155;
        border-radius: 8px; padding: 8px; text-align: center;
    }
    .radar-grid {
        display: grid; grid-template-columns: repeat(auto-fit, minmax(155px, 1fr));
        gap: 8px; margin-bottom: 10px;
    }
    .radar-card {
        background: rgba(17, 24, 39, 0.85); border: 1px solid rgba(55, 65, 81, 0.65);
        border-radius: 8px; padding: 8px 10px;
    }
</style>
""", unsafe_allow_html=True)

# ==============================================================================
# FUNÇÕES QUANTITATIVAS, SMC, VWAP, FVG E BACKTEST
# ==============================================================================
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

    # HiLo Activator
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

    # VWAP Institucional Móvel (Ancorada na janela de 48 períodos)
    tp = (df["High"] + df["Low"] + df["Close"]) / 3.0
    vol = df["Volume"].replace(0, 1)
    df["VWAP"] = (tp * vol).rolling(48, min_periods=1).sum() / vol.rolling(48, min_periods=1).sum()
    return df

def detectar_smc_e_fvg(df, janela):
    obs, fvgs = [], []
    topos, fundos = [], []

    for i in range(janela, len(df) - janela):
        if df["High"].iloc[i] == df["High"].iloc[i - janela : i + janela + 1].max():
            topos.append((df.index[i], df["High"].iloc[i]))
            for k in range(i, max(i - 3, 0), -1):
                if df["Close"].iloc[k] > df["Open"].iloc[k]:
                    topo_ob, fundo_ob = df["High"].iloc[k], df["Low"].iloc[k]
                    rompido = df.iloc[i + 1:][df.iloc[i + 1:]["Close"] > topo_ob]
                    obs.append({"tipo": -1, "data": df.index[k], "top": topo_ob, "bottom": fundo_ob, "ativo": rompido.empty})
                    break
        if df["Low"].iloc[i] == df["Low"].iloc[i - janela : i + janela + 1].min():
            fundos.append((df.index[i], df["Low"].iloc[i]))
            for k in range(i, max(i - 3, 0), -1):
                if df["Close"].iloc[k] < df["Open"].iloc[k]:
                    topo_ob, fundo_ob = df["High"].iloc[k], df["Low"].iloc[k]
                    rompido = df.iloc[i + 1:][df.iloc[i + 1:]["Close"] < fundo_ob]
                    obs.append({"tipo": 1, "data": df.index[k], "top": topo_ob, "bottom": fundo_ob, "ativo": rompido.empty})
                    break

    # Fair Value Gaps (FVG - Desequilíbrio institucional de 3 candles)
    for i in range(2, len(df)):
        # FVG de Alta
        if df["Low"].iloc[i] > df["High"].iloc[i - 2]:
            futuro = df.iloc[i + 1:]
            mitigado = not futuro[futuro["Low"] <= df["High"].iloc[i - 2]].empty
            if not mitigado:
                fvgs.append({"tipo": 1, "data": df.index[i - 1], "top": df["Low"].iloc[i], "bottom": df["High"].iloc[i - 2]})
        # FVG de Baixa
        elif df["High"].iloc[i] < df["Low"].iloc[i - 2]:
            futuro = df.iloc[i + 1:]
            mitigado = not futuro[futuro["High"] >= df["Low"].iloc[i - 2]].empty
            if not mitigado:
                fvgs.append({"tipo": -1, "data": df.index[i - 1], "top": df["Low"].iloc[i - 2], "bottom": df["High"].iloc[i]})

    return [o for o in obs if o["ativo"]], fvgs[-5:], topos, fundos

@st.cache_data(ttl=120)
def analisar_multitimeframe(ticker, p_hilo, adx_filtro):
    tfs = [("1m", "1d"), ("5m", "5d"), ("15m", "5d"), ("1h", "1mo")]
    res = []
    for tf, per in tfs:
        d = carregar_dados(ticker, per, tf)
        if not d.empty and len(d) > p_hilo + 15:
            d = calcular_indicadores(d, p_hilo)
            est = int(d["HILO_ESTADO"].iloc[-1])
            adx_v = float(d["ADX"].iloc[-1])
            cor = "#00e676" if est == 1 else "#ff5252"
            txt = "🟢 ALTA" if est == 1 else "🔴 BAIXA"
            forca = "Forte" if adx_v >= adx_filtro else "Fraco"
            res.append({"tf": tf, "est": est, "txt": txt, "cor": cor, "adx": adx_v, "info": f"ADX {adx_v:.0f} ({forca})"})
        else:
            res.append({"tf": tf, "est": 0, "txt": "⚪ N/D", "cor": "#9ca3af", "adx": 0.0, "info": "-"})
    return res

@st.cache_data(ttl=120)
def varrer_radar_mercado(lista_tickers, p_hilo, adx_filtro):
    cards = []
    for tk in lista_tickers:
        d = carregar_dados(tk, "5d", "15m")
        if not d.empty and len(d) > p_hilo + 15:
            d = calcular_indicadores(d, p_hilo)
            est = int(d["HILO_ESTADO"].iloc[-1])
            adx_v = float(d["ADX"].iloc[-1])
            preco = float(d["Close"].iloc[-1])
            vwap_v = float(d["VWAP"].iloc[-1])

            score = 25
            if adx_v >= adx_filtro:
                score += 35
            if (est == 1 and preco >= vwap_v) or (est == -1 and preco <= vwap_v):
                score += 40

            dec = 5 if preco < 10 else 2
            cards.append({
                "ticker": tk,
                "preco": f"{preco:.{dec}f}",
                "dir": "🟢 COMPRA" if est == 1 else "🔴 VENDA",
                "cor": "#00e676" if est == 1 else "#ff5252",
                "adx": f"{adx_v:.0f}",
                "score": score
            })
    return cards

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

# ==============================================================================
# BARRA LATERAL (CONFIGURAÇÕES E CALIBRAGEM)
# ==============================================================================
st.sidebar.header("⚙️ Configurações do Terminal")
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
escolha_ativo = st.sidebar.selectbox("Ativo em Operação", ativos_favoritos, index=2)
if "Outro" in escolha_ativo:
    ativo = st.sidebar.text_input("Código Yahoo Finance", value="GBPUSD=X")
else:
    ativo = escolha_ativo.split(" ")[0]

intervalo = st.sidebar.selectbox("Tempo Gráfico Principal", ["1m", "5m", "15m", "1h", "1d"], index=2)
opcoes_periodo = {
    "1m": ["1d", "5d"],
    "5m": ["5d", "1mo"],
    "15m": ["5d", "1mo"],
    "1h": ["1mo", "3mo", "6mo"],
    "1d": ["3mo", "6mo", "1y", "2y"]
}
periodo = st.sidebar.selectbox("Janela Histórica", opcoes_periodo[intervalo], index=len(opcoes_periodo[intervalo]) - 1)

st.sidebar.subheader("🎛️ Calibragem Quantitativa")
hilo_len = st.sidebar.slider("Período HiLo Activator", 5, 34, 13)
swing_len = st.sidebar.slider("Sensibilidade SMC (Topos/Fundos)", 4, 15, 7)
adx_min = st.sidebar.slider("ADX Mínimo (Força)", 15, 40, 20)
mult_atr = st.sidebar.number_input("Multiplicador Stop Loss (ATR)", value=1.5, step=0.5)
rr_alvo = st.sidebar.number_input("Alvo Stop Gain (Risco x Retorno)", value=2.5, step=0.5)
velas_zoom = st.sidebar.slider("Velas Visíveis no Zoom Inicial", 40, 200, 90)
mostrar_vwap = st.sidebar.checkbox("Exibir VWAP Institucional", value=True)
mostrar_fvg = st.sidebar.checkbox("Exibir Fair Value Gaps (FVG)", value=True)

# ==============================================================================
# CABEÇALHO DO TERMINAL + RADAR MULTI-ATIVOS + RELÓGIO MUNDIAL
# ==============================================================================
st.markdown(
    f'<div class="header-cockpit">'
    f'<div><span style="font-size: 18px; font-weight: 800; color: #ffffff;">⚡ TERMINAL SMC & FLUXO QUANTITATIVO</span>'
    f'<span style="font-size: 12px; color: #9ca3af; margin-left: 12px;">Smart Money Concepts • HiLo {hilo_len} • VWAP • ADX</span></div>'
    f'<div class="badge-live">● LIVE FEED • {ativo.upper()} ({intervalo})</div>'
    f'</div>',
    unsafe_allow_html=True
)

# Radar Multi-Ativos (Screener 15m ao vivo)
radar_lista = ["BTC-USD", "ETH-USD", "SOL-USD", "EURUSD=X", "GC=F", "PETR4.SA", "VALE3.SA"]
radar_dados = varrer_radar_mercado(radar_lista, hilo_len, adx_min)
if radar_dados:
    cards_radar_html = "".join([
        f'<div class="radar-card" style="border-left: 3px solid {r["cor"]};">'
        f'<div style="display:flex; justify-content:space-between; font-size:11px; font-weight:800;">'
        f'<span style="color:#f3f4f6;">{r["ticker"]}</span><span style="color:{r["cor"]};">{r["dir"]}</span></div>'
        f'<div class="mono" style="font-size:14px; font-weight:800; color:#ffffff; margin:2px 0;">{r["preco"]}</div>'
        f'<div style="display:flex; justify-content:space-between; font-size:10px; color:#9ca3af;">'
        f'<span>ADX {r["adx"]}</span><span style="color:#fbbf24; font-weight:700;">Score {r["score"]}%</span></div>'
        f'</div>'
        for r in radar_dados
    ])
    st.markdown(f'<div class="radar-grid">{cards_radar_html}</div>', unsafe_allow_html=True)

# Relógio Circular 24h com Nomes Curvos (Expansível)
with st.expander("🕒 Relógio Mundial 24h, Sessões Institucionais & Cripto 24/7 (Clique para abrir/fechar)", expanded=False):
    relogio_html = """
    <!DOCTYPE html>
    <html>
    <head>
    <style>
        body {
            margin: 0; padding: 12px 18px; background-color: #0b0e14; color: #e5e7eb;
            font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
            display: flex; flex-wrap: wrap; align-items: center; justify-content: center; gap: 36px;
            border-radius: 12px; border: 1px solid #1f2937;
        }
        .clock-box { position: relative; width: 370px; height: 370px; }
        canvas { width: 370px; height: 370px; }
        .info-box { flex: 1; min-width: 290px; max-width: 520px; padding: 4px 10px; }
        .status-header { font-size: 16px; font-weight: 800; margin-bottom: 8px; color: #ffffff; }
        .golden-pill {
            background: #161b26; border: 1px solid #374151; border-radius: 8px;
            padding: 8px 12px; font-size: 12px; color: #fbbf24; margin-bottom: 10px;
        }
        .markets-list {
            background: #111622; border: 1px solid #1f2937; border-radius: 10px; padding: 8px 14px;
        }
        .market-row {
            display: flex; justify-content: space-between; align-items: center;
            padding: 4.5px 0; border-bottom: 1px solid #1f2937; font-size: 12px;
        }
        .market-row:last-child { border-bottom: none; }
        .dot { height: 8px; width: 8px; border-radius: 50%; display: inline-block; margin-right: 8px; }
        .dot-open { background-color: #00e676; box-shadow: 0 0 8px #00e676; }
        .dot-crypto { background-color: #f59e0b; box-shadow: 0 0 8px #f59e0b; }
        .dot-closed { background-color: #4b5563; }
        .badge-open { color: #00e676; font-weight: 700; font-size: 11px; }
        .badge-crypto { color: #fbbf24; font-weight: 700; font-size: 11px; }
        .badge-closed { color: #9ca3af; font-size: 11px; }
        .legend { display: flex; gap: 14px; font-size: 11px; color: #9ca3af; margin-top: 6px; justify-content: center; }
    </style>
    </head>
    <body>
        <div>
            <div class="clock-box"><canvas id="forexClock" width="370" height="370"></canvas></div>
            <div class="legend">
                <span><i class="dot dot-open"></i>Aberto</span>
                <span><i class="dot dot-crypto"></i>Cripto 24/7</span>
                <span><i class="dot dot-closed"></i>Fechado</span>
                <span>🕒 Brasília (BRT)</span>
            </div>
        </div>
        <div class="info-box">
            <div class="status-header" id="mainStatus">Carregando sessões...</div>
            <div class="golden-pill" id="goldenStatus">Calculando janela Londres–Nova York...</div>
            <div class="markets-list" id="marketsList"></div>
        </div>
    <script>
    const mercados = [
        { nome: "🇧🇷 Brasil (B3)",       label: "BRAZIL",    inicio: 9.0,  fim: 18.0, raio: 50 },
        { nome: "🇦🇺 Sydney (ASX)",      label: "AUSTRALIA", inicio: 19.0, fim: 4.0,  raio: 64 },
        { nome: "🇯🇵 Tóquio (TSE)",      label: "JAPAN",     inicio: 21.0, fim: 6.0,  raio: 78 },
        { nome: "🇨🇳 Xangai (SSE)",      label: "CHINA",     inicio: 22.5, fim: 4.0,  raio: 92 },
        { nome: "🇩🇪 Frankfurt (XETRA)", label: "FRANKFURT", inicio: 4.0,  fim: 13.0, raio: 106 },
        { nome: "🇬🇧 Londres (LSE)",     label: "LONDON",    inicio: 5.0,  fim: 14.0, raio: 120 },
        { nome: "🇺🇸 Nova York (NYSE)",  label: "NEW YORK",  inicio: 10.0, fim: 19.0, raio: 134 }
    ];
    function estaAberto(diaSemana, horaDec, m) {
        if (diaSemana === 6) return false;
        if (diaSemana === 5 && horaDec >= 19.0) return false;
        if (diaSemana === 0 && horaDec < 19.0) return false;
        return m.inicio < m.fim ? (horaDec >= m.inicio && horaDec < m.fim) : (horaDec >= m.inicio || horaDec < m.fim);
    }
    function horaParaAngulo(h) { return ((h / 24) * Math.PI * 2) - (Math.PI / 2); }
    function desenharTextoCurvo(ctx, texto, cx, cy, raio, anguloCentro, aberto) {
        ctx.save();
        ctx.font = "bold 8px sans-serif";
        ctx.fillStyle = aberto ? "#06110a" : "#d1d5db";
        ctx.textAlign = "center"; ctx.textBaseline = "middle";
        let angNorm = ((anguloCentro % (Math.PI * 2)) + Math.PI * 2) % (Math.PI * 2);
        const naMetadeInferior = (angNorm > 0.15 && angNorm < Math.PI - 0.15);
        const passoAngular = 6.0 / raio;
        const larguraTotal = (texto.length - 1) * passoAngular;
        for (let i = 0; i < texto.length; i++) {
            const offset = naMetadeInferior ? (larguraTotal / 2) - (i * passoAngular) : -(larguraTotal / 2) + (i * passoAngular);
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
        const dia = agora.getDay(), h = agora.getHours(), min = agora.getMinutes(), seg = agora.getSeconds();
        const horaDec = h + min / 60 + seg / 3600;
        const canvas = document.getElementById("forexClock");
        const ctx = canvas.getContext("2d");
        const cx = 185, cy = 185;
        ctx.clearRect(0, 0, 370, 370);
        ctx.beginPath(); ctx.arc(cx, cy, 178, 0, Math.PI * 2);
        ctx.fillStyle = "#0e1218"; ctx.fill(); ctx.lineWidth = 2; ctx.strokeStyle = "#1f2937"; ctx.stroke();
        for (let i = 0; i < 24; i++) {
            const ang = horaParaAngulo(i);
            ctx.beginPath(); ctx.moveTo(cx + Math.cos(ang) * 38, cy + Math.sin(ang) * 38);
            ctx.lineTo(cx + Math.cos(ang) * 155, cy + Math.sin(ang) * 155);
            ctx.strokeStyle = "rgba(255,255,255,0.04)"; ctx.lineWidth = 1; ctx.stroke();
            ctx.fillStyle = "#ffffff"; ctx.font = "bold 11.5px sans-serif";
            ctx.textAlign = "center"; ctx.textBaseline = "middle";
            ctx.fillText(i.toString(), cx + Math.cos(ang) * 168, cy + Math.sin(ang) * 168);
            if (i % 2 === 0) {
                const minLabel = i === 0 ? "60" : String((i / 2) * 5);
                ctx.fillStyle = "#6b7280"; ctx.font = "bold 8.5px sans-serif";
                ctx.fillText(minLabel, cx + Math.cos(ang) * 147, cy + Math.sin(ang) * 147);
            }
        }
        let abertosCount = 0, lonAberto = false, nyAberto = false;
        let listaHTML = `<div class="market-row" style="background: rgba(245, 158, 11, 0.08); padding: 5px 6px; border-radius: 6px; margin-bottom: 4px;"><span><i class="dot dot-crypto"></i><b>₿ Cripto (BTC / ETH / SOL)</b></span><span class="badge-crypto">● ABERTO 24/7</span></div>`;
        mercados.forEach(m => {
            const aberto = estaAberto(dia, horaDec, m);
            if (aberto) abertosCount++;
            if (m.nome.includes("Londres") && aberto) lonAberto = true;
            if (m.nome.includes("Nova York") && aberto) nyAberto = true;
            ctx.beginPath(); ctx.arc(cx, cy, m.raio, horaParaAngulo(m.inicio), horaParaAngulo(m.fim));
            ctx.lineWidth = 11; ctx.lineCap = "butt"; ctx.strokeStyle = aberto ? "#00e676" : "#222936"; ctx.stroke();
            const duracao = m.inicio < m.fim ? (m.fim - m.inicio) : (24 - m.inicio + m.fim);
            desenharTextoCurvo(ctx, m.label, cx, cy, m.raio, horaParaAngulo((m.inicio + duracao / 2) % 24), aberto);
            const horaStr = `${String(Math.floor(m.inicio)).padStart(2,'0')}:00 - ${String(Math.floor(m.fim)).padStart(2,'0')}:00`;
            listaHTML += `<div class="market-row"><span><i class="dot ${aberto ? 'dot-open' : 'dot-closed'}"></i><b>${m.nome}</b></span><span class="${aberto ? 'badge-open' : 'badge-closed'}">${aberto ? 'ABERTO AGORA' : horaStr + ' BRT'}</span></div>`;
        });
        document.getElementById("marketsList").innerHTML = listaHTML;
        const mainStatus = document.getElementById("mainStatus"), goldenStatus = document.getElementById("goldenStatus");
        const horaAtualStr = `${String(h).padStart(2,'0')}:${String(min).padStart(2,'0')}:${String(seg).padStart(2,'0')}`;
        if (abertosCount === 0) {
            mainStatus.innerHTML = `🛑 Bolsas fechadas | ₿ Cripto Ativo (${horaAtualStr})`;
            goldenStatus.innerHTML = "💡 Forex/Ouro pausados até Dom 19:00 BRT. Use BTC-USD, ETH-USD ou SOL-USD.";
        } else {
            mainStatus.innerHTML = `🟢 ${abertosCount} bolsa(s) aberta(s) + Cripto 24/7 (${horaAtualStr})`;
            goldenStatus.innerHTML = (lonAberto && nyAberto) ? "🔥 GOLDEN HOURS ATIVAS: Londres + Nova York (10:00–14:00 BRT)!" : "⚡ Golden Hours (Overlap Londres–NY): 10:00 às 14:00 BRT.";
        }
        const angHora = horaParaAngulo(horaDec);
        ctx.beginPath(); ctx.moveTo(cx, cy); ctx.lineTo(cx + Math.cos(angHora) * 98, cy + Math.sin(angHora) * 98);
        ctx.lineWidth = 4; ctx.lineCap = "round"; ctx.strokeStyle = "#ffffff"; ctx.stroke();
        const angMin = ((min + seg / 60) / 60) * Math.PI * 2 - (Math.PI / 2);
        ctx.beginPath(); ctx.moveTo(cx, cy); ctx.lineTo(cx + Math.cos(angMin) * 138, cy + Math.sin(angMin) * 138);
        ctx.lineWidth = 2.8; ctx.strokeStyle = "#f3f4f6"; ctx.stroke();
        const angSeg = (seg / 60) * Math.PI * 2 - (Math.PI / 2);
        ctx.beginPath(); ctx.moveTo(cx - Math.cos(angSeg) * 20, cy - Math.sin(angSeg) * 20); ctx.lineTo(cx + Math.cos(angSeg) * 150, cy + Math.sin(angSeg) * 150);
        ctx.lineWidth = 1.4; ctx.strokeStyle = "#f59e0b"; ctx.stroke();
        ctx.beginPath(); ctx.arc(cx, cy, 4, 0, Math.PI * 2); ctx.fillStyle = "#f59e0b"; ctx.fill();
    }
    setInterval(atualizarRelogio, 1000); atualizarRelogio();
    </script>
    </body>
    </html>
    """
    components.html(relogio_html, height=405)

# ==============================================================================
# CORPO PRINCIPAL EM COCKPIT ASSIMÉTRICO: GRÁFICO (72%) | EXECUÇÃO & SCORE (28%)
# ==============================================================================
if ativo:
    df = carregar_dados(ativo, periodo, intervalo)

    if df.empty or len(df) < 35:
        st.error("Sem dados suficientes neste tempo gráfico. Tente selecionar outro período ou ativo.")
    else:
        df = calcular_indicadores(df, hilo_len)
        obs, fvgs, topos, fundos = detectar_smc_e_fvg(df, swing_len)

        df["Sinal"] = "NEUTRO"
        compra = (df["Close"] > df["HILO"]) & (df["ADX"] > adx_min) & (df["HILO"] > 0)
        venda = (df["Close"] < df["HILO"]) & (df["ADX"] > adx_min) & (df["HILO"] > 0)
        df.loc[compra, "Sinal"] = "COMPRA"
        df.loc[venda, "Sinal"] = "VENDA"

        df["Mudanca_Sinal"] = df["Sinal"] != df["Sinal"].shift(1)
        gatilhos_unicos = df[(df["Sinal"] != "NEUTRO") & (df["Mudanca_Sinal"])]

        decimais = 5 if df["Close"].iloc[-1] < 10 else 2
        mtf_dados = analisar_multitimeframe(ativo, hilo_len, adx_min)

        # Cálculo do Score Institucional de Confluência (0 a 100%)
        hilo_atual = int(df["HILO_ESTADO"].iloc[-1])
        adx_agora = float(df["ADX"].iloc[-1])
        preco_agora = float(df["Close"].iloc[-1])
        vwap_agora = float(df["VWAP"].iloc[-1])

        score_confluencia = 25  # Base HiLo definido
        if adx_agora >= adx_min:
            score_confluencia += 25
        # Alinhamento 15m e 1h
        alinhados_sup = sum(1 for item in mtf_dados if item["tf"] in ["15m", "1h"] and item["est"] == hilo_atual)
        score_confluencia += alinhados_sup * 15  # até +30%
        # Alinhamento com VWAP Institucional
        if (hilo_atual == 1 and preco_agora >= vwap_agora) or (hilo_atual == -1 and preco_agora <= vwap_agora):
            score_confluencia += 20

        # Divisão do Cockpit em 2 Colunas Principais
        col_esq, col_dir = st.columns([2.6, 1.0], gap="medium")

        # ----------------------------------------------------------------------
        # COLUNA ESQUERDA: MULTI-TIMEFRAME + PLANO DE TRADE + GRÁFICO
        # ----------------------------------------------------------------------
        with col_esq:
            cards_mtf = "".join([
                f'<div class="card-mtf" style="border-top: 3px solid {m["cor"]};">'
                f'<div style="color: #9ca3af; font-weight: 700; font-size: 10px;">TIMEFRAME {m["tf"].upper()}</div>'
                f'<div style="font-size: 13px; font-weight: 800; color: {m["cor"]}; margin: 2px 0;">{m["txt"]}</div>'
                f'<div class="mono" style="font-size: 10.5px; color: #9ca3af;">{m["info"]}</div>'
                f'</div>'
                for m in mtf_dados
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
                hilo_favor = (direcao == "COMPRA" and hilo_atual == 1) or (direcao == "VENDA" and hilo_atual == -1)

                if direcao == "COMPRA":
                    stop_loss = entrada - risco
                    alvo_parcial = entrada + (risco * 1.5)
                    stop_gain = entrada + (risco * rr_alvo)
                    expansao_1618 = max(topo_ref, entrada) + (amplitude_fib * 0.618)
                    saida_tecnica = f"Perda do HiLo ({df['HILO'].iloc[-1]:.{decimais}f})"
                    classe_banner = "banner-compra" if hilo_favor else "banner-neutro"
                    status_forca = "FORÇA CONFIRMADA" if adx_agora >= adx_min else f"EM ANDAMENTO (ADX {adx_agora:.1f})"
                    icone_dir = f"🟢 {direcao} — {status_forca}" if hilo_favor else "⚪ POSIÇÃO ENCERRADA (HILO VIROU)"
                else:
                    stop_loss = entrada + risco
                    alvo_parcial = entrada - (risco * 1.5)
                    stop_gain = entrada - (risco * rr_alvo)
                    expansao_1618 = min(fundo_ref, entrada) - (amplitude_fib * 0.618)
                    saida_tecnica = f"Superação do HiLo ({df['HILO'].iloc[-1]:.{decimais}f})"
                    classe_banner = "banner-venda" if hilo_favor else "banner-neutro"
                    status_forca = "FORÇA CONFIRMADA" if adx_agora >= adx_min else f"EM ANDAMENTO (ADX {adx_agora:.1f})"
                    icone_dir = f"🔴 {direcao} — {status_forca}" if hilo_favor else "⚪ POSIÇÃO ENCERRADA (HILO VIROU)"

                st.markdown(
                    f'<div class="{classe_banner}">'
                    f'<div style="font-size: 18px; font-weight: 800; letter-spacing: 0.4px;">{icone_dir}</div>'
                    f'<div style="font-size: 12px; opacity: 0.95; margin-top: 3px;">'
                    f'Gatilho: <b class="mono">{data_sinal.strftime("%d/%m %H:%M")}</b> &nbsp;|&nbsp; '
                    f'Trailing Stop: <b class="mono">{saida_tecnica}</b> &nbsp;|&nbsp; '
                    f'VWAP: <b class="mono">{vwap_agora:.{decimais}f}</b>'
                    f'</div></div>',
                    unsafe_allow_html=True
                )

                st.markdown(
                    f'<div class="grid-plano">'
                    f'<div class="card-valor"><div class="card-titulo">Atual</div><div class="card-numero">{preco_agora:.{decimais}f}</div></div>'
                    f'<div class="card-valor" style="border-color: #00bcd4;"><div class="card-titulo" style="color: #00e5ff;">Entrada</div><div class="card-numero" style="color: #00e5ff;">{entrada:.{decimais}f}</div></div>'
                    f'<div class="card-valor" style="border-color: #ff5252;"><div class="card-titulo" style="color: #ff5252;">Stop Loss</div><div class="card-numero" style="color: #ff5252;">{stop_loss:.{decimais}f}</div></div>'
                    f'<div class="card-valor" style="border-color: #fbbf24;"><div class="card-titulo" style="color: #fbbf24;">Parcial 1.5x</div><div class="card-numero" style="color: #fbbf24;">{alvo_parcial:.{decimais}f}</div></div>'
                    f'<div class="card-valor" style="border-color: #00e676;"><div class="card-titulo" style="color: #00e676;">Alvo {rr_alvo}x</div><div class="card-numero" style="color: #00e676;">{stop_gain:.{decimais}f}</div></div>'
                    f'<div class="card-valor" style="border-color: #e040fb;"><div class="card-titulo" style="color: #ea80fc;">Fib 161.8%</div><div class="card-numero" style="color: #ea80fc;">{expansao_1618:.{decimais}f}</div></div>'
                    f'</div>',
                    unsafe_allow_html=True
                )
            else:
                entrada = preco_agora
                stop_loss = entrada - (df["ATR"].iloc[-1] * mult_atr)
                stop_gain = entrada + (df["ATR"].iloc[-1] * mult_atr * rr_alvo)
                expansao_1618 = stop_gain
                st.markdown('<div class="banner-neutro"><div style="font-size: 16px; font-weight: 700;">⚪ AGUARDANDO PRIMEIRO GATILHO</div></div>', unsafe_allow_html=True)

            # Gráfico Principal com Zoom Fluido (uirevision + autorange)
            fig = make_subplots(rows=2, cols=1, shared_xaxes=True, vertical_spacing=0.03, row_heights=[0.80, 0.20])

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

            if mostrar_vwap:
                fig.add_trace(go.Scatter(
                    x=df_plot.index, y=df_plot["VWAP"], mode="lines", name="VWAP Inst.",
                    line=dict(color="#38bdf8", width=1.6, dash="dot")
                ), row=1, col=1)

            # Order Blocks Institucionais
            for ob in obs[-6:]:
                cor_ob = "rgba(0, 230, 118, 0.16)" if ob["tipo"] == 1 else "rgba(255, 82, 82, 0.16)"
                borda_ob = "rgba(0, 230, 118, 0.45)" if ob["tipo"] == 1 else "rgba(255, 82, 82, 0.45)"
                fig.add_shape(
                    type="rect", x0=ob["data"], x1=df_plot.index[-1], y0=ob["bottom"], y1=ob["top"],
                    fillcolor=cor_ob, line=dict(color=borda_ob, width=1), row=1, col=1
                )

            # Fair Value Gaps (FVG)
            if mostrar_fvg:
                for fvg in fvgs:
                    cor_fvg = "rgba(251, 191, 36, 0.14)" if fvg["tipo"] == 1 else "rgba(192, 132, 252, 0.14)"
                    fig.add_shape(
                        type="rect", x0=fvg["data"], x1=df_plot.index[-1], y0=fvg["bottom"], y1=fvg["top"],
                        fillcolor=cor_fvg, line=dict(width=0), row=1, col=1
                    )

            if tem_plano:
                pos_entrada = "bottom left" if direcao == "VENDA" else "top left"
                pos_stop = "top left" if direcao == "VENDA" else "bottom left"

                niveis = [
                    (entrada, "#00e5ff", "solid", f"ENTRADA: {entrada:.{decimais}f}", pos_entrada),
                    (stop_loss, "#ff5252", "dash", f"STOP LOSS: {stop_loss:.{decimais}f}", pos_stop),
                    (stop_gain, "#00e676", "dash", f"STOP GAIN: {stop_gain:.{decimais}f}", "top left"),
                    (expansao_1618, "#ea80fc", "dot", f"FIB 161.8%: {expansao_1618:.{decimais}f}", "bottom left")
                ]
                for valor, cor, estilo, texto, pos in niveis:
                    fig.add_hline(
                        y=valor, line_color=cor, line_dash=estilo, line_width=1.5,
                        annotation_text=texto, annotation_position=pos,
                        annotation_font=dict(color=cor, size=10.5), row=1, col=1
                    )

            fig.add_trace(go.Scatter(
                x=df_plot.index, y=df_plot["ADX"], mode="lines", name="ADX (14)", line=dict(color="#ffd600", width=1.6)
            ), row=2, col=1)
            fig.add_hline(y=adx_min, line_dash="dash", line_color="#787b86", row=2, col=1)

            idx_zoom_ini = max(0, len(df_plot) - velas_zoom)
            data_zoom_ini = df_plot.index[idx_zoom_ini]
            data_zoom_fim = df_plot.index[-1] + (df_plot.index[-1] - df_plot.index[-2]) * 4

            fig.update_layout(
                height=575,
                paper_bgcolor="rgba(14, 17, 23, 0.95)",
                plot_bgcolor="#0f131c",
                font=dict(color="#d1d4dc", family="JetBrains Mono"),
                xaxis_rangeslider_visible=False,
                dragmode="pan",
                uirevision=f"{ativo}_{intervalo}",
                margin=dict(l=5, r=5, t=22, b=8),
                legend=dict(orientation="h", yanchor="bottom", y=1.01, xanchor="left", x=0, font=dict(size=10.5)),
                xaxis=dict(range=[data_zoom_ini, data_zoom_fim], gridcolor="#1e222d", fixedrange=False),
                xaxis2=dict(range=[data_zoom_ini, data_zoom_fim], gridcolor="#1e222d", fixedrange=False),
                yaxis=dict(autorange=True, gridcolor="#1e222d", side="right", fixedrange=False),
                yaxis2=dict(autorange=True, gridcolor="#1e222d", side="right", fixedrange=False)
            )

            st.plotly_chart(
                fig,
                use_container_width=True,
                config={
                    "scrollZoom": True,
                    "displayModeBar": "hover",
                    "modeBarButtonsToRemove": ["select2d", "lasso2d", "autoScale2d"]
                }
            )

        # ----------------------------------------------------------------------
        # COLUNA DIREITA: TERMÔMETRO DE CONFLUÊNCIA + CALCULADORA DE LOTE + BACKTEST
        # ----------------------------------------------------------------------
        with col_dir:
            # 1. Medidor Circular (Gauge) de Score Institucional
            cor_score = "#00e676" if score_confluencia >= 75 else ("#fbbf24" if score_confluencia >= 50 else "#ff5252")
            selo_score = "SETUP A+ (ALTA CONFLUÊNCIA)" if score_confluencia >= 75 else ("SETUP MODERADO" if score_confluencia >= 50 else "BAIXA CONFLUÊNCIA")

            fig_gauge = go.Figure(go.Indicator(
                mode="gauge+number",
                value=score_confluencia,
                number={"suffix": "%", "font": {"size": 28, "color": cor_score, "family": "JetBrains Mono"}},
                title={"text": f"<b>SCORE INSTITUCIONAL</b><br><span style='font-size:10px;color:{cor_score}'>{selo_score}</span>", "font": {"size": 12, "color": "#e5e7eb"}},
                gauge={
                    "axis": {"range": [0, 100], "tickwidth": 1, "tickcolor": "#4b5563"},
                    "bar": {"color": cor_score},
                    "bgcolor": "#0f172a",
                    "borderwidth": 1,
                    "bordercolor": "#334155",
                    "steps": [
                        {"range": [0, 50], "color": "rgba(255, 82, 82, 0.12)"},
                        {"range": [50, 75], "color": "rgba(251, 191, 36, 0.12)"},
                        {"range": [75, 100], "color": "rgba(0, 230, 118, 0.15)"}
                    ]
                }
            ))
            fig_gauge.update_layout(
                height=185,
                margin=dict(l=18, r=18, t=42, b=10),
                paper_bgcolor="rgba(17, 24, 39, 0.78)",
                font=dict(color="#f3f4f6")
            )
            st.plotly_chart(fig_gauge, use_container_width=True, config={"displayModeBar": False})

            # 2. Calculadora de Risco & Tamanho de Lote Compacta
            st.markdown('<div class="cockpit-box"><div class="cockpit-title">🧮 Execução & Gestão de Risco</div>', unsafe_allow_html=True)

            default_contrato = 2 if "-USD" in ativo.upper() or ".SA" in ativo.upper() else (1 if "GC=F" in ativo.upper() else 0)
            c1, c2 = st.columns(2)
            with c1:
                capital = st.number_input("💰 Banca", min_value=10.0, value=1000.0, step=100.0)
            with c2:
                risco_pct = st.number_input("⚠️ Risco %", min_value=0.1, max_value=20.0, value=1.0, step=0.25)

            tipo_contrato = st.selectbox(
                "📊 Contrato",
                ["Forex (100k unid.)", "Ouro XAU/USD (100 oz)", "Cripto / Ações (Unid.)"],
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
                    label_lote = f"{unidades_totais:.4f} Un."
                    label_parcial = f"{unidades_totais/2:.4f} Un."
            else:
                label_lote = "0.00"
                label_parcial = "0.00"

            lucro_estimado = risco_dinheiro * rr_alvo

            st.markdown(
                f'<div class="exec-grid">'
                f'<div class="exec-card" style="border-color: #3b82f6;"><div class="card-titulo" style="color:#60a5fa;">Lote Total</div><div class="card-numero" style="color:#60a5fa; font-size:15px;">{label_lote}</div></div>'
                f'<div class="exec-card" style="border-color: #ff5252;"><div class="card-titulo" style="color:#ff5252;">Risco Stop</div><div class="card-numero" style="color:#ff5252; font-size:15px;">- {risco_dinheiro:.2f}</div></div>'
                f'<div class="exec-card" style="border-color: #fbbf24;"><div class="card-titulo" style="color:#fbbf24;">Parcial 50%</div><div class="card-numero" style="color:#fbbf24; font-size:14px;">{label_parcial}</div></div>'
                f'<div class="exec-card" style="border-color: #00e676;"><div class="card-titulo" style="color:#00e676;">Alvo {rr_alvo}x</div><div class="card-numero" style="color:#00e676; font-size:15px;">+ {lucro_estimado:.2f}</div></div>'
                f'</div></div>',
                unsafe_allow_html=True
            )

            # 3. Placar de Backtest Compacto
            total_ops, wins, losses, win_rate, saldo_r = simular_backtest(df, gatilhos_unicos, mult_atr, rr_alvo)
            cor_saldo = "#00e676" if saldo_r >= 0 else "#ff5252"

            st.markdown(
                f'<div class="cockpit-box">'
                f'<div class="cockpit-title">📊 Auditoria Backtest ({ativo.upper()})</div>'
                f'<div class="exec-grid">'
                f'<div class="exec-card"><div class="card-titulo">Operações</div><div class="card-numero" style="font-size:14px;">{total_ops} ({wins}W/{losses}L)</div></div>'
                f'<div class="exec-card"><div class="card-titulo">Win Rate</div><div class="card-numero" style="color:#00e5ff; font-size:15px;">{win_rate:.1f}%</div></div>'
                f'</div>'
                f'<div class="exec-card" style="margin-top:8px; border-color:{cor_saldo};">'
                f'<div class="card-titulo">Saldo Líquido Acumulado</div>'
                f'<div class="card-numero" style="color:{cor_saldo}; font-size:17px;">{saldo_r:+.1f} R (Riscos)</div>'
                f'</div></div>',
                unsafe_allow_html=True
            )

        # ======================================================================
        # HISTÓRICO DOS ÚLTIMOS GATILHOS (ABAIXO DO COCKPIT)
        # ======================================================================
        with st.expander("📜 Histórico Completo dos Últimos Gatilhos (Viradas de Tendência)", expanded=False):
            if not gatilhos_unicos.empty:
                hist = gatilhos_unicos[["Sinal", "Close", "VWAP", "ADX", "ATR"]].tail(15).iloc[::-1].copy()
                hist.index = hist.index.strftime("%d/%m/%Y %H:%M")
                hist["Sinal"] = hist["Sinal"].map({"COMPRA": "🟢 COMPRA", "VENDA": "🔴 VENDA"})
                hist["Close"] = hist["Close"].map(lambda x: f"{x:.{decimais}f}")
                hist["VWAP"] = hist["VWAP"].map(lambda x: f"{x:.{decimais}f}")
                hist["ADX"] = hist["ADX"].map(lambda x: f"{x:.1f}")
                hist["ATR"] = hist["ATR"].map(lambda x: f"{x:.{decimais}f}")
                hist.columns = ["Direção", "Preço Gatilho", "VWAP Inst.", "Força ADX", "Volatilidade ATR"]
                st.dataframe(hist, use_container_width=True)
            else:
                st.caption("Nenhuma virada recente registrada no período selecionado.")
