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
# 1. RELÓGIO CIRCULAR 24H DAS SESSÕES MUNDIAIS + CRIPTO 24/7 (CENTRALIZADO)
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
            display: flex; flex-wrap: wrap; align-items: center; justify-content: center; gap: 40px;
            border-radius: 12px; border: 1px solid #1f2937;
        }
        .clock-box { position: relative; width: 320px; height: 320px; }
        canvas { width: 320px; height: 320px; }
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
        .legend { display: flex; gap: 12px; font-size: 11px; color: #9ca3af; margin-top: 6px; justify-content: center; }
    </style>
    </head>
    <body>
        <div>
            <div class="clock-box">
                <canvas id="forexClock" width="320" height="320"></canvas>
            </div>
            <div class="legend">
                <span><i class="dot dot-open"></i>Bolsa Aberta</span>
                <span><i class="dot dot-crypto"></i>Cripto 24/7</span>
                <span><i class="dot dot-closed"></i>Fechado</span>
            </div>
        </div>

        <div class="info-box">
            <div class="status-header" id="mainStatus">Carregando sessões...</div>
            <div class="golden-pill" id="goldenStatus">Calculando janela Londres–Nova York...</div>
            <div class="markets-list" id="marketsList"></div>
        </div>

    <script>
    const mercados = [
        { nome: "🇦🇺 Sydney (ASX)",      inicio: 19.0, fim: 4.0,  raio: 56 },
        { nome: "🇯🇵 Tóquio (TSE)",      inicio: 21.0, fim: 6.0,  raio: 69 },
        { nome: "🇩🇪 Frankfurt (XETRA)", inicio: 4.0,  fim: 13.0, raio: 82 },
        { nome: "🇬🇧 Londres (LSE)",     inicio: 5.0,  fim: 14.0, raio: 95 },
        { nome: "🇧🇷 Brasil (B3)",       inicio: 9.0,  fim: 18.0, raio: 108 },
        { nome: "🇺🇸 Nova York (NYSE)",  inicio: 10.0, fim: 19.0, raio: 121 }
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

    function atualizarRelogio() {
        const agora = new Date();
        const dia = agora.getDay();
        const h = agora.getHours();
        const min = agora.getMinutes();
        const seg = agora.getSeconds();
        const horaDec = h + min / 60 + seg / 3600;

        const canvas = document.getElementById("forexClock");
        const ctx = canvas.getContext("2d");
        const cx = 160, cy = 160;

        ctx.clearRect(0, 0, 320, 320);

        ctx.beginPath();
        ctx.arc(cx, cy, 152, 0, Math.PI * 2);
        ctx.fillStyle = "#111622";
        ctx.fill();
        ctx.lineWidth = 2;
        ctx.strokeStyle = "#1f2937";
        ctx.stroke();

        ctx.beginPath();
        ctx.arc(cx, cy, 131, 0, Math.PI * 2);
        ctx.lineWidth = 3;
        ctx.strokeStyle = "rgba(245, 158, 11, 0.35)";
        ctx.stroke();

        ctx.fillStyle = "#d1d5db";
        ctx.font = "bold 10.5px sans-serif";
        ctx.textAlign = "center";
        ctx.textBaseline = "middle";
        for (let i = 0; i < 24; i++) {
            const ang = horaParaAngulo(i);
            ctx.fillText(i.toString(), cx + Math.cos(ang) * 141, cy + Math.sin(ang) * 141);
        }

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

            ctx.beginPath();
            ctx.arc(cx, cy, m.raio, horaParaAngulo(m.inicio), horaParaAngulo(m.fim));
            ctx.lineWidth = 8;
            ctx.lineCap = "round";
            ctx.strokeStyle = aberto ? "rgba(0, 230, 118, 0.85)" : "#262d3d";
            ctx.stroke();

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

        const angHora = horaParaAngulo(horaDec);
        ctx.beginPath();
        ctx.moveTo(cx, cy);
        ctx.lineTo(cx + Math.cos(angHora) * 88, cy + Math.sin(angHora) * 88);
        ctx.lineWidth = 4;
        ctx.lineCap = "round";
        ctx.strokeStyle = "#ffffff";
        ctx.stroke();

        const angMin = ((min + seg / 60) / 60) * Math.PI * 2 - (Math.PI / 2);
        ctx.beginPath();
        ctx.moveTo(cx, cy);
        ctx.lineTo(cx + Math.cos(angMin) * 118, cy + Math.sin(angMin) * 118);
        ctx.lineWidth = 2.8;
        ctx.strokeStyle = "#e5e7eb";
        ctx.stroke();

        const angSeg = (seg / 60) * Math.PI * 2 - (Math.PI / 2);
        ctx.beginPath();
        ctx.moveTo(cx - Math.cos(angSeg) * 18, cy - Math.sin(angSeg) * 18);
        ctx.lineTo(cx + Math.cos(angSeg) * 128, cy + Math.sin(angSeg) * 128);
        ctx.lineWidth = 1.5;
        ctx.strokeStyle = "#f59e0b";
        ctx.stroke();

        ctx.beginPath();
        ctx.arc(cx, cy, 4, 0, Math.PI * 2);
        ctx.fillStyle = "#f59e0b";
        ctx.fill();
    }

    setInterval(atualizarRelogio, 1000);
    atualizarRelogio();
    </script>
    </body>
    </html>
    """
    components.html(relogio_html, height=365)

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

        # Barra de Confluência Multi-Timeframe (HTML sem indentação para não quebrar no Streamlit)
        mtf_dados = analisar_multitimeframe(ativo, hilo_len, adx_min)
        cards_mtf = "".join([
            f'<div class="card-mtf" style="border-top: 3px solid {tf_cor};">'
            f'<div style="color: #9ca3af; font-weight: 700;">TIMEFRAME {tf_nome.upper()}</div>'
            f'<div style="font-size: 14px; font-weight: 800; color: {tf_cor}; margin: 2px 0;">{tf_txt}</div>'
            f'<div style="font-size: 11px; color: #9ca3af;">{tf_adx}</div>'
            f'</div>'
            for tf
