import streamlit as st
import streamlit.components.v1 as components
import yfinance as yf
import pandas as pd
import numpy as np
import json
from datetime import datetime, timezone, timedelta
import plotly.graph_objects as go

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
        background: rgba(17, 24, 39, 0.85); backdrop-filter: blur(10px);
        border: 1px solid rgba(55, 65, 81, 0.65); border-radius: 12px;
        padding: 10px 18px; margin-bottom: 10px;
    }
    .badge-live {
        background: rgba(0, 230, 118, 0.14); color: #00e676;
        border: 1px solid rgba(0, 230, 118, 0.45); padding: 4px 12px;
        border-radius: 20px; font-size: 11px; font-weight: 700; letter-spacing: 0.6px;
    }

    .banner-venda {
        background: linear-gradient(90deg, rgba(139, 0, 0, 0.92) 0%, rgba(211, 47, 47, 0.88) 100%);
        color: white; padding: 12px 18px; border-radius: 10px;
        border-left: 6px solid #ff5252; margin-bottom: 10px;
        box-shadow: 0 0 22px rgba(255, 82, 82, 0.25);
    }
    .banner-compra {
        background: linear-gradient(90deg, rgba(0, 77, 38, 0.94) 0%, rgba(0, 137, 71, 0.88) 100%);
        color: white; padding: 12px 18px; border-radius: 10px;
        border-left: 6px solid #00e676; margin-bottom: 10px;
        box-shadow: 0 0 22px rgba(0, 230, 118, 0.25);
    }
    .banner-neutro {
        background: rgba(30, 34, 45, 0.88); color: #cbd5e1; padding: 12px 18px;
        border-radius: 10px; border-left: 6px solid #6b7280; margin-bottom: 10px;
    }

    .grid-plano-7 {
        display: grid; grid-template-columns: repeat(7, 1fr);
        gap: 7px; margin-bottom: 10px;
    }
    .card-valor {
        background: rgba(22, 27, 38, 0.85); backdrop-filter: blur(8px);
        border: 1px solid rgba(75, 85, 99, 0.5);
        border-radius: 8px; padding: 7px 6px; text-align: center;
    }
    .card-encerrado {
        opacity: 0.62;
        border-style: dashed !important;
    }
    .card-titulo { font-size: 9.5px; color: #9ca3af; margin-bottom: 3px; text-transform: uppercase; font-weight: 700; letter-spacing: 0.3px; }
    .card-numero { font-family: 'JetBrains Mono', monospace; font-size: 14.5px; font-weight: 800; color: #ffffff; }

    .grid-mtf {
        display: grid; grid-template-columns: repeat(4, 1fr);
        gap: 8px; margin-bottom: 10px;
    }
    .card-mtf {
        background: rgba(19, 23, 34, 0.88); border: 1px solid rgba(55, 65, 81, 0.65);
        border-radius: 8px; padding: 7px 8px; text-align: center; font-size: 11.5px;
    }

    .cockpit-box {
        background: rgba(17, 24, 39, 0.85); backdrop-filter: blur(10px);
        border: 1px solid rgba(55, 65, 81, 0.65); border-radius: 12px;
        padding: 12px 14px; margin-bottom: 10px;
    }
    .cockpit-title {
        font-size: 11.5px; font-weight: 800; text-transform: uppercase;
        letter-spacing: 0.7px; color: #93c5fd; margin-bottom: 8px;
        border-bottom: 1px solid rgba(55, 65, 81, 0.6); padding-bottom: 5px;
    }
    .exec-grid {
        display: grid; grid-template-columns: 1fr 1fr; gap: 8px; margin-top: 8px;
    }
    .exec-card {
        background: rgba(15, 23, 42, 0.92); border: 1px solid #334155;
        border-radius: 8px; padding: 8px; text-align: center;
    }
    .radar-grid {
        display: grid; grid-template-columns: repeat(auto-fit, minmax(150px, 1fr));
        gap: 8px; margin-bottom: 10px;
    }
    .radar-card {
        background: rgba(17, 24, 39, 0.88); border: 1px solid rgba(55, 65, 81, 0.65);
        border-radius: 8px; padding: 8px 10px;
    }
    .pilulas-grid {
        display: grid; grid-template-columns: repeat(5, 1fr); gap: 5px;
        margin-top: -4px; margin-bottom: 10px;
    }
    .pilula {
        border-radius: 6px; padding: 5px 3px; text-align: center;
        font-size: 9.5px; font-weight: 800; letter-spacing: 0.2px;
    }
    .pilula-on {
        background: rgba(0, 230, 118, 0.14); color: #00e676;
        border: 1px solid rgba(0, 230, 118, 0.45);
    }
    .pilula-gold {
        background: rgba(251, 191, 36, 0.18); color: #fbbf24;
        border: 1px solid rgba(251, 191, 36, 0.55);
    }
    .pilula-off {
        background: rgba(31, 41, 55, 0.75); color: #6b7280;
        border: 1px solid rgba(55, 65, 81, 0.6);
    }
    .pilula-warn {
        background: rgba(255, 82, 82, 0.16); color: #ff5252;
        border: 1px solid rgba(255, 82, 82, 0.5);
    }
</style>
""", unsafe_allow_html=True)

# ==============================================================================
# FUNÇÕES QUANTITATIVAS, VOLUME HÍBRIDO (RVOL + MFI), SMC, VWAP, POC & BACKTEST
# ==============================================================================
@st.cache_data(ttl=60)
def carregar_dados(ticker, per, interv):
    df = yf.download(ticker, period=per, interval=interv, progress=False)
    if hasattr(df.columns, "levels"):
        df.columns = df.columns.get_level_values(0)
    df.dropna(inplace=True)
    df = df[~df.index.duplicated(keep="last")]
    df = df[(df["High"] >= df["Low"]) & (df["Open"] > 0) & (df["Close"] > 0)]
    return df

def calcular_indicadores(df, p_hilo):
    high_low = df["High"] - df["Low"]
    high_close = (df["High"] - df["Close"].shift()).abs()
    low_close = (df["Low"] - df["Close"].shift()).abs()
    tr = pd.concat([high_low, high_close, low_close], axis=1).max(axis=1)
    df["ATR"] = tr.ewm(alpha=1/14, adjust=False).mean()
    df["ATR_MA20"] = df["ATR"].rolling(20, min_periods=1).mean()

    up_move = df["High"].diff()
    down_move = -df["Low"].diff()
    plus_dm = np.where((up_move > down_move) & (up_move > 0), up_move, 0.0)
    minus_dm = np.where((down_move > up_move) & (down_move > 0), down_move, 0.0)
    plus_di = 100 * pd.Series(plus_dm, index=df.index).ewm(alpha=1/14, adjust=False).mean() / df["ATR"]
    minus_di = 100 * pd.Series(minus_dm, index=df.index).ewm(alpha=1/14, adjust=False).mean() / df["ATR"]
    dx = (abs(plus_di - minus_di) / (plus_di + minus_di).replace(0, np.nan)) * 100
    df["ADX"] = dx.ewm(alpha=1/14, adjust=False).mean().fillna(0)

    df["EMA9"] = df["Close"].ewm(span=9, adjust=False).mean()
    df["EMA21"] = df["Close"].ewm(span=21, adjust=False).mean()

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

    # ==========================================================================
    # MOTOR DE VOLUME INSTITUCIONAL HÍBRIDO (VOLUME REAL OU TICK PROXY FOREX)
    # ==========================================================================
    vol_bruto = df["Volume"].fillna(0)
    usa_proxy = (vol_bruto > 0).mean() < 0.25  # Detecta Forex Spot sem volume no Yahoo

    if usa_proxy:
        # Tick Activity Proxy: correlação >85% com Tick Volume institucional
        corpo = (df["Close"] - df["Open"]).abs()
        amplitude = (df["High"] - df["Low"]).replace(0, 1e-8)
        vol_efetivo = (amplitude + corpo * 0.5) * 100000.0
    else:
        vol_med_positiva = vol_bruto[vol_bruto > 0].median()
        vol_efetivo = vol_bruto.replace(0, vol_med_positiva if not np.isnan(vol_med_positiva) else 1.0)

    df["VOL_EFETIVO"] = vol_efetivo
    df["VOL_PROXY"] = usa_proxy

    # RVOL (Volume Relativo vs Média 20 períodos)
    vol_ma20 = vol_efetivo.rolling(20, min_periods=1).mean().replace(0, 1)
    df["RVOL"] = (vol_efetivo / vol_ma20).fillna(1.0)
    # Teto visual em 3.5x para que picos extremos não esmaguem o restante do gráfico
    df["RVOL_PLOT"] = df["RVOL"].clip(upper=3.5)

    # VWAP Institucional ponderada pelo Volume Efetivo
    tp = (df["High"] + df["Low"] + df["Close"]) / 3.0
    df["VWAP"] = (tp * vol_efetivo).rolling(48, min_periods=1).sum() / vol_efetivo.rolling(48, min_periods=1).sum()

    # MFI (Money Flow Index 14) — Fluxo Financeiro Direcional
    raw_mf = tp * vol_efetivo
    tp_diff = tp.diff()
    pos_mf = np.where(tp_diff > 0, raw_mf, 0.0)
    neg_mf = np.where(tp_diff < 0, raw_mf, 0.0)
    pos_sum = pd.Series(pos_mf, index=df.index).rolling(14, min_periods=1).sum()
    neg_sum = pd.Series(neg_mf, index=df.index).rolling(14, min_periods=1).sum().replace(0, 1e-8)
    mfr = pos_sum / neg_sum
    df["MFI"] = (100.0 - (100.0 / (1.0 + mfr))).fillna(50.0)

    return df

def calcular_poc(df_janela, bins=24):
    if df_janela.empty:
        return None
    precos = (df_janela["High"] + df_janela["Low"] + df_janela["Close"]) / 3.0
    vols = df_janela["VOL_EFETIVO"].replace(0, 1)
    hist, edges = np.histogram(precos, bins=bins, weights=vols)
    idx_max = int(np.argmax(hist))
    return float((edges[idx_max] + edges[idx_max + 1]) / 2.0)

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

    for i in range(2, len(df)):
        if df["Low"].iloc[i] > df["High"].iloc[i - 2]:
            futuro = df.iloc[i + 1:]
            if futuro[futuro["Low"] <= df["High"].iloc[i - 2]].empty:
                fvgs.append({"tipo": 1, "data": df.index[i - 1], "top": df["Low"].iloc[i], "bottom": df["High"].iloc[i - 2]})
        elif df["High"].iloc[i] < df["Low"].iloc[i - 2]:
            futuro = df.iloc[i + 1:]
            if futuro[futuro["High"] >= df["Low"].iloc[i - 2]].empty:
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
def analisar_correlacao_macro(p_hilo):
    pares = [("DX-Y.NYB", "DXY (Índice Dólar)"), ("USDCHF=X", "USD/CHF (Inverso EUR)")]
    out = []
    for tk, nome in pares:
        d = carregar_dados(tk, "5d", "15m")
        if not d.empty and len(d) > p_hilo + 5:
            d = calcular_indicadores(d, p_hilo)
            est = int(d["HILO_ESTADO"].iloc[-1])
            preco = float(d["Close"].iloc[-1])
            var_pct = ((preco - float(d["Close"].iloc[-5])) / float(d["Close"].iloc[-5])) * 100
            dec = 5 if preco < 10 else 2
            out.append({
                "nome": nome, "est": est,
                "preco": f"{preco:.{dec}f}", "var": f"{var_pct:+.2f}%",
                "dir": "🟢 ALTA" if est == 1 else "🔴 BAIXA",
                "cor": "#00e676" if est == 1 else "#ff5252"
            })
        else:
            out.append({"nome": nome, "est": 0, "preco": "-", "var": "0.00%", "dir": "⚪ N/D", "cor": "#9ca3af"})
    return out

@st.cache_data(ttl=120)
def varrer_radar_mercado(lista_tickers, p_hilo, adx_filtro):
    cards = []
    for tk in lista_tickers:
        d = carregar_dados(tk, "5d", "15m")
        if not d.empty and len(d) > p_hilo + 15:
            d = calcular_indicadores(d, p_hilo)
            est = int(d["HILO_ESTADO"].iloc[-1])
            adx_v = float(d["ADX"].iloc[-1])
            rvol_v = float(d["RVOL"].iloc[-1])
            preco = float(d["Close"].iloc[-1])
            vwap_v = float(d["VWAP"].iloc[-1])
            score = 20 + (30 if adx_v >= adx_filtro else 0) + (30 if ((est == 1 and preco >= vwap_v) or (est == -1 and preco <= vwap_v)) else 0) + (20 if rvol_v >= 1.2 else 0)
            dec = 5 if preco < 10 else 2
            cards.append({
                "ticker": tk, "preco": f"{preco:.{dec}f}",
                "dir": "🟢 COMPRA" if est == 1 else "🔴 VENDA",
                "cor": "#00e676" if est == 1 else "#ff5252",
                "adx": f"{adx_v:.0f}", "rvol": f"{rvol_v:.1f}x", "score": score
            })
    return cards

def avaliar_janela_brt():
    tz_brt = timezone(timedelta(hours=-3))
    agora_brt = datetime.now(tz_brt)
    dia = agora_brt.weekday()
    total_min = agora_brt.hour * 60 + agora_brt.minute

    fim_de_semana = (dia == 5) or (dia == 4 and total_min >= 19 * 60 + 5) or (dia == 6 and total_min < 19 * 60)
    if fim_de_semana:
        return "FDS", "⚪ FIM DE SEMANA (FOREX FECHADO)", 5
    if 9 * 60 + 30 <= total_min <= 13 * 60:
        return "GOLDEN", "🟡 GOLDEN HOURS (LONDRES + NY)", 15
    if 4 * 60 <= total_min <= 6 * 60 + 30:
        return "EUROPA", "🟢 ABERTURA EUROPA (FRANKFURT/LON)", 15
    if 17 * 60 + 55 <= total_min <= 19 * 60 + 5:
        return "MORTA", "🔴 ZONA MORTA / ROLLOVER", 0
    return "ACUM", "⚪ ACUMULAÇÃO / LIQUIDEZ MODERADA", 8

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
        futuro = df.iloc[pos_idx + 1 : pos_idx + 80]
        if row["Sinal"] == "COMPRA":
            sl, tp = ent - r, ent + (r * mult_tp)
            for _, f_row in futuro.iterrows():
                if f_row["Low"] <= sl:
                    losses += 1; break
                if f_row["High"] >= tp:
                    wins += 1; break
        else:
            sl, tp = ent + r, ent - (r * mult_tp)
            for _, f_row in futuro.iterrows():
                if f_row["High"] >= sl:
                    losses += 1; break
                if f_row["Low"] <= tp:
                    wins += 1; break
    total_concluidas = wins + losses
    win_rate = (wins / total_concluidas * 100) if total_concluidas > 0 else 0.0
    ganho_bruto = wins * mult_tp
    perda_bruta = losses * 1.0
    profit_factor = (ganho_bruto / perda_bruta) if perda_bruta > 0 else ganho_bruto
    saldo_r = ganho_bruto - perda_bruta
    return total_concluidas, wins, losses, win_rate, profit_factor, saldo_r

# ==============================================================================
# BARRA LATERAL (CONFIGURAÇÕES E CAMADAS DE TECNOLOGIA DO GRÁFICO)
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
escolha_ativo = st.sidebar.selectbox("Ativo em Operação", ativos_favoritos, index=3)
ativo = st.sidebar.text_input("Código Yahoo Finance", value="GBPUSD=X") if "Outro" in escolha_ativo else escolha_ativo.split(" ")[0]

intervalo = st.sidebar.selectbox("Tempo Gráfico Principal", ["1m", "5m", "15m", "1h", "1d"], index=1)
opcoes_periodo = {"1m": ["1d", "5d"], "5m": ["5d", "1mo"], "15m": ["5d", "1mo"], "1h": ["1mo", "3mo", "6mo"], "1d": ["3mo", "6mo", "1y", "2y"]}
periodo = st.sidebar.selectbox("Janela Histórica", opcoes_periodo[intervalo], index=len(opcoes_periodo[intervalo]) - 1)

st.sidebar.subheader("🎛️ Calibragem Quantitativa")
hilo_len = st.sidebar.slider("Período HiLo Activator", 5, 34, 13)
swing_len = st.sidebar.slider("Sensibilidade SMC (Topos/Fundos)", 4, 15, 7)
adx_min = st.sidebar.slider("ADX Mínimo (Força)", 15, 40, 20)
mult_atr = st.sidebar.number_input("Multiplicador Stop Loss (ATR)", value=1.5, step=0.5)
rr_alvo = st.sidebar.number_input("Alvo Final TP3 / Gain (Risco x Retorno)", value=2.5, step=0.5)
velas_zoom = st.sidebar.slider("Velas Visíveis Iniciais", 30, 250, 90)

st.sidebar.subheader("🔬 Camadas Institucionais")
mostrar_niveis_op = st.sidebar.checkbox("Níveis Operacionais (ENT / SL / TP1-3 / EXP)", value=True)
mostrar_emas = st.sidebar.checkbox("Malha EMA 9 & EMA 21", value=True)
mostrar_vwap = st.sidebar.checkbox("VWAP Institucional", value=True)
mostrar_poc = st.sidebar.checkbox("Volume Profile POC", value=True)
mostrar_ob = st.sidebar.checkbox("Order Block Institucional", value=True)
mostrar_liq = st.sidebar.checkbox("Linhas BSL / SSL (Escala Direita)", value=False)

# ==============================================================================
# CABEÇALHO DO TERMINAL + RADAR MULTI-ATIVOS
# ==============================================================================
st.markdown(
    f'<div class="header-cockpit">'
    f'<div><span style="font-size: 18px; font-weight: 800; color: #ffffff;">⚡ TERMINAL SMC & FLUXO QUANTITATIVO</span>'
    f'<span style="font-size: 12px; color: #9ca3af; margin-left: 12px;">TradingView Engine™ • HiLo {hilo_len} • RVOL + MFI(14) • VWAP • POC</span></div>'
    f'<div class="badge-live">● LIVE FEED • {ativo.upper()} ({intervalo})</div>'
    f'</div>',
    unsafe_allow_html=True
)

radar_lista = ["BTC-USD", "ETH-USD", "SOL-USD", "EURUSD=X", "GC=F", "PETR4.SA", "VALE3.SA"]
radar_dados = varrer_radar_mercado(radar_lista, hilo_len, adx_min)
if radar_dados:
    cards_radar_html = "".join([
        f'<div class="radar-card" style="border-left: 3px solid {r["cor"]};">'
        f'<div style="display:flex; justify-content:space-between; font-size:11px; font-weight:800;">'
        f'<span style="color:#f3f4f6;">{r["ticker"]}</span><span style="color:{r["cor"]};">{r["dir"]}</span></div>'
        f'<div class="mono" style="font-size:14px; font-weight:800; color:#ffffff; margin:2px 0;">{r["preco"]}</div>'
        f'<div style="display:flex; justify-content:space-between; font-size:10px; color:#9ca3af;">'
        f'<span>ADX {r["adx"]} • RVOL {r["rvol"]}</span><span style="color:#fbbf24; font-weight:700;">{r["score"]}%</span></div>'
        f'</div>'
        for r in radar_dados
    ])
    st.markdown(f'<div class="radar-grid">{cards_radar_html}</div>', unsafe_allow_html=True)

# ==============================================================================
# RELÓGIO MUNDIAL 24H EM 3 COLUNAS (RELÓGIO | MARKETS NOW | JANELAS NOBRES BRT)
# ==============================================================================
with st.expander("🕒 Relógio Mundial 24h, Sessões Institucionais & Guia Operacional BRT (EUR/USD & XAU/USD)", expanded=True):
    relogio_html = """
    <!DOCTYPE html>
    <html>
    <head>
    <style>
        * { box-sizing: border-box; }
        body {
            margin: 0; padding: 14px 16px; background-color: #090d14; color: #f3f4f6;
            font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
            border-radius: 12px; border: 1px solid #1f2937;
        }
        .grid-3-cols {
            display: grid;
            grid-template-columns: 390px 1fr 1.15fr;
            gap: 18px;
            align-items: stretch;
        }
        @media (max-width: 1180px) {
            .grid-3-cols { grid-template-columns: 1fr; }
        }

        .col-clock {
            display: flex; flex-direction: column; align-items: center; justify-content: center;
            background: rgba(14, 19, 30, 0.75); border: 1px solid #1f2937; border-radius: 12px; padding: 10px;
        }
        .clock-box { position: relative; width: 368px; height: 368px; }
        canvas { width: 368px; height: 368px; }
        .legend-row {
            display: flex; flex-wrap: wrap; gap: 10px; font-size: 11px; color: #9ca3af;
            margin-top: 6px; align-items: center; justify-content: center;
        }
        .leg-item { display: flex; align-items: center; gap: 4px; }
        .sw-open { width: 9px; height: 9px; border-radius: 50%; background: #00e676; display: inline-block; }
        .sw-pre {
            width: 9px; height: 9px; border-radius: 50%; display: inline-block;
            background: repeating-linear-gradient(45deg, #4b5563, #4b5563 2px, #1f2937 2px, #1f2937 4px);
        }
        .sw-lunch { width: 9px; height: 9px; border-radius: 50%; background: #374151; display: inline-block; }
        .sw-closed { width: 9px; height: 9px; border-radius: 50%; background: #1f2937; border: 1px solid #374151; display: inline-block; }
        .sw-crypto { width: 9px; height: 9px; border-radius: 50%; background: #f59e0b; box-shadow: 0 0 6px #f59e0b; display: inline-block; }

        .col-markets {
            display: flex; flex-direction: column; justify-content: space-between;
            background: rgba(14, 19, 30, 0.75); border: 1px solid #1f2937; border-radius: 12px; padding: 12px 14px;
        }
        .headline { font-size: 15px; font-weight: 800; line-height: 1.3; color: #ffffff; margin-bottom: 8px; }
        .btn-bar { display: flex; gap: 8px; margin-bottom: 8px; flex-wrap: wrap; }
        .btn-pill {
            background: #131a26; border: 1px solid #2b3548; color: #e5e7eb;
            padding: 5px 12px; border-radius: 20px; font-size: 11.5px; font-weight: 600;
            cursor: pointer; transition: 0.2s;
        }
        .btn-pill:hover { border-color: #38bdf8; color: #38bdf8; }
        .golden-box {
            background: #111723; border: 1px solid #2b3548; border-radius: 8px;
            padding: 7px 10px; font-size: 11.5px; color: #d1d5db; margin-bottom: 8px;
            display: flex; align-items: center; gap: 7px;
        }
        .markets-card {
            background: #0b0f17; border: 1px solid #1f2937; border-radius: 10px;
            padding: 10px 12px; flex: 1; display: flex; flex-direction: column;
        }
        .markets-title { font-size: 13.5px; font-weight: 800; margin-bottom: 6px; color: #ffffff; }
        .markets-scroll { max-height: 215px; overflow-y: auto; padding-right: 4px; flex: 1; }
        .markets-scroll::-webkit-scrollbar { width: 4px; }
        .markets-scroll::-webkit-scrollbar-thumb { background: #2b3548; border-radius: 4px; }
        .m-row {
            display: flex; justify-content: space-between; align-items: center;
            padding: 4.5px 4px; border-bottom: 1px solid rgba(31, 41, 55, 0.7); font-size: 12px;
        }
        .m-row:last-child { border-bottom: none; }
        .dot-st { height: 7px; width: 7px; border-radius: 50%; display: inline-block; margin-right: 7px; }
        .footer-note { font-size: 10px; color: #6b7280; margin-top: 6px; line-height: 1.3; }

        .col-guide {
            display: flex; flex-direction: column; justify-content: space-between;
            background: rgba(14, 19, 30, 0.85); backdrop-filter: blur(10px);
            border: 1px solid #263042; border-radius: 12px; padding: 12px 14px;
        }
        .guide-header {
            display: flex; justify-content: space-between; align-items: center;
            border-bottom: 1px solid #1f2937; padding-bottom: 7px; margin-bottom: 9px;
        }
        .guide-title { font-size: 13.5px; font-weight: 800; color: #93c5fd; letter-spacing: 0.3px; }
        .brt-clock-badge {
            font-family: ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace;
            font-size: 11.5px; font-weight: 700; color: #e5e7eb;
            background: #161e2e; border: 1px solid #2b3548; padding: 3px 8px; border-radius: 6px;
        }

        .semaforo-card {
            border-radius: 10px; padding: 10px 12px; margin-bottom: 10px;
            transition: all 0.3s ease;
        }
        .sem-verde {
            background: linear-gradient(135deg, rgba(6, 78, 59, 0.75) 0%, rgba(16, 185, 129, 0.22) 100%);
            border: 1px solid rgba(16, 185, 129, 0.65);
            box-shadow: 0 0 16px rgba(16, 185, 129, 0.16);
        }
        .sem-dourado {
            background: linear-gradient(135deg, rgba(120, 53, 15, 0.8) 0%, rgba(245, 158, 11, 0.25) 100%);
            border: 1px solid rgba(251, 191, 36, 0.75);
            box-shadow: 0 0 18px rgba(245, 158, 11, 0.2);
        }
        .sem-vermelho {
            background: linear-gradient(135deg, rgba(127, 29, 29, 0.85) 0%, rgba(239, 68, 68, 0.25) 100%);
            border: 1px solid rgba(248, 113, 113, 0.8);
            box-shadow: 0 0 18px rgba(239, 68, 68, 0.25);
        }
        .sem-neutro {
            background: rgba(23, 30, 44, 0.9);
            border: 1px solid #334155;
        }
        .sem-status-row {
            display: flex; align-items: center; gap: 7px;
            font-size: 11.5px; font-weight: 800; text-transform: uppercase; letter-spacing: 0.4px;
            margin-bottom: 4px;
        }
        .sem-desc { font-size: 12px; line-height: 1.4; color: #f3f4f6; }

        .nobres-table {
            width: 100%; border-collapse: collapse; font-size: 11.5px;
            background: #0b0f17; border-radius: 8px; overflow: hidden; border: 1px solid #1f2937;
        }
        .nobres-table th {
            background: #131a26; color: #9ca3af; text-align: left;
            padding: 6px 8px; font-size: 10.5px; text-transform: uppercase; letter-spacing: 0.4px;
            border-bottom: 1px solid #1f2937;
        }
        .nobres-table td {
            padding: 6px 8px; border-bottom: 1px solid rgba(31, 41, 55, 0.7); vertical-align: middle;
        }
        .nobres-table tr:last-child td { border-bottom: none; }
        .hora-mono {
            font-family: ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace;
            font-weight: 700; white-space: nowrap;
        }
        .tag-janela {
            display: inline-block; padding: 2px 6px; border-radius: 4px;
            font-size: 10px; font-weight: 700;
        }

        .gold-rule-footer {
            margin-top: 9px; padding: 8px 10px; border-radius: 8px;
            background: rgba(30, 41, 59, 0.65); border-left: 3px solid #38bdf8;
            font-size: 11px; line-height: 1.38; color: #cbd5e1;
        }
    </style>
    </head>
    <body>
        <div class="grid-3-cols">
            <div class="col-clock">
                <div class="clock-box"><canvas id="forexClock" width="368" height="368"></canvas></div>
                <div class="legend-row">
                    <span class="leg-item"><i class="sw-open"></i>Open</span>
                    <span class="leg-item"><i class="sw-pre"></i>Pre-open</span>
                    <span class="leg-item"><i class="sw-lunch"></i>Lunch</span>
                    <span class="leg-item"><i class="sw-closed"></i>Closed</span>
                    <span class="leg-item"><i class="sw-crypto"></i>Cripto 24/7</span>
                </div>
            </div>

            <div class="col-markets">
                <div>
                    <div class="headline" id="headlineText">Sincronizando bolsas globais...</div>
                    <div class="btn-bar">
                        <button class="btn-pill" onclick="toggleFullScreen()">⛶ Full screen</button>
                        <button class="btn-pill" id="toggleAllBtn" onclick="toggleShowAll()">Show all 17 markets ⌄</button>
                    </div>
                    <div class="golden-box" id="goldenBox">
                        <span id="goldenDot" style="color:#6b7280;">●</span>
                        <span id="goldenText">Calculando Golden Hours (Londres–Nova York)...</span>
                    </div>
                </div>
                <div class="markets-card">
                    <div class="markets-title">Markets now</div>
                    <div class="markets-scroll" id="marketsList"></div>
                    <div class="footer-note">Core cash sessions in America/Sao_Paulo (BRT). Cripto operates 24/7.</div>
                </div>
            </div>

            <div class="col-guide">
                <div>
                    <div class="guide-header">
                        <span class="guide-title">🎯 Janelas Nobres • EUR/USD & XAU/USD</span>
                        <span class="brt-clock-badge" id="brtDigitalClock">--:--:-- BRT</span>
                    </div>

                    <div class="semaforo-card sem-neutro" id="semaforoBox">
                        <div class="sem-status-row" id="semaforoTitulo">⚪ SINCRONIZANDO JANELA BRT...</div>
                        <div class="sem-desc" id="semaforoTexto">Aguardando leitura do horário local de Brasília.</div>
                    </div>

                    <table class="nobres-table">
                        <thead>
                            <tr>
                                <th>Horário (BRT)</th>
                                <th>Janela / Evento</th>
                                <th>Diretriz Institucional</th>
                            </tr>
                        </thead>
                        <tbody>
                            <tr>
                                <td class="hora-mono" style="color:#34d399;">04:00 – 06:30</td>
                                <td><span class="tag-janela" style="background:rgba(16,185,129,0.16); color:#34d399;">Abertura Europa</span></td>
                                <td>Frankfurt + Londres. Vigiar <b>Judas Swing</b> na Ásia.</td>
                            </tr>
                            <tr>
                                <td class="hora-mono" style="color:#fbbf24;">09:30 – 13:00</td>
                                <td><span class="tag-janela" style="background:rgba(245,158,11,0.18); color:#fbbf24;">Golden Hours</span></td>
                                <td>Overlap Londres + NY. Spread mínimo; notícias 09:30/10:30.</td>
                            </tr>
                            <tr>
                                <td class="hora-mono" style="color:#60a5fa;">12:00 – 13:00</td>
                                <td><span class="tag-janela" style="background:rgba(59,130,246,0.18); color:#60a5fa;">London Fix</span></td>
                                <td>Fechamento institucional Londres e realização de fluxo.</td>
                            </tr>
                            <tr>
                                <td class="hora-mono" style="color:#f87171;">17:55 – 19:05</td>
                                <td><span class="tag-janela" style="background:rgba(239,68,68,0.18); color:#f87171;">Rollover / Stop</span></td>
                                <td><b>Proibido operar XAU/USD</b> (alargamento severo de spread).</td>
                            </tr>
                        </tbody>
                    </table>
                </div>

                <div class="gold-rule-footer">
                    <b>🧭 Regra de Ouro:</b> Foque nos <b>4 motores principais</b> (Frankfurt, Londres, Nova York e Chicago) e confirme sempre a <b>correlação inversa do USD/CHF</b> antes de executar o gatilho no EUR/USD.
                </div>
            </div>
        </div>

    <script>
    let showAll = false;
    function toggleShowAll() {
        showAll = !showAll;
        document.getElementById("toggleAllBtn").innerText = showAll ? "Show top markets ⌃" : "Show all 17 markets ⌄";
        atualizarRelogio();
    }
    function toggleFullScreen() {
        if (!document.fullscreenElement) {
            document.documentElement.requestFullscreen().catch(() => {});
        } else {
            document.exitFullscreen().catch(() => {});
        }
    }

    const mercados = [
        { nome: "Moscow",       label: "MOSCOW",       pre: 3.7,   ini: 4.0,  almoco: null,        fim: 12.75, raio: 44 },
        { nome: "India",        label: "INDIA",        pre: 0.5,   ini: 0.75, almoco: null,        fim: 7.0,   raio: 54 },
        { nome: "Saudi Arabia", label: "SAUDI ARABIA", pre: 3.5,   ini: 4.0,  almoco: null,        fim: 9.0,   raio: 64 },
        { nome: "South Africa", label: "SOUTH AFRICA", pre: 3.5,   ini: 4.0,  almoco: null,        fim: 12.0,  raio: 74 },
        { nome: "Hong Kong",    label: "HONG KONG",    pre: 22.0,  ini: 22.5, almoco: [1.0, 2.0],  fim: 5.0,   raio: 84 },
        { nome: "Brazil",       label: "BRAZIL",       pre: 9.75,  ini: 10.0, almoco: null,        fim: 17.0,  raio: 94 },
        { nome: "Australia",    label: "AUSTRALIA",    pre: 19.8,  ini: 20.0, almoco: null,        fim: 2.0,   raio: 104 },
        { nome: "Toronto",      label: "TORONTO",      pre: 10.5,  ini: 11.5, almoco: null,        fim: 18.0,  raio: 114 },
        { nome: "New Zealand",  label: "NEW ZEALAND",  pre: 17.8,  ini: 18.0, almoco: null,        fim: 0.75,  raio: 124 },
        { nome: "Japan",        label: "JAPAN",        pre: 20.0,  ini: 21.0, almoco: [23.5, 0.5], fim: 3.0,   raio: 134 },
        { nome: "China",        label: "CHINA",        pre: 22.25, ini: 22.5, almoco: [0.5, 2.0],  fim: 4.0,   raio: 144 },
        { nome: "Singapore",    label: "SINGAPORE",    pre: 21.5,  ini: 22.0, almoco: [1.0, 2.0],  fim: 6.0,   raio: 154 },
        { nome: "Frankfurt",    label: "FRANKFURT",    pre: 3.5,   ini: 4.0,  almoco: null,        fim: 12.5,  raio: 164 },
        { nome: "Switzerland",  label: "SWITZERLAND",  pre: 4.5,   ini: 5.0,  almoco: null,        fim: 13.3,  raio: 174 },
        { nome: "London",       label: "LONDON",       pre: 4.8,   ini: 5.0,  almoco: null,        fim: 13.5,  raio: 184 },
        { nome: "New York",     label: "NEW YORK",     pre: 11.0,  ini: 11.5, almoco: null,        fim: 18.0,  raio: 194 },
        { nome: "Chicago",      label: "CHICAGO",      pre: 10.5,  ini: 11.5, almoco: null,        fim: 18.0,  raio: 204 }
    ];

    function inRange(h, a, b) {
        return a < b ? (h >= a && h < b) : (h >= a || h < b);
    }

    function statusMercado(dia, horaDec, m) {
        if (dia === 6) return "CLOSED";
        if (dia === 5 && horaDec >= 18.0) return "CLOSED";
        if (dia === 0 && horaDec < 17.8) return "CLOSED";
        if (m.almoco && inRange(horaDec, m.almoco[0], m.almoco[1])) return "LUNCH";
        if (inRange(horaDec, m.ini, m.fim)) return "OPEN";
        if (inRange(horaDec, m.pre, m.ini)) return "PRE";
        return "CLOSED";
    }

    function tempoAteAbertura(agora, m) {
        let melhorMinutos = 999999;
        for (let addDias = 0; addDias <= 4; addDias++) {
            const dTeste = new Date(agora.getTime() + addDias * 86400000);
            const dow = dTeste.getDay();
            if (dow === 6) continue;
            if (dow === 0 && m.ini < 17.0) continue;
            const hInt = Math.floor(m.ini);
            const mInt = Math.round((m.ini - hInt) * 60);
            dTeste.setHours(hInt, mInt, 0, 0);
            const diffMin = Math.round((dTeste - agora) / 60000);
            if (diffMin > 0 && diffMin < melhorMinutos) melhorMinutos = diffMin;
        }
        return melhorMinutos;
    }

    function formatarDuracao(mins) {
        const d = Math.floor(mins / 1440);
        const h = Math.floor((mins % 1440) / 60);
        const m = mins % 60;
        if (d > 0) return `${d}d ${h}h`;
        if (h > 0) return `${h}h ${m}m`;
        return `${m}m`;
    }

    function horaParaAngulo(h) { return ((h / 24) * Math.PI * 2) - (Math.PI / 2); }

    function desenharTextoCurvo(ctx, texto, cx, cy, raio, anguloCentro, st) {
        ctx.save();
        ctx.font = "bold 6.8px sans-serif";
        ctx.fillStyle = st === "OPEN" ? "#041208" : "#d1d5db";
        ctx.textAlign = "center"; ctx.textBaseline = "middle";
        let angNorm = ((anguloCentro % (Math.PI * 2)) + Math.PI * 2) % (Math.PI * 2);
        const naMetadeInferior = (angNorm > 0.15 && angNorm < Math.PI - 0.15);
        const passoAngular = 5.1 / raio;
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

    function atualizarSemaforoBRT(dia, h, min, seg) {
        const clockBadge = document.getElementById("brtDigitalClock");
        const box = document.getElementById("semaforoBox");
        const titulo = document.getElementById("semaforoTitulo");
        const texto = document.getElementById("semaforoTexto");

        clockBadge.innerText = `${String(h).padStart(2,'0')}:${String(min).padStart(2,'0')}:${String(seg).padStart(2,'0')} BRT`;
        const totalMin = h * 60 + min;

        const fimDeSemana = (dia === 6) || (dia === 5 && totalMin >= 19 * 60 + 5) || (dia === 0 && totalMin < 19 * 60);

        if (fimDeSemana) {
            box.className = "semaforo-card sem-neutro";
            titulo.style.color = "#9ca3af";
            titulo.innerHTML = "⚪ MERCADO FECHADO (FIM DE SEMANA) • CRIPTO 24/7 ATIVO";
            texto.innerHTML = "Bolsas de Forex e Ouro (XAU/USD) fechadas até Domingo 19:00 BRT. Apenas <b>Cripto 24/7 (BTC, ETH, SOL)</b> operando em liquidez contínua.";
            return;
        }

        if (totalMin >= 4 * 60 && totalMin <= 6 * 60 + 30) {
            box.className = "semaforo-card sem-verde";
            titulo.style.color = "#34d399";
            titulo.innerHTML = "🟢 JANELA NOBRE ATIVA • ABERTURA EUROPA (04:00 – 06:30)";
            texto.innerHTML = "Primeiras 2h Europa — Frankfurt (04h) + Londres (05h). Vigiar varredura (<b>Judas Swing</b>) das extremidades da Ásia.";
        }
        else if (totalMin >= 9 * 60 + 30 && totalMin <= 13 * 60) {
            box.className = "semaforo-card sem-dourado";
            titulo.style.color = "#fbbf24";
            titulo.innerHTML = "🟡 GOLDEN HOURS ATIVAS • LONDRES + NY (09:30 – 13:00)";
            texto.innerHTML = "Golden Hours (Sobreposição Londres + NY) — Pico máximo de liquidez e spreads mínimos. Atenção às notícias USD às <b>09:30 / 10:30</b>.";
        }
        else if (totalMin >= 17 * 60 + 55 && totalMin <= 19 * 60 + 5) {
            box.className = "semaforo-card sem-vermelho";
            titulo.style.color = "#f87171";
            titulo.innerHTML = "🔴 ALERTA CRÍTICO • ZONA MORTA / ROLLOVER (17:55 – 19:05)";
            texto.innerHTML = "Zona Morta / Alerta de Spread (Rollover) — <b>Não operar XAU/USD</b> devido ao alargamento severo de spread e baixa liquidez.";
        }
        else {
            box.className = "semaforo-card sem-neutro";
            titulo.style.color = "#cbd5e1";
            titulo.innerHTML = "⚪ FASE DE ACUMULAÇÃO (CICLO AMD) • LIQUIDEZ MODERADA";
            texto.innerHTML = "Fora das janelas principais de expansão. Aguardar formação de caixa asiático/consolidação e aguardar abertura de Londres (04h) ou NY (09:30).";
        }
    }

    function atualizarRelogio() {
        const agora = new Date();
        const dia = agora.getDay(), h = agora.getHours(), min = agora.getMinutes(), seg = agora.getSeconds();
        const horaDec = h + min / 60 + seg / 3600;

        atualizarSemaforoBRT(dia, h, min, seg);

        const canvas = document.getElementById("forexClock");
        const ctx = canvas.getContext("2d");
        const cx = 184, cy = 184;

        ctx.clearRect(0, 0, 368, 368);

        ctx.beginPath(); ctx.arc(cx, cy, 181, 0, Math.PI * 2);
        ctx.fillStyle = "#0b0f17"; ctx.fill();
        ctx.lineWidth = 1.5; ctx.strokeStyle = "#1f2937"; ctx.stroke();

        for (let i = 0; i < 24; i++) {
            const ang = horaParaAngulo(i);
            ctx.beginPath();
            ctx.moveTo(cx + Math.cos(ang) * 28, cy + Math.sin(ang) * 28);
            ctx.lineTo(cx + Math.cos(ang) * 160, cy + Math.sin(ang) * 160);
            ctx.strokeStyle = "rgba(255,255,255,0.035)"; ctx.lineWidth = 1; ctx.stroke();

            ctx.fillStyle = "#ffffff"; ctx.font = "bold 10.5px sans-serif";
            ctx.textAlign = "center"; ctx.textBaseline = "middle";
            ctx.fillText(i.toString(), cx + Math.cos(ang) * 172, cy + Math.sin(ang) * 172);

            if (i % 2 === 0) {
                const minLabel = i === 0 ? "60" : String((i / 2) * 5);
                ctx.fillStyle = "#6b7280"; ctx.font = "bold 7.5px sans-serif";
                ctx.fillText(minLabel, cx + Math.cos(ang) * 153, cy + Math.sin(ang) * 153);
            }
        }

        let abertos = 0;
        let listaObjs = [];

        const dialMercados = mercados.filter((_, idx) => idx >= 5);
        dialMercados.forEach((m, idx) => {
            const raioDial = 46 + idx * 9.2;
            const st = statusMercado(dia, horaDec, m);

            ctx.beginPath();
            ctx.arc(cx, cy, raioDial, horaParaAngulo(m.pre), horaParaAngulo(m.ini));
            ctx.lineWidth = 7.6; ctx.setLineDash([2, 2]);
            ctx.strokeStyle = "#4b5563"; ctx.stroke();
            ctx.setLineDash([]);

            ctx.beginPath();
            ctx.arc(cx, cy, raioDial, horaParaAngulo(m.ini), horaParaAngulo(m.fim));
            ctx.lineWidth = 7.6; ctx.lineCap = "butt";
            ctx.strokeStyle = st === "OPEN" ? "#00e676" : "#222936";
            ctx.stroke();

            if (m.almoco) {
                ctx.beginPath();
                ctx.arc(cx, cy, raioDial, horaParaAngulo(m.almoco[0]), horaParaAngulo(m.almoco[1]));
                ctx.lineWidth = 7.6;
                ctx.strokeStyle = "#374151"; ctx.stroke();
            }

            const duracao = m.ini < m.fim ? (m.fim - m.ini) : (24 - m.ini + m.fim);
            desenharTextoCurvo(ctx, m.label, cx, cy, raioDial, horaParaAngulo((m.ini + duracao / 2) % 24), st);
        });

        mercados.forEach(m => {
            const st = statusMercado(dia, horaDec, m);
            if (st === "OPEN") abertos++;
            const minsFaltam = st === "OPEN" ? 0 : tempoAteAbertura(agora, m);
            listaObjs.push({ nome: m.nome, st: st, mins: minsFaltam });
        });

        listaObjs.sort((a, b) => a.mins - b.mins);
        const visiveis = showAll ? listaObjs : listaObjs.slice(0, 6);

        let htmlLista = `
            <div class="m-row" style="background: rgba(245, 158, 11, 0.1); border-radius: 6px; padding: 5px 7px; margin-bottom: 4px;">
                <span><i class="dot-st" style="background:#f59e0b; box-shadow:0 0 6px #f59e0b;"></i><b style="color:#fbbf24;">Cripto 24/7 (BTC / ETH / SOL)</b></span>
                <span style="color:#fbbf24; font-weight:700; font-size:11px;">Open now</span>
            </div>
        `;
        visiveis.forEach(item => {
            const corDot = item.st === "OPEN" ? "#00e676" : (item.st === "PRE" ? "#9ca3af" : "#4b5563");
            const txtRight = item.st === "OPEN"
                ? `<span style="color:#00e676; font-weight:700;">Open now</span>`
                : `<span style="color:#9ca3af;">Opens in ${formatarDuracao(item.mins)}</span>`;
            htmlLista += `<div class="m-row"><span><i class="dot-st" style="background:${corDot};"></i><b>${item.nome}</b></span>${txtRight}</div>`;
        });
        document.getElementById("marketsList").innerHTML = htmlLista;

        const headline = document.getElementById("headlineText");
        const goldenText = document.getElementById("goldenText");
        const goldenDot = document.getElementById("goldenDot");
        const prox = listaObjs[0];

        if (abertos === 0) {
            headline.innerHTML = `Every exchange is closed right now. ${prox.nome} opens in ${formatarDuracao(prox.mins)}.`;
            const minsGolden = tempoAteAbertura(agora, { ini: 9.5 });
            goldenDot.style.color = "#6b7280";
            goldenText.innerHTML = `Golden hours (London–NY overlap) start in <b>${formatarDuracao(minsGolden)}</b>.`;
        } else {
            headline.innerHTML = `🟢 ${abertos} exchange(s) open now + Cripto 24/7 active.`;
            const lonOpen = statusMercado(dia, horaDec, mercados.find(x => x.nome === "London")) === "OPEN";
            const nyOpen = statusMercado(dia, horaDec, mercados.find(x => x.nome === "New York")) === "OPEN";
            if (lonOpen && nyOpen) {
                goldenDot.style.color = "#00e676";
                goldenText.innerHTML = `<b style="color:#00e676;">Golden hours (London–NY overlap) ACTIVE now!</b>`;
            } else {
                const minsGolden = tempoAteAbertura(agora, { ini: 9.5 });
                goldenDot.style.color = "#fbbf24";
                goldenText.innerHTML = `Golden hours (London–NY overlap) start in <b>${formatarDuracao(minsGolden)}</b>.`;
            }
        }

        const angHora = horaParaAngulo(horaDec);
        ctx.beginPath(); ctx.moveTo(cx, cy); ctx.lineTo(cx + Math.cos(angHora) * 100, cy + Math.sin(angHora) * 100);
        ctx.lineWidth = 4; ctx.lineCap = "round"; ctx.strokeStyle = "#ffffff"; ctx.stroke();

        const angMin = ((min + seg / 60) / 60) * Math.PI * 2 - (Math.PI / 2);
        ctx.beginPath(); ctx.moveTo(cx, cy); ctx.lineTo(cx + Math.cos(angMin) * 142, cy + Math.sin(angMin) * 142);
        ctx.lineWidth = 2.8; ctx.strokeStyle = "#f3f4f6"; ctx.stroke();

        const angSeg = (seg / 60) * Math.PI * 2 - (Math.PI / 2);
        ctx.beginPath(); ctx.moveTo(cx - Math.cos(angSeg) * 22, cy - Math.sin(angSeg) * 22);
        ctx.lineTo(cx + Math.cos(angSeg) * 154, cy + Math.sin(angSeg) * 154);
        ctx.lineWidth = 1.4; ctx.strokeStyle = "#f59e0b"; ctx.stroke();

        ctx.beginPath(); ctx.arc(cx, cy, 4, 0, Math.PI * 2); ctx.fillStyle = "#f59e0b"; ctx.fill();
        ctx.beginPath(); ctx.arc(cx, cy, 1.6, 0, Math.PI * 2); ctx.fillStyle = "#0b0f17"; ctx.fill();
    }
    setInterval(atualizarRelogio, 1000); atualizarRelogio();
    </script>
    </body>
    </html>
    """
    components.html(relogio_html, height=445)

# ==============================================================================
# CORPO PRINCIPAL EM COCKPIT ASSIMÉTRICO: GRÁFICO TRADINGVIEW (72%) | EXECUÇÃO (28%)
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
        macro_dados = analisar_correlacao_macro(hilo_len)

        hilo_atual = int(df["HILO_ESTADO"].iloc[-1])
        adx_agora = float(df["ADX"].iloc[-1])
        rvol_agora = float(df["RVOL"].iloc[-1])
        mfi_agora = float(df["MFI"].iloc[-1])
        usa_proxy_vol = bool(df["VOL_PROXY"].iloc[-1])
        atr_agora = float(df["ATR"].iloc[-1])
        atr_ma = float(df["ATR_MA20"].iloc[-1])
        preco_agora = float(df["Close"].iloc[-1])
        vwap_agora = float(df["VWAP"].iloc[-1])

        # ======================================================================
        # TERMÔMETRO INSTITUCIONAL DINÂMICO (5 PILARES REAIS SEM TRAVA FIXA)
        # ======================================================================
        alinhados_sup = sum(1 for item in mtf_dados if item["tf"] in ["5m", "15m", "1h"] and item["est"] == hilo_atual)
        pilar_mtf = alinhados_sup >= 2                                                                 # 25 pts
        pilar_adx = adx_agora >= adx_min                                                               # 20 pts
        pilar_vwap = (hilo_atual == 1 and preco_agora >= vwap_agora) or (hilo_atual == -1 and preco_agora <= vwap_agora)  # 20 pts
        pilar_vol = (rvol_agora >= 1.15) or (hilo_atual == 1 and mfi_agora >= 55) or (hilo_atual == -1 and mfi_agora <= 45)  # 20 pts
        cod_brt, desc_brt, pts_brt = avaliar_janela_brt()                                              # 15 pts
        pilar_brt = pts_brt >= 15

        score_confluencia = (
            (25 if pilar_mtf else (12 if alinhados_sup == 1 else 0)) +
            (20 if pilar_adx else int(min(14, (adx_agora / max(adx_min, 1)) * 12))) +
            (20 if pilar_vwap else 0) +
            (20 if rvol_agora >= 1.8 else (15 if pilar_vol else 5)) +
            pts_brt
        )

        tem_plano = not gatilhos_unicos.empty
        hilo_favor = False
        if tem_plano:
            direcao_ult = gatilhos_unicos.iloc[-1]["Sinal"]
            hilo_favor = (direcao_ult == "COMPRA" and hilo_atual == 1) or (direcao_ult == "VENDA" and hilo_atual == -1)
            if not hilo_favor:
                score_confluencia -= 12  # Desconto proporcional (não trava mais em 45%!)

        score_confluencia = max(5, min(100, int(score_confluencia)))

        col_esq, col_dir = st.columns([2.6, 1.0], gap="medium")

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
            poc_valor = calcular_poc(df_recente)

            topos_recentes = [t[1] for t in topos if t[0] >= df_recente.index[0]]
            fundos_recentes = [f[1] for f in fundos if f[0] >= df_recente.index[0]]

            topo_ref = topos_recentes[-1] if topos_recentes else df_recente["High"].max()
            fundo_ref = fundos_recentes[-1] if fundos_recentes else df_recente["Low"].min()
            amplitude_fib = abs(topo_ref - fundo_ref)

            tag_vol_tipo = "TickProxy" if usa_proxy_vol else "Real"
            status_rvol_txt = f"{rvol_agora:.2f}x (CLÍMAX)" if rvol_agora >= 1.8 else (f"{rvol_agora:.2f}x (Forte)" if rvol_agora >= 1.2 else f"{rvol_agora:.2f}x")

            if tem_plano:
                gatilho_exato = gatilhos_unicos.iloc[-1]
                data_sinal = gatilhos_unicos.index[-1]
                direcao = gatilho_exato["Sinal"]
                entrada = float(gatilho_exato["Close"])
                risco = float(gatilho_exato["ATR"]) * mult_atr

                if direcao == "COMPRA":
                    stop_loss = entrada - risco
                    tp1 = entrada + (risco * 1.0)
                    tp2 = entrada + (risco * 1.5)
                    tp3_gain = entrada + (risco * rr_alvo)
                    expansao_1618 = max(topo_ref, entrada) + (amplitude_fib * 0.618)
                    saida_tecnica = f"Perda do HiLo ({df['HILO'].iloc[-1]:.{decimais}f})"
                    classe_banner = "banner-compra" if hilo_favor else "banner-neutro"
                    status_forca = "FORÇA CONFIRMADA" if adx_agora >= adx_min else f"EM ANDAMENTO (ADX {adx_agora:.1f})"
                    icone_dir = f"🟢 {direcao} ATIVA — {status_forca}" if hilo_favor else "⚪ POSIÇÃO ENCERRADA (HILO VIROU) • PROJEÇÃO DO ÚLTIMO GATILHO"
                else:
                    stop_loss = entrada + risco
                    tp1 = entrada - (risco * 1.0)
                    tp2 = entrada - (risco * 1.5)
                    tp3_gain = entrada - (risco * rr_alvo)
                    expansao_1618 = min(fundo_ref, entrada) - (amplitude_fib * 0.618)
                    saida_tecnica = f"Superação do HiLo ({df['HILO'].iloc[-1]:.{decimais}f})"
                    classe_banner = "banner-venda" if hilo_favor else "banner-neutro"
                    status_forca = "FORÇA CONFIRMADA" if adx_agora >= adx_min else f"EM ANDAMENTO (ADX {adx_agora:.1f})"
                    icone_dir = f"🔴 {direcao} ATIVA — {status_forca}" if hilo_favor else "⚪ POSIÇÃO ENCERRADA (HILO VIROU) • PROJEÇÃO DO ÚLTIMO GATILHO"

                poc_str = f"{poc_valor:.{decimais}f}" if poc_valor else "-"
                st.markdown(
                    f'<div class="{classe_banner}">'
                    f'<div style="font-size: 16.5px; font-weight: 800; letter-spacing: 0.4px;">{icone_dir}</div>'
                    f'<div style="font-size: 11.5px; opacity: 0.95; margin-top: 3px;">'
                    f'Gatilho: <b class="mono">{data_sinal.strftime("%d/%m %H:%M")}</b> &nbsp;|&nbsp; '
                    f'Stop HiLo: <b class="mono">{saida_tecnica}</b> &nbsp;|&nbsp; '
                    f'RVOL ({tag_vol_tipo}): <b class="mono">{status_rvol_txt}</b> &nbsp;|&nbsp; '
                    f'MFI(14): <b class="mono">{mfi_agora:.0f}</b> &nbsp;|&nbsp; '
                    f'POC: <b class="mono">{poc_str}</b>'
                    f'</div></div>',
                    unsafe_allow_html=True
                )

                classe_card_status = "" if hilo_favor else "card-encerrado"
                prefixo_lbl = "" if hilo_favor else "Proj. "

                st.markdown(
                    f'<div class="grid-plano-7">'
                    f'<div class="card-valor"><div class="card-titulo">Atual</div><div class="card-numero">{preco_agora:.{decimais}f}</div></div>'
                    f'<div class="card-valor {classe_card_status}" style="border-color: #00bcd4;"><div class="card-titulo" style="color: #00e5ff;">{prefixo_lbl}Entrada</div><div class="card-numero" style="color: #00e5ff;">{entrada:.{decimais}f}</div></div>'
                    f'<div class="card-valor {classe_card_status}" style="border-color: #ff5252;"><div class="card-titulo" style="color: #ff5252;">{prefixo_lbl}Stop Loss</div><div class="card-numero" style="color: #ff5252;">{stop_loss:.{decimais}f}</div></div>'
                    f'<div class="card-valor {classe_card_status}" style="border-color: #fde047;"><div class="card-titulo" style="color: #fde047;">TP1 (1.0R)</div><div class="card-numero" style="color: #fde047;">{tp1:.{decimais}f}</div></div>'
                    f'<div class="card-valor {classe_card_status}" style="border-color: #fb923c;"><div class="card-titulo" style="color: #fb923c;">TP2 (1.5R)</div><div class="card-numero" style="color: #fb923c;">{tp2:.{decimais}f}</div></div>'
                    f'<div class="card-valor {classe_card_status}" style="border-color: #00e676;"><div class="card-titulo" style="color: #00e676;">TP3 / Gain</div><div class="card-numero" style="color: #00e676;">{tp3_gain:.{decimais}f}</div></div>'
                    f'<div class="card-valor {classe_card_status}" style="border-color: #e040fb;"><div class="card-titulo" style="color: #ea80fc;">Exp. 161.8%</div><div class="card-numero" style="color: #ea80fc;">{expansao_1618:.{decimais}f}</div></div>'
                    f'</div>',
                    unsafe_allow_html=True
                )
            else:
                data_sinal = df.index[-1]
                entrada = preco_agora
                stop_loss = entrada - (atr_agora * mult_atr)
                tp1 = entrada + (atr_agora * mult_atr)
                tp2 = entrada + (atr_agora * mult_atr * 1.5)
                tp3_gain = entrada + (atr_agora * mult_atr * rr_alvo)
                expansao_1618 = tp3_gain
                st.markdown('<div class="banner-neutro"><div style="font-size: 16px; font-weight: 700;">⚪ AGUARDANDO PRIMEIRO GATILHO</div></div>', unsafe_allow_html=True)

            # ==================================================================
            # PREPARAÇÃO DOS DADOS PARA O MOTOR TRADINGVIEW LIGHTWEIGHT CHARTS™
            # ==================================================================
            inicio_plot = max(hilo_len, 15)
            df_plot = df.iloc[inicio_plot:].copy()

            ts_list = [int(t.timestamp()) for t in df_plot.index]
            for i in range(1, len(ts_list)):
                if ts_list[i] <= ts_list[i - 1]:
                    ts_list[i] = ts_list[i - 1] + 60

            mapa_ts = dict(zip(df_plot.index, ts_list))
            ts_inicio_seg = mapa_ts.get(data_sinal, ts_list[max(0, len(ts_list) - 25)])
            ts_fim_seg = ts_list[-1]
            if ts_inicio_seg >= ts_fim_seg and len(ts_list) >= 2:
                ts_inicio_seg = ts_list[-2]

            candles_json = []
            hilo_alta_json = []
            hilo_baixa_json = []
            ema9_json = []
            ema21_json = []
            vwap_json = []
            rvol_json = []
            adx_json = []
            mfi_json = []
            markers_json = []

            for i in range(len(df_plot)):
                t_unix = ts_list[i]
                row = df_plot.iloc[i]
                o_v, h_v, l_v, c_v = float(row["Open"]), float(row["High"]), float(row["Low"]), float(row["Close"])
                rvol_val = float(row["RVOL"])
                rvol_plot_val = float(row["RVOL_PLOT"])

                candles_json.append({"time": t_unix, "open": o_v, "high": h_v, "low": l_v, "close": c_v})

                if not np.isnan(row["HILO_ALTA"]):
                    hilo_alta_json.append({"time": t_unix, "value": float(row["HILO_ALTA"])})
                else:
                    hilo_alta_json.append({"time": t_unix})

                if not np.isnan(row["HILO_BAIXA"]):
                    hilo_baixa_json.append({"time": t_unix, "value": float(row["HILO_BAIXA"])})
                else:
                    hilo_baixa_json.append({"time": t_unix})

                if mostrar_emas:
                    ema9_json.append({"time": t_unix, "value": float(row["EMA9"])})
                    ema21_json.append({"time": t_unix, "value": float(row["EMA21"])})

                if mostrar_vwap:
                    vwap_json.append({"time": t_unix, "value": float(row["VWAP"])})

                # Coloração Institucional RVOL:
                # Dourado Neon = Clímax Institucional (>= 1.8x média)
                # Verde/Vermelho = Fluxo Padrão (0.8x a 1.8x)
                # Cinza discreto = Baixo Volume (< 0.8x média)
                if rvol_val >= 1.8:
                    vol_cor = "rgba(251, 191, 36, 0.85)"
                elif rvol_val < 0.8:
                    vol_cor = "rgba(100, 116, 139, 0.25)"
                else:
                    vol_cor = "rgba(0, 230, 118, 0.45)" if c_v >= o_v else "rgba(255, 82, 82, 0.45)"

                rvol_json.append({"time": t_unix, "value": rvol_plot_val, "color": vol_cor})
                adx_json.append({"time": t_unix, "value": float(row["ADX"])})
                mfi_json.append({"time": t_unix, "value": float(row["MFI"])})

                if row["Mudanca_Sinal"] and row["Sinal"] == "COMPRA":
                    markers_json.append({
                        "time": t_unix, "position": "belowBar", "color": "#00e676",
                        "shape": "arrowUp", "text": "COMPRA"
                    })
                elif row["Mudanca_Sinal"] and row["Sinal"] == "VENDA":
                    markers_json.append({
                        "time": t_unix, "position": "aboveBar", "color": "#ff5252",
                        "shape": "arrowDown", "text": "VENDA"
                    })

            niveis_segmentados = []
            if tem_plano and mostrar_niveis_op:
                estilo_op = 0 if hilo_favor else 2
                niveis_segmentados = [
                    {"name": "ENT",  "price": float(entrada),        "color": "#00e5ff", "width": 2, "style": estilo_op},
                    {"name": "SL",   "price": float(stop_loss),      "color": "#ff5252", "width": 2, "style": 2},
                    {"name": "TP1",  "price": float(tp1),            "color": "#fde047", "width": 1, "style": 2},
                    {"name": "TP2",  "price": float(tp2),            "color": "#fb923c", "width": 1, "style": 2},
                    {"name": "TP3",  "price": float(tp3_gain),       "color": "#00e676", "width": 2, "style": 0},
                    {"name": "EXP",  "price": float(expansao_1618),  "color": "#e040fb", "width": 1, "style": 3}
                ]

            price_lines = []
            if mostrar_poc and poc_valor:
                price_lines.append({"price": float(poc_valor), "color": "#fb923c", "lineWidth": 1, "lineStyle": 3, "title": "POC"})
            if mostrar_liq and topos_recentes and fundos_recentes:
                bsl = float(max(topos_recentes))
                ssl = float(min(fundos_recentes))
                price_lines.append({"price": bsl, "color": "rgba(248,113,113,0.7)", "lineWidth": 1, "lineStyle": 1, "title": "BSL"})
                price_lines.append({"price": ssl, "color": "rgba(74,222,128,0.7)", "lineWidth": 1, "lineStyle": 1, "title": "SSL"})
            if mostrar_ob and obs:
                ult_ob = obs[-1]
                cor_ob_ln = "#00e676" if ult_ob["tipo"] == 1 else "#ff5252"
                lbl_ob = "OB+" if ult_ob["tipo"] == 1 else "OB-"
                price_lines.append({"price": float(ult_ob["top"]), "color": cor_ob_ln, "lineWidth": 1, "lineStyle": 1, "title": lbl_ob})

            min_move = 0.00001 if decimais == 5 else 0.01

            tv_chart_html = f"""
            <!DOCTYPE html>
            <html>
            <head>
            <script src="https://unpkg.com/lightweight-charts@4.2.1/dist/lightweight-charts.standalone.production.js"></script>
            <style>
                * {{ box-sizing: border-box; margin: 0; padding: 0; }}
                body {{
                    background: #0b0f17; color: #e5e7eb;
                    font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
                    overflow: hidden; user-select: none;
                }}
                .toolbar {{
                    display: flex; justify-content: space-between; align-items: center;
                    background: #111723; border-bottom: 1px solid #1f2937;
                    padding: 6px 12px; height: 38px;
                }}
                .legend-group {{
                    display: flex; gap: 10px; font-size: 11px; font-weight: 700; align-items: center; flex-wrap: wrap;
                }}
                .ctrl-group {{ display: flex; gap: 5px; align-items: center; }}
                .tv-btn {{
                    background: #182234; border: 1px solid #2d3b55; color: #f3f4f6;
                    padding: 4px 9px; border-radius: 6px; font-size: 11px; font-weight: 700;
                    cursor: pointer; transition: 0.15s;
                }}
                .tv-btn:hover {{ background: #2563eb; border-color: #3b82f6; color: #ffffff; }}
                .tv-btn-active {{
                    background: rgba(0, 229, 255, 0.16); border: 1px solid #00e5ff; color: #00e5ff;
                }}
                .ohlc-hud {{
                    position: absolute; top: 44px; left: 12px; z-index: 20;
                    background: rgba(11, 15, 23, 0.78); padding: 4px 10px; border-radius: 6px;
                    font-family: ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace;
                    font-size: 11.5px; pointer-events: none; border: 1px solid rgba(55, 65, 81, 0.5);
                }}
                #chartMain {{ width: 100%; height: 465px; outline: none; }}
                #chartSub {{ width: 100%; height: 118px; border-top: 1px solid #1f2937; }}
            </style>
            </head>
            <body>
                <div class="toolbar">
                    <div class="legend-group">
                        <span style="color:#00e676;">● HiLo+</span>
                        <span style="color:#ff5252;">● HiLo-</span>
                        <span style="color:#facc15;">— EMA9</span>
                        <span style="color:#a855f7;">— EMA21</span>
                        <span style="color:#38bdf8;">— VWAP</span>
                        <span style="color:#fbbf24;">▮ RVOL Clímax</span>
                        <span style="color:#00e5ff;">▪ ENT</span>
                        <span style="color:#ff5252;">▪ SL</span>
                        <span style="color:#00e676;">▪ TP1-3</span>
                    </div>
                    <div class="ctrl-group">
                        <button class="tv-btn tv-btn-active" id="btnNiveis" onclick="toggleNiveis()" title="Mostrar/Ocultar Linhas de Entrada, Stop e Alvos">🎯 Níveis</button>
                        <button class="tv-btn" onclick="zoomIn()" title="Aumentar Zoom (+)">➕</button>
                        <button class="tv-btn" onclick="zoomOut()" title="Diminuir Zoom (-)">➖</button>
                        <button class="tv-btn" onclick="panLeft()" title="Mover Esquerda (←)">◀</button>
                        <button class="tv-btn" onclick="panRight()" title="Mover Direita (→)">▶</button>
                        <button class="tv-btn" onclick="resetChart()" title="Resetar Escala">⟲ Reset</button>
                        <button class="tv-btn" onclick="toggleFS()" title="Tela Cheia">⛶</button>
                    </div>
                </div>

                <div class="ohlc-hud" id="ohlcHud">Passe o mouse ou use as setas ◀ ▶ ▲ ▼ para navegar e dar zoom</div>
                <div id="chartMain" tabindex="0"></div>
                <div id="chartSub"></div>

                <script>
                const candlesData = {json.dumps(candles_json)};
                const hiloAltaData = {json.dumps(hilo_alta_json)};
                const hiloBaixaData = {json.dumps(hilo_baixa_json)};
                const ema9Data = {json.dumps(ema9_json)};
                const ema21Data = {json.dumps(ema21_json)};
                const vwapData = {json.dumps(vwap_json)};
                const rvolData = {json.dumps(rvol_json)};
                const adxData = {json.dumps(adx_json)};
                const mfiData = {json.dumps(mfi_json)};
                const markersData = {json.dumps(markers_json)};
                const priceLines = {json.dumps(price_lines)};
                const niveisSeg = {json.dumps(niveis_segmentados)};
                const tsIniSeg = {ts_inicio_seg};
                const tsFimSeg = {ts_fim_seg};
                const decimais = {decimais};
                const minMove = {min_move};
                const velasIniciais = {velas_zoom};
                const adxMin = {adx_min};

                const containerMain = document.getElementById('chartMain');
                const containerSub = document.getElementById('chartSub');

                const chart = LightweightCharts.createChart(containerMain, {{
                    layout: {{
                        background: {{ type: 'solid', color: '#0b0f17' }},
                        textColor: '#d1d5db',
                        fontFamily: 'JetBrains Mono, monospace',
                        fontSize: 11
                    }},
                    grid: {{
                        vertLines: {{ color: 'rgba(31, 41, 55, 0.55)' }},
                        horzLines: {{ color: 'rgba(31, 41, 55, 0.55)' }}
                    }},
                    crosshair: {{
                        mode: LightweightCharts.CrosshairMode.Normal,
                        vertLine: {{ color: '#64748b', width: 1, style: 2 }},
                        horzLine: {{ color: '#64748b', width: 1, style: 2 }}
                    }},
                    rightPriceScale: {{
                        borderColor: '#1f2937',
                        autoScale: true,
                        scaleMargins: {{ top: 0.08, bottom: 0.22 }}
                    }},
                    timeScale: {{
                        borderColor: '#1f2937',
                        timeVisible: true,
                        secondsVisible: false,
                        rightOffset: 8,
                        barSpacing: 9,
                        minBarSpacing: 2
                    }},
                    handleScroll: {{ mouseWheel: true, pressedMouseMove: true, horzTouchDrag: true, vertTouchDrag: false }},
                    handleScale: {{ axisPressedMouseMove: true, mouseWheel: true, pinch: true }}
                }});

                const candleSeries = chart.addCandlestickSeries({{
                    upColor: '#00e676',
                    downColor: '#ff5252',
                    borderVisible: false,
                    wickUpColor: '#00e676',
                    wickDownColor: '#ff5252',
                    priceFormat: {{ type: 'price', precision: decimais, minMove: minMove }}
                }});
                candleSeries.setData(candlesData);
                candleSeries.setMarkers(markersData);

                priceLines.forEach(pl => {{
                    candleSeries.createPriceLine({{
                        price: pl.price,
                        color: pl.color,
                        lineWidth: pl.lineWidth,
                        lineStyle: pl.lineStyle,
                        axisLabelVisible: true,
                        title: pl.title
                    }});
                }});

                const seriesNiveis = [];
                let niveisVisiveis = true;

                niveisSeg.forEach(nv => {{
                    const s = chart.addLineSeries({{
                        color: nv.color,
                        lineWidth: nv.width,
                        lineStyle: nv.style,
                        priceLineVisible: false,
                        lastValueVisible: true,
                        title: nv.name,
                        crosshairMarkerVisible: false
                    }});
                    s.setData([
                        {{ time: tsIniSeg, value: nv.price }},
                        {{ time: tsFimSeg, value: nv.price }}
                    ]);
                    seriesNiveis.push(s);
                }});

                function toggleNiveis() {{
                    niveisVisiveis = !niveisVisiveis;
                    const btn = document.getElementById('btnNiveis');
                    btn.classList.toggle('tv-btn-active', niveisVisiveis);
                    seriesNiveis.forEach(s => s.applyOptions({{ visible: niveisVisiveis }}));
                }}

                const hiloAltaSeries = chart.addLineSeries({{ color: '#00e676', lineWidth: 2, priceLineVisible: false, lastValueVisible: false }});
                hiloAltaSeries.setData(hiloAltaData);

                const hiloBaixaSeries = chart.addLineSeries({{ color: '#ff5252', lineWidth: 2, priceLineVisible: false, lastValueVisible: false }});
                hiloBaixaSeries.setData(hiloBaixaData);

                if (ema9Data.length > 0) {{
                    const sEma9 = chart.addLineSeries({{ color: '#facc15', lineWidth: 1, priceLineVisible: false, lastValueVisible: false }});
                    sEma9.setData(ema9Data);
                    const sEma21 = chart.addLineSeries({{ color: '#a855f7', lineWidth: 1, priceLineVisible: false, lastValueVisible: false }});
                    sEma21.setData(ema21Data);
                }}

                if (vwapData.length > 0) {{
                    const sVwap = chart.addLineSeries({{ color: '#38bdf8', lineWidth: 2, priceLineVisible: false, lastValueVisible: false }});
                    sVwap.setData(vwapData);
                }}

                // Histograma Normalizado RVOL (Volume Relativo) travado nos 18% inferiores
                const rvolSeries = chart.addHistogramSeries({{
                    priceFormat: {{ type: 'price', precision: 2, minMove: 0.01 }},
                    priceScaleId: 'rvol_scale',
                    lastValueVisible: false,
                    priceLineVisible: false
                }});
                chart.priceScale('rvol_scale').applyOptions({{
                    scaleMargins: {{ top: 0.82, bottom: 0.0 }}
                }});
                rvolSeries.setData(rvolData);

                // Subpainel Inferior: ADX(14) Amarelo + MFI(14) Ciano
                const subChart = LightweightCharts.createChart(containerSub, {{
                    layout: {{
                        background: {{ type: 'solid', color: '#090d14' }},
                        textColor: '#9ca3af',
                        fontFamily: 'JetBrains Mono, monospace',
                        fontSize: 10
                    }},
                    grid: {{
                        vertLines: {{ color: 'rgba(31, 41, 55, 0.4)' }},
                        horzLines: {{ color: 'rgba(31, 41, 55, 0.4)' }}
                    }},
                    rightPriceScale: {{ borderColor: '#1f2937', autoScale: true }},
                    timeScale: {{ borderColor: '#1f2937', timeVisible: true, visible: true, rightOffset: 8 }},
                    handleScroll: {{ mouseWheel: true, pressedMouseMove: true }},
                    handleScale: {{ mouseWheel: true }}
                }});

                const adxSeries = subChart.addLineSeries({{ color: '#ffd600', lineWidth: 2, title: 'ADX' }});
                adxSeries.setData(adxData);
                adxSeries.createPriceLine({{ price: adxMin, color: '#6b7280', lineWidth: 1, lineStyle: 2, axisLabelVisible: false }});

                const mfiSeries = subChart.addLineSeries({{ color: '#38bdf8', lineWidth: 1.5, title: 'MFI' }});
                mfiSeries.setData(mfiData);
                mfiSeries.createPriceLine({{ price: 80, color: 'rgba(255,82,82,0.45)', lineWidth: 1, lineStyle: 3, axisLabelVisible: false }});
                mfiSeries.createPriceLine({{ price: 20, color: 'rgba(0,230,118,0.45)', lineWidth: 1, lineStyle: 3, axisLabelVisible: false }});

                let syncing = false;
                chart.timeScale().subscribeVisibleLogicalRangeChange(range => {{
                    if (syncing || !range) return;
                    syncing = true;
                    subChart.timeScale().setVisibleLogicalRange(range);
                    syncing = false;
                }});
                subChart.timeScale().subscribeVisibleLogicalRangeChange(range => {{
                    if (syncing || !range) return;
                    syncing = true;
                    chart.timeScale().setVisibleLogicalRange(range);
                    syncing = false;
                }});

                chart.subscribeCrosshairMove(param => {{
                    if (!param || !param.time) return;
                    const bar = param.seriesData.get(candleSeries);
                    const rv = param.seriesData.get(rvolSeries);
                    if (bar) {{
                        const cor = bar.close >= bar.open ? '#00e676' : '#ff5252';
                        const rvTxt = rv ? ` &nbsp;|&nbsp; RVOL: <b style="color:#fbbf24">${{rv.value.toFixed(2)}}x</b>` : '';
                        document.getElementById('ohlcHud').innerHTML =
                            `A: <b>${{bar.open.toFixed(decimais)}}</b> &nbsp; ` +
                            `M: <b>${{bar.high.toFixed(decimais)}}</b> &nbsp; ` +
                            `m: <b>${{bar.low.toFixed(decimais)}}</b> &nbsp; ` +
                            `F: <b style="color:${{cor}}">${{bar.close.toFixed(decimais)}}</b>${{rvTxt}}`;
                    }}
                }});

                function zoomIn() {{
                    const ts = chart.timeScale();
                    const r = ts.getVisibleLogicalRange();
                    if (!r) return;
                    const span = r.to - r.from;
                    const step = Math.max(2, span * 0.2);
                    ts.setVisibleLogicalRange({{ from: r.from + step, to: r.to }});
                }}
                function zoomOut() {{
                    const ts = chart.timeScale();
                    const r = ts.getVisibleLogicalRange();
                    if (!r) return;
                    const span = r.to - r.from;
                    const step = Math.max(2, span * 0.25);
                    ts.setVisibleLogicalRange({{ from: r.from - step, to: r.to }});
                }}
                function panLeft() {{
                    const ts = chart.timeScale();
                    const r = ts.getVisibleLogicalRange();
                    if (!r) return;
                    const shift = Math.max(2, (r.to - r.from) * 0.15);
                    ts.setVisibleLogicalRange({{ from: r.from - shift, to: r.to - shift }});
                }}
                function panRight() {{
                    const ts = chart.timeScale();
                    const r = ts.getVisibleLogicalRange();
                    if (!r) return;
                    const shift = Math.max(2, (r.to - r.from) * 0.15);
                    ts.setVisibleLogicalRange({{ from: r.from + shift, to: r.to + shift }});
                }}
                function resetChart() {{
                    const total = candlesData.length;
                    chart.priceScale('right').applyOptions({{ autoScale: true }});
                    chart.timeScale().setVisibleLogicalRange({{ from: Math.max(0, total - velasIniciais), to: total + 7 }});
                }}
                function toggleFS() {{
                    if (!document.fullscreenElement) {{
                        document.documentElement.requestFullscreen().catch(() => {{}});
                    }} else {{
                        document.exitFullscreen().catch(() => {{}});
                    }}
                }}

                document.addEventListener('keydown', (e) => {{
                    if (e.key === 'ArrowLeft') {{ e.preventDefault(); panLeft(); }}
                    else if (e.key === 'ArrowRight') {{ e.preventDefault(); panRight(); }}
                    else if (e.key === 'ArrowUp' || e.key === '+' || e.key === '=') {{ e.preventDefault(); zoomIn(); }}
                    else if (e.key === 'ArrowDown' || e.key === '-') {{ e.preventDefault(); zoomOut(); }}
                }});

                window.addEventListener('resize', () => {{
                    const w = document.body.clientWidth;
                    const isFS = !!document.fullscreenElement;
                    const hMain = isFS ? window.innerHeight - 165 : 465;
                    const hSub = isFS ? 125 : 118;
                    containerMain.style.height = hMain + 'px';
                    containerSub.style.height = hSub + 'px';
                    chart.resize(w, hMain);
                    subChart.resize(w, hSub);
                }});

                resetChart();
                </script>
            </body>
            </html>
            """
            components.html(tv_chart_html, height=625)

        with col_dir:
            cor_score = "#00e676" if score_confluencia >= 75 else ("#fbbf24" if score_confluencia >= 50 else "#ff5252")
            if score_confluencia >= 75:
                selo_score = "EXPANSÃO A+ (ALTA CONFLUÊNCIA)"
            elif score_confluencia >= 50:
                selo_score = "TRANSIÇÃO / CONFLUÊNCIA MODERADA"
            else:
                selo_score = "CONSOLIDAÇÃO / AGUARDAR GATILHO"

            fig_gauge = go.Figure(go.Indicator(
                mode="gauge+number",
                value=score_confluencia,
                number={"suffix": "%", "font": {"size": 30, "color": cor_score, "family": "JetBrains Mono"}},
                title={
                    "text": f"<b>TERMÔMETRO INSTITUCIONAL</b><br><span style='font-size:10px;color:{cor_score}'>{selo_score}</span>",
                    "font": {"size": 12.5, "color": "#f3f4f6"}
                },
                gauge={
                    "axis": {"range": [0, 100], "tickwidth": 1, "tickcolor": "#4b5563"},
                    "bar": {"color": cor_score},
                    "bgcolor": "#0f172a",
                    "borderwidth": 1,
                    "bordercolor": "#334155",
                    "steps": [
                        {"range": [0, 50], "color": "rgba(255, 82, 82, 0.14)"},
                        {"range": [50, 75], "color": "rgba(251, 191, 36, 0.14)"},
                        {"range": [75, 100], "color": "rgba(0, 230, 118, 0.16)"}
                    ]
                }
            ))
            fig_gauge.update_layout(
                height=210,
                margin=dict(l=20, r=20, t=64, b=8),
                paper_bgcolor="rgba(17, 24, 39, 0.85)",
                font=dict(color="#f3f4f6")
            )
            st.plotly_chart(fig_gauge, use_container_width=True, config={"displayModeBar": False})

            cls_mtf = "pilula-on" if pilar_mtf else "pilula-off"
            cls_adx = "pilula-on" if pilar_adx else "pilula-off"
            cls_vwap = "pilula-on" if pilar_vwap else "pilula-off"
            cls_vol = "pilula-gold" if rvol_agora >= 1.8 else ("pilula-on" if pilar_vol else "pilula-off")
            cls_brt = "pilula-on" if pilar_brt else ("pilula-warn" if cod_brt in ["MORTA", "FDS"] else "pilula-off")

            st.markdown(
                f'<div class="pilulas-grid">'
                f'<div class="pilula {cls_mtf}" title="Alinhamento Multi-Timeframe">MTF {alinhados_sup}/3</div>'
                f'<div class="pilula {cls_adx}" title="Força ADX">ADX {adx_agora:.0f}</div>'
                f'<div class="pilula {cls_vwap}" title="Preço vs VWAP">VWAP</div>'
                f'<div class="pilula {cls_vol}" title="Volume Relativo (RVOL) e Fluxo MFI">VOL {rvol_agora:.1f}x</div>'
                f'<div class="pilula {cls_brt}" title="{desc_brt}">BRT</div>'
                f'</div>',
                unsafe_allow_html=True
            )

            if macro_dados:
                dxy_item, chf_item = macro_dados[0], macro_dados[1]
                if "EURUSD" in ativo.upper():
                    confirma_macro = (dxy_item["est"] == -hilo_atual) or (chf_item["est"] == -hilo_atual)
                    status_macro = "✅ MACRO CONFIRMA EUR/USD" if confirma_macro else "⚠️ DIVERGÊNCIA MACRO (DXY/CHF)"
                    cor_macro = "#00e676" if confirma_macro else "#fbbf24"
                else:
                    status_macro = "🌐 TERMÔMETRO GLOBAL DO DÓLAR"
                    cor_macro = "#93c5fd"

                st.markdown(
                    f'<div class="cockpit-box">'
                    f'<div class="cockpit-title" style="color:{cor_macro};">{status_macro}</div>'
                    f'<div class="exec-grid" style="margin-top:0;">'
                    f'<div class="exec-card"><div class="card-titulo">{dxy_item["nome"]}</div>'
                    f'<div class="card-numero" style="font-size:13.5px; color:{dxy_item["cor"]};">{dxy_item["dir"]}</div>'
                    f'<div class="mono" style="font-size:10px; color:#9ca3af;">{dxy_item["preco"]} ({dxy_item["var"]})</div></div>'
                    f'<div class="exec-card"><div class="card-titulo">{chf_item["nome"]}</div>'
                    f'<div class="card-numero" style="font-size:13.5px; color:{chf_item["cor"]};">{chf_item["dir"]}</div>'
                    f'<div class="mono" style="font-size:10px; color:#9ca3af;">{chf_item["preco"]} ({chf_item["var"]})</div></div>'
                    f'</div></div>',
                    unsafe_allow_html=True
                )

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
            distancia_stop = abs(entrada - stop_loss) if hilo_favor else (atr_agora * mult_atr)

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
                f'<div class="exec-card" style="border-color: #3b82f6;"><div class="card-titulo" style="color:#60a5fa;">Lote Sugerido</div><div class="card-numero" style="color:#60a5fa; font-size:15px;">{label_lote}</div></div>'
                f'<div class="exec-card" style="border-color: #ff5252;"><div class="card-titulo" style="color:#ff5252;">Risco Stop</div><div class="card-numero" style="color:#ff5252; font-size:15px;">- {risco_dinheiro:.2f}</div></div>'
                f'<div class="exec-card" style="border-color: #fbbf24;"><div class="card-titulo" style="color:#fbbf24;">Parcial 50%</div><div class="card-numero" style="color:#fbbf24; font-size:14px;">{label_parcial}</div></div>'
                f'<div class="exec-card" style="border-color: #00e676;"><div class="card-titulo" style="color:#00e676;">TP3 ({rr_alvo}x)</div><div class="card-numero" style="color:#00e676; font-size:15px;">+ {lucro_estimado:.2f}</div></div>'
                f'</div></div>',
                unsafe_allow_html=True
            )

            total_ops, wins, losses, win_rate, profit_factor, saldo_r = simular_backtest(df, gatilhos_unicos, mult_atr, rr_alvo)
            cor_saldo = "#00e676" if saldo_r >= 0 else "#ff5252"

            st.markdown(
                f'<div class="cockpit-box">'
                f'<div class="cockpit-title">📊 Auditoria Backtest ({ativo.upper()})</div>'
                f'<div class="exec-grid">'
                f'<div class="exec-card"><div class="card-titulo">Trades Concluídos</div><div class="card-numero" style="font-size:13.5px;">{total_ops} ({wins}W/{losses}L)</div></div>'
                f'<div class="exec-card"><div class="card-titulo">Win Rate / PF</div><div class="card-numero" style="color:#00e5ff; font-size:13.5px;">{win_rate:.1f}% • {profit_factor:.2f}</div></div>'
                f'</div>'
                f'<div class="exec-card" style="margin-top:8px; border-color:{cor_saldo};">'
                f'<div class="card-titulo">Saldo Líquido Acumulado</div>'
                f'<div class="card-numero" style="color:{cor_saldo}; font-size:16px;">{saldo_r:+.1f} R (Riscos)</div>'
                f'</div></div>',
                unsafe_allow_html=True
            )

        with st.expander("📜 Histórico Completo dos Últimos Gatilhos (Viradas de Tendência)", expanded=False):
            if not gatilhos_unicos.empty:
                hist = gatilhos_unicos[["Sinal", "Close", "VWAP", "RVOL", "MFI", "ADX"]].tail(15).iloc[::-1].copy()
                hist.index = hist.index.strftime("%d/%m/%Y %H:%M")
                hist["Sinal"] = hist["Sinal"].map({"COMPRA": "🟢 COMPRA", "VENDA": "🔴 VENDA"})
                hist["Close"] = hist["Close"].map(lambda x: f"{x:.{decimais}f}")
                hist["VWAP"] = hist["VWAP"].map(lambda x: f"{x:.{decimais}f}")
                hist["RVOL"] = hist["RVOL"].map(lambda x: f"{x:.2f}x")
                hist["MFI"] = hist["MFI"].map(lambda x: f"{x:.0f}")
                hist["ADX"] = hist["ADX"].map(lambda x: f"{x:.1f}")
                hist.columns = ["Direção", "Preço Gatilho", "VWAP Inst.", "RVOL", "MFI(14)", "ADX"]
                st.dataframe(hist, use_container_width=True)
            else:
                st.caption("Nenhuma virada recente registrada no período selecionado.")
