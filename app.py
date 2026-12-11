import streamlit as st
import yfinance as yf
import pandas as pd
import numpy as np
import plotly.graph_objects as go
from plotly.subplots import make_subplots

st.set_page_config(page_title="Painel SMC + Plano de Trade", layout="wide")
st.title("🎯 Painel SMC: Entrada, Stop Loss, Stop Gain e Expansão")

# Barra Lateral
st.sidebar.header("Configurações do Ativo")
ativo = st.sidebar.text_input("Código do Ativo", value="EURUSD=X")
periodo = st.sidebar.selectbox("Período Histórico", ["1mo", "3mo", "6mo", "1y"], index=1)
intervalo = st.sidebar.selectbox("Tempo Gráfico", ["15m", "1h", "1d"], index=1)

st.sidebar.subheader("Parâmetros do Plano de Trade")
swing_len = st.sidebar.slider("Sensibilidade SMC (Topos/Fundos)", 4, 15, 7)
adx_min = st.sidebar.slider("ADX Mínimo (Força)", 15, 40, 20)
mult_atr = st.sidebar.number_input("Multiplicador Stop Loss (ATR)", value=1.5, step=0.5)
rr_alvo = st.sidebar.number_input("Alvo Stop Gain (Risco x Retorno)", value=2.5, step=0.5)

st.sidebar.markdown("---")
st.sidebar.caption("Exemplos: EURUSD=X, GC=F (Ouro), BTC-USD, PETR4.SA, VALE3.SA")

@st.cache_data(ttl=300)
def carregar_dados(ticker, per, interv):
    df = yf.download(ticker, period=per, interval=interv, progress=False)
    if hasattr(df.columns, "levels"):
        df.columns = df.columns.get_level_values(0)
    df.dropna(inplace=True)
    return df

def calcular_indicadores(df):
    # ATR (14)
    high_low = df["High"] - df["Low"]
    high_close = (df["High"] - df["Close"].shift()).abs()
    low_close = (df["Low"] - df["Close"].shift()).abs()
    tr = pd.concat([high_low, high_close, low_close], axis=1).max(axis=1)
    df["ATR"] = tr.ewm(alpha=1/14, adjust=False).mean()

    # ADX (14)
    up_move = df["High"].diff()
    down_move = -df["Low"].diff()
    plus_dm = np.where((up_move > down_move) & (up_move > 0), up_move, 0.0)
    minus_dm = np.where((down_move > up_move) & (down_move > 0), down_move, 0.0)
    plus_di = 100 * pd.Series(plus_dm, index=df.index).ewm(alpha=1/14, adjust=False).mean() / df["ATR"]
    minus_di = 100 * pd.Series(minus_dm, index=df.index).ewm(alpha=1/14, adjust=False).mean() / df["ATR"]
    dx = (abs(plus_di - minus_di) / (plus_di + minus_di).replace(0, np.nan)) * 100
    df["ADX"] = dx.ewm(alpha=1/14, adjust=False).mean()

    # HiLo Activator (13)
    sma_high = df["High"].rolling(13).mean()
    sma_low = df["Low"].rolling(13).mean()
    hilo = np.zeros(len(df))
    estado = 1
    for i in range(1, len(df)):
        if df["Close"].iloc[i] > sma_high.iloc[i - 1]:
            estado = 1
        elif df["Close"].iloc[i] < sma_low.iloc[i - 1]:
            estado = -1
        hilo[i] = sma_low.iloc[i] if estado == 1 else sma_high.iloc[i]
    df["HILO"] = hilo
    return df

def detectar_smc(df, janela):
    obs = []
    topos, fundos = [], []
    for i in range(janela, len(df) - janela):
        # Topo local (Swing High) -> Order Block de Venda
        if df["High"].iloc[i] == df["High"].iloc[i - janela : i + janela + 1].max():
            topos.append((df.index[i], df["High"].iloc[i]))
            # Procura última vela de alta antes da queda
            for k in range(i, max(i - 3, 0), -1):
                if df["Close"].iloc[k] > df["Open"].iloc[k]:
                    obs.append({"tipo": -1, "data": df.index[k], "top": df["High"].iloc[k], "bottom": df["Low"].iloc[k]})
                    break
        # Fundo local (Swing Low) -> Order Block de Compra
        if df["Low"].iloc[i] == df["Low"].iloc[i - janela : i + janela + 1].min():
            fundos.append((df.index[i], df["Low"].iloc[i]))
            for k in range(i, max(i - 3, 0), -1):
                if df["Close"].iloc[k] < df["Open"].iloc[k]:
                    obs.append({"tipo": 1, "data": df.index[k], "top": df["High"].iloc[k], "bottom": df["Low"].iloc[k]})
                    break
    return obs, topos, fundos

