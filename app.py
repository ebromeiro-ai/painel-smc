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

        /* COLUNA 1: RELÓGIO CIRCULAR */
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

        /* COLUNA 2: MARKETS NOW */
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

        /* COLUNA 3: JANELAS NOBRES • EUR/USD & XAU/USD */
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

        /* Semáforo Dinâmico */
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

        /* Tabela Fixa de Horários Nobres */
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

        /* Rodapé Regra de Ouro */
        .gold-rule-footer {
            margin-top: 9px; padding: 8px 10px; border-radius: 8px;
            background: rgba(30, 41, 59, 0.65); border-left: 3px solid #38bdf8;
            font-size: 11px; line-height: 1.38; color: #cbd5e1;
        }
    </style>
    </head>
    <body>
        <div class="grid-3-cols">
            <!-- COLUNA 1: RELÓGIO CIRCULAR 24H -->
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

            <!-- COLUNA 2: MARKETS NOW -->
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

            <!-- COLUNA 3: JANELAS NOBRES • EUR/USD & XAU/USD -->
            <div class="col-guide">
                <div>
                    <div class="guide-header">
                        <span class="guide-title">🎯 Janelas Nobres • EUR/USD & XAU/USD</span>
                        <span class="brt-clock-badge" id="brtDigitalClock">--:--:-- BRT</span>
                    </div>

                    <!-- Semáforo Dinâmico -->
                    <div class="semaforo-card sem-neutro" id="semaforoBox">
                        <div class="sem-status-row" id="semaforoTitulo">⚪ SINCRONIZANDO JANELA BRT...</div>
                        <div class="sem-desc" id="semaforoTexto">Aguardando leitura do horário local de Brasília.</div>
                    </div>

                    <!-- Tabela Fixa de Horários Nobres -->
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

                <!-- Rodapé: Regra de Ouro -->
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

        // Fim de semana (Sábado, Sexta após 19:05, Domingo antes de 19:00)
        const fimDeSemana = (dia === 6) || (dia === 5 && totalMin >= 19 * 60 + 5) || (dia === 0 && totalMin < 19 * 60);

        if (fimDeSemana) {
            box.className = "semaforo-card sem-neutro";
            titulo.style.color = "#9ca3af";
            titulo.innerHTML = "⚪ MERCADO FECHADO (FIM DE SEMANA) • CRIPTO 24/7 ATIVO";
            texto.innerHTML = "Bolsas de Forex e Ouro (XAU/USD) fechadas até Domingo 19:00 BRT. Apenas <b>Cripto 24/7 (BTC, ETH, SOL)</b> operando em liquidez contínua.";
            return;
        }

        // 04:00 – 06:30 BRT (240 a 390 min) -> VERDE
        if (totalMin >= 4 * 60 && totalMin <= 6 * 60 + 30) {
            box.className = "semaforo-card sem-verde";
            titulo.style.color = "#34d399";
            titulo.innerHTML = "🟢 JANELA NOBRE ATIVA • ABERTURA EUROPA (04:00 – 06:30)";
            texto.innerHTML = "Primeiras 2h Europa — Frankfurt (04h) + Londres (05h). Vigiar varredura (<b>Judas Swing</b>) das extremidades da Ásia.";
        }
        // 09:30 – 13:00 BRT (570 a 780 min) -> DOURADO
        else if (totalMin >= 9 * 60 + 30 && totalMin <= 13 * 60) {
            box.className = "semaforo-card sem-dourado";
            titulo.style.color = "#fbbf24";
            titulo.innerHTML = "🟡 GOLDEN HOURS ATIVAS • LONDRES + NY (09:30 – 13:00)";
            texto.innerHTML = "Golden Hours (Sobreposição Londres + NY) — Pico máximo de liquidez e spreads mínimos. Atenção às notícias USD às <b>09:30 / 10:30</b>.";
        }
        // 17:55 – 19:05 BRT (1075 a 1145 min) -> VERMELHO
        else if (totalMin >= 17 * 60 + 55 && totalMin <= 19 * 60 + 5) {
            box.className = "semaforo-card sem-vermelho";
            titulo.style.color = "#f87171";
            titulo.innerHTML = "🔴 ALERTA CRÍTICO • ZONA MORTA / ROLLOVER (17:55 – 19:05)";
            texto.innerHTML = "Zona Morta / Alerta de Spread (Rollover) — <b>Não operar XAU/USD</b> devido ao alargamento severo de spread e baixa liquidez.";
        }
        // Demais horários -> NEUTRO / CINZA (Ciclo AMD Acumulação)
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
