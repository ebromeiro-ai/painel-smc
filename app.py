import streamlit as st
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
        border-left: 8px solid #ff5252; margin-bottom: 15px;
        box-shadow: 0 4px 12px rgba(211, 47, 47, 0.35);
    }
    .banner-compra {
        background: linear-gradient(90deg, #004d26 0%, #008947 100%);
        color: white; padding: 16px 20px; border-radius: 10px;
        border-left: 8px solid #00e676; margin-bottom: 15px;
        box-shadow: 0 4px 12px rgba(0, 200, 83, 0.35);
    }
    .banner-neutro {
        background-color: #1e222d; color: #b2b5be; padding: 16px 20px;
        border-radius: 10px; border-left: 8px solid #787b86; margin-bottom: 15px;
    }
    .grid-plano {
        display: grid; grid-template-columns: repeat(auto-fit, minmax(135px, 1fr));
        gap: 10px; margin-bottom: 15px;
    }
    .card-valor {
        background-color: #161a25; border: 1px solid #2a2e39;
        border-radius: 8px; padding: 10px 12px; text-align: center;
    }
    .card-titulo { font-size: 12px; color: #9ca3af; margin-bottom: 4px; text-transform: uppercase; }
    .card-numero { font-size: 19px; font-weight: 700; color: #ffffff; }
    .card-risco-destaque {
        background-color: #161a25; border: 1px solid #3b82f6;
        border-radius: 10px; padding: 14px; text-align: center;
    }
</style>
""", unsafe_allow_html=True)

st.markdown("###  Painel SMC & Fluxo Quantitativo")

# Barra Lateral: Ativo e Calibragem
st.sidebar.header(" Configurações do Ativo")
ativo = st.sidebar.text_input("Código do Ativo", value="EURUSD=X")
intervalo = st.sidebar.selectbox("Tempo Gráfico (Timeframe)", ["1m", "5m", "15m", "1h", "1d"], index=2)

# Ajuste automático de período compatível com o Yahoo Finance
opcoes_periodo = {
    "1m": ["1d", "5d"],
    "5m": ["5d", "1mo"],
    "15m": ["5d", "1mo"],
    "1h": ["1mo", "3mo", "6mo"],
    "1d": ["3mo", "6mo", "1y", "2y"]
}
periodo = st.sidebar.selectbox("Período Histórico", opcoes_periodo[intervalo], index=len(opcoes_periodo[intervalo]) - 1)

st.sidebar.subheader(" Calibragem dos Indicadores")
hilo_len = st.sidebar.slider("Período HiLo Activator", 5, 34, 13)
swing_len = st.sidebar.slider("Sensibilidade SMC (Topos/Fundos)", 4, 15, 7)
adx_min = st.sidebar.slider("ADX Mínimo (Força)", 15, 40, 20)
mult_atr = st.sidebar.number_input("Multiplicador Stop Loss (ATR)", value=1.5, step=0.5)
rr_alvo = st.sidebar.number_input("Alvo Stop Gain (Risco x Retorno)", value=2.5, step=0.5)
velas_zoom = st.sidebar.slider("Velas Visíveis no Zoom Inicial", 40, 200, 90)

st.sidebar.markdown("---")
st.sidebar.caption("Exemplos: EURUSD=X, GC=F (Ouro), BTC-USD, PETR4.SA, VALE3.SA")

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

    # HiLo Activator com separação de estado (1 = Alta / Verde, -1 = Baixa / Vermelho)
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

def detectar_smc(df, janela):
    obs = []
    topos, fundos = [], []
    for i in range(janela, len(df) - janela):
        if df["High"].iloc[i] == df["High"].iloc[i - janela : i + janela + 1].max():
            topos.append((df.index[i], df["High"].iloc[i]))
            for k in range(i, max(i - 3, 0), -1):
                if df["Close"].iloc[k] > df["Open"].iloc[k]:
                    obs.append({"tipo": -1, "data": df.index[k], "top": df["High"].iloc[k], "bottom": df["Low"].iloc[k]})
                    break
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
        st.error("Sem dados suficientes neste tempo gráfico. Tente selecionar outro período ou ativo.")
    else:
        df = calcular_indicadores(df, hilo_len)
        obs, topos, fundos = detectar_smc(df, swing_len)

        df["Sinal"] = "NEUTRO"
        compra = (df["Close"] > df["HILO"]) & (df["ADX"] > adx_min) & (df["HILO"] > 0)
        venda = (df["Close"] < df["HILO"]) & (df["ADX"] > adx_min) & (df["HILO"] > 0)
        df.loc[compra, "Sinal"] = "COMPRA"
        df.loc[venda, "Sinal"] = "VENDA"

        df["Mudanca_Sinal"] = df["Sinal"] != df["Sinal"].shift(1)
        gatilhos_unicos = df[(df["Sinal"] != "NEUTRO") & (df["Mudanca_Sinal"])]

        sinal_atual_ativo = df["Sinal"].iloc[-1] != "NEUTRO" and not gatilhos_unicos.empty
        decimais = 5 if df["Close"].iloc[-1] < 10 else 2

        # Cálculo da Expansão Fibonacci baseado na pernada estrutural recente (visível no zoom)
        inicio_zoom_calc = max(0, len(df) - velas_zoom)
        df_recente = df.iloc[inicio_zoom_calc:]
        topos_recentes = [t[1] for t in topos if t[0] >= df_recente.index[0]]
        fundos_recentes = [f[1] for f in fundos if f[0] >= df_recente.index[0]]

        topo_ref = topos_recentes[-1] if topos_recentes else df_recente["High"].max()
        fundo_ref = fundos_recentes[-1] if fundos_recentes else df_recente["Low"].min()
        amplitude_fib = abs(topo_ref - fundo_ref)

        if sinal_atual_ativo:
            # Puxa exatamente o candle da virada (sincronizado com a 1ª linha do histórico)
            gatilho_exato = gatilhos_unicos.iloc[-1]
            data_sinal = gatilhos_unicos.index[-1]
            direcao = gatilho_exato["Sinal"]
            entrada = gatilho_exato["Close"]
            risco = gatilho_exato["ATR"] * mult_atr

            if direcao == "COMPRA":
                stop_loss = entrada - risco
                stop_gain = entrada + (risco * rr_alvo)
                expansao_1618 = max(topo_ref, entrada) + (amplitude_fib * 0.618)
                saida_tecnica = f"Perda do HiLo ({df['HILO'].iloc[-1]:.{decimais}f})"
                classe_banner = "banner-compra"
                icone_dir = "🟢 SINAL ATIVO: COMPRA"
            else:
                stop_loss = entrada + risco
                stop_gain = entrada - (risco * rr_alvo)
                expansao_1618 = min(fundo_ref, entrada) - (amplitude_fib * 0.618)
                saida_tecnica = f"Superação do HiLo ({df['HILO'].iloc[-1]:.{decimais}f})"
                classe_banner = "banner-venda"
                icone_dir = "🔴 SINAL ATIVO: VENDA"

            # Banner Colorido Sincronizado
            st.markdown(f"""
            <div class="{classe_banner}">
                <div style="font-size: 22px; font-weight: 800; letter-spacing: 0.5px;">{icone_dir}</div>
                <div style="font-size: 13px; opacity: 0.95; margin-top: 4px;">
                    Ativo: <b>{ativo.upper()}</b> ({intervalo}) &nbsp;|&nbsp; Gatilho: <b>{data_sinal.strftime('%d/%m %H:%M')}</b> &nbsp;|&nbsp;
                    Trailing Stop: <b>{saida_tecnica}</b>
                </div>
            </div>
            """, unsafe_allow_html=True)

            # Grid Compacto com os 5 Valores
            st.markdown(f"""
            <div class="grid-plano">
                <div class="card-valor">
                    <div class="card-titulo">Preço Atual</div>
                    <div class="card-numero">{df['Close'].iloc[-1]:.{decimais}f}</div>
                </div>
                <div class="card-valor" style="border-color: #00bcd4;">
                    <div class="card-titulo" style="color: #00e5ff;">Entrada (Gatilho)</div>
                    <div class="card-numero" style="color: #00e5ff;">{entrada:.{decimais}f}</div>
                </div>
                <div class="card-valor" style="border-color: #ff5252;">
                    <div class="card-titulo" style="color: #ff5252;">Stop Loss</div>
                    <div class="card-numero" style="color: #ff5252;">{stop_loss:.{decimais}f}</div>
                </div>
                <div class="card-valor" style="border-color: #00e676;">
                    <div class="card-titulo" style="color: #00e676;">Stop Gain ({rr_alvo}x)</div>
                    <div class="card-numero" style="color: #00e676;">{stop_gain:.{decimais}f}</div>
                </div>
                <div class="card-valor" style="border-color: #e040fb;">
                    <div class="card-titulo" style="color: #ea80fc;">Expansão 161.8%</div>
                    <div class="card-numero" style="color: #ea80fc;">{expansao_1618:.{decimais}f}</div>
                </div>
            </div>
            """, unsafe_allow_html=True)
        else:
            entrada = df["Close"].iloc[-1]
            stop_loss = entrada - (df["ATR"].iloc[-1] * mult_atr)
            stop_gain = entrada + (df["ATR"].iloc[-1] * mult_atr * rr_alvo)
            expansao_1618 = stop_gain
            st.markdown("""
            <div class="banner-neutro">
                <div style="font-size: 18px; font-weight: 700;">⚪ AGUARDANDO GATILHO (MERCADO LATERAL)</div>
                <div style="font-size: 13px; margin-top: 4px;">ADX abaixo do nível mínimo configurado. Nenhum sinal direcional forte ativo no momento.</div>
            </div>
            """, unsafe_allow_html=True)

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

        # HiLo Verde (Tendência de Alta) e HiLo Vermelho (Tendência de Baixa)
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

        if sinal_atual_ativo:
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
        y_min = min(df_zoom["Low"].min(), stop_gain if sinal_atual_ativo else df_zoom["Low"].min()) * 0.999
        y_max = max(df_zoom["High"].max(), stop_loss if sinal_atual_ativo else df_zoom["High"].max()) * 1.001

        fig.update_layout(
            height=560,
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
        # CALCULADORA DE GESTÃO DE RISCO E TAMANHO DE LOTE (VISÍVEL NA TELA PRINCIPAL)
        # ==============================================================================
        st.markdown("---")
        st.markdown("####  Calculadora de Risco & Tamanho de Lote (MT5 / Corretora)")

        col_r1, col_r2, col_r3 = st.columns(3)
        with col_r1:
            capital = st.number_input(" Banca / Saldo ($ ou R$)", min_value=10.0, value=1000.0, step=100.0)
        with col_r2:
            risco_pct = st.number_input(" Risco por Operação (%)", min_value=0.1, max_value=20.0, value=1.0, step=0.25)
        with col_r3:
            tipo_contrato = st.selectbox(
                " Tipo de Contrato",
                ["Forex (1 Lote = 100.000 unid.)", "Ouro XAU/USD (1 Lote = 100 oz)", "Ações / Cripto (Unidades Diretas)"]
            )

        risco_dinheiro = capital * (risco_pct / 100.0)
        distancia_stop = abs(entrada - stop_loss)

        if distancia_stop > 0:
            unidades_totais = risco_dinheiro / distancia_stop
            if "Forex" in tipo_contrato:
                lote_final = unidades_totais / 100000.0
                label_lote = f"{lote_final:.2f} Lotes"
            elif "Ouro" in tipo_contrato:
                lote_final = unidades_totais / 100.0
                label_lote = f"{lote_final:.2f} Lotes"
            else:
                label_lote = f"{unidades_totais:.2f} Unid."
        else:
            label_lote = "0.00"

        lucro_estimado = risco_dinheiro * rr_alvo

        st.markdown(f"""
        <div class="grid-plano" style="margin-top: 10px;">
            <div class="card-risco-destaque" style="border-color: #ff5252;">
                <div class="card-titulo" style="color: #ff5252;">Risco Máximo (Stop Loss)</div>
                <div class="card-numero" style="color: #ff5252;">- {risco_dinheiro:.2f}</div>
            </div>
            <div class="card-risco-destaque" style="border-color: #3b82f6; background-color: #172033;">
                <div class="card-titulo" style="color: #60a5fa;">Tamanho Ideal da Ordem</div>
                <div class="card-numero" style="color: #60a5fa;">{label_lote}</div>
            </div>
            <div class="card-risco-destaque" style="border-color: #00e676;">
                <div class="card-titulo" style="color: #00e676;">Lucro Alvo (Stop Gain)</div>
                <div class="card-numero" style="color: #00e676;">+ {lucro_estimado:.2f}</div>
            </div>
        </div>
        """, unsafe_allow_html=True)

        # Histórico dos Últimos Gatilhos
        st.markdown("####  Histórico dos Últimos Gatilhos (Viradas de Tendência)")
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