if ativo:
    df = carregar_dados(ativo, periodo, intervalo)

    if df.empty or len(df) < 35:
        st.error("Sem dados suficientes neste tempo gráfico. Tenta aumentar o período ou mudar o código do ativo.")
    else:
        df = calcular_indicadores(df)
        obs, topos, fundos = detectar_smc(df, swing_len)

        # Gatilhos de Entrada
        df["Sinal"] = "NEUTRO"
        compra = (df["Close"] > df["HILO"]) & (df["ADX"] > adx_min) & (df["HILO"] > 0)
        venda = (df["Close"] < df["HILO"]) & (df["ADX"] > adx_min) & (df["HILO"] > 0)
        df.loc[compra, "Sinal"] = "COMPRA"
        df.loc[venda, "Sinal"] = "VENDA"

        sinais_validos = df[df["Sinal"] != "NEUTRO"]
        decimais = 4 if df["Close"].iloc[-1] < 10 else 2

        topo_ref = topos[-1][1] if topos else df["High"].max()
        fundo_ref = fundos[-1][1] if fundos else df["Low"].min()
        amplitude_fib = abs(topo_ref - fundo_ref)

        if not sinais_validos.empty:
            ultimo_sinal = sinais_validos.iloc[-1]
            data_sinal = sinais_validos.index[-1]
            direcao = ultimo_sinal["Sinal"]
            entrada = ultimo_sinal["Close"]
            risco = ultimo_sinal["ATR"] * mult_atr

            if direcao == "COMPRA":
                stop_loss = entrada - risco
                stop_gain = entrada + (risco * rr_alvo)
                expansao_1618 = topo_ref + (amplitude_fib * 0.618)
                saida_tecnica = f"Perda do HiLo ({df['HILO'].iloc[-1]:.{decimais}f})"
            else:
                stop_loss = entrada + risco
                stop_gain = entrada - (risco * rr_alvo)
                expansao_1618 = fundo_ref - (amplitude_fib * 0.618)
                saida_tecnica = f"Superação do HiLo ({df['HILO'].iloc[-1]:.{decimais}f})"

            st.subheader(f"📌 Plano de Operação Atual: {direcao} (Gatilho em {data_sinal.strftime('%d/%m %H:%M')})")
            c1, c2, c3, c4, c5 = st.columns(5)
            c1.metric("Preço Atual", f"{df['Close'].iloc[-1]:.{decimais}f}")
            c2.metric("🟢 Entrada", f"{entrada:.{decimais}f}")
            c3.metric("🔴 Stop Loss", f"{stop_loss:.{decimais}f}")
            c4.metric(f"💰 Stop Gain ({rr_alvo}x)", f"{stop_gain:.{decimais}f}")
            c5.metric("🚀 Expansão Fib 161.8%", f"{expansao_1618:.{decimais}f}")
            st.info(f"**Regra de Saída Antecipada (Trailing):** Encerrar operação se houver {saida_tecnica}.")
        else:
            st.warning("Nenhum sinal direcional forte ativo no momento (ADX abaixo do filtro).")

        # Gráfico Interativo
        fig = make_subplots(rows=2, cols=1, shared_xaxes=True, vertical_spacing=0.05, row_heights=[0.78, 0.22])

        fig.add_trace(go.Candlestick(
            x=df.index[15:], open=df["Open"].iloc[15:], high=df["High"].iloc[15:],
            low=df["Low"].iloc[15:], close=df["Close"].iloc[15:], name="Preço"
        ), row=1, col=1)

        fig.add_trace(go.Scatter(
            x=df.index[15:], y=df["HILO"].iloc[15:], mode="lines", name="HiLo (Saída Móvel)",
            line=dict(color="orange", width=1.4)
        ), row=1, col=1)

        # Order Blocks SMC
        for ob in obs[-6:]:
            cor_ob = "rgba(0, 255, 100, 0.16)" if ob["tipo"] == 1 else "rgba(255, 50, 50, 0.16)"
            fig.add_shape(
                type="rect", x0=ob["data"], x1=df.index[-1], y0=ob["bottom"], y1=ob["top"],
                fillcolor=cor_ob, line=dict(width=0), row=1, col=1
            )

        # Linhas do Plano de Trade
        if not sinais_validos.empty:
            niveis = [
                (entrada, "cyan", "solid", f"ENTRADA: {entrada:.{decimais}f}"),
                (stop_loss, "red", "dash", f"STOP LOSS: {stop_loss:.{decimais}f}"),
                (stop_gain, "lime", "dash", f"STOP GAIN: {stop_gain:.{decimais}f}"),
                (expansao_1618, "magenta", "dot", f"EXPANSÃO 161.8%: {expansao_1618:.{decimais}f}")
            ]
            for valor, cor, estilo, texto in niveis:
                fig.add_hline(
                    y=valor, line_color=cor, line_dash=estilo, line_width=1.5,
                    annotation_text=texto, annotation_position="top left", row=1, col=1
                )

        # ADX no painel inferior
        fig.add_trace(go.Scatter(
            x=df.index[15:], y=df["ADX"].iloc[15:], mode="lines", name="ADX (14)", line=dict(color="yellow")
        ), row=2, col=1)
        fig.add_hline(y=adx_min, line_dash="dash", line_color="gray", row=2, col=1)

        fig.update_layout(height=680, xaxis_rangeslider_visible=False, template="plotly_dark", margin=dict(l=10, r=10, t=30, b=10))
        st.plotly_chart(fig, use_container_width=True)
