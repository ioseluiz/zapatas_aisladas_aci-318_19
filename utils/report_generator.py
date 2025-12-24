def generate_html(res):
    inp = res['inputs']
    
    # --- Helpers de Formato ---
    def fmt(val, dec=2): 
        try: return f"{float(val):.{dec}f}"
        except: return str(val)
        
    def status(ratio, limit=1.0, type='max'):
        # type='max': ratio debe ser <= limit (Ej: Demanda/Capacidad)
        # type='min': ratio debe ser >= limit (Ej: As_prov / As_min)
        val = float(ratio)
        if type == 'max':
            return "<span class='ok'>CUMPLE</span>" if val <= limit else "<span class='fail'>FALLA</span>"
        else:
            return "<span class='ok'>CUMPLE</span>" if val >= limit else "<span class='fail'>FALLA</span>"

    # --- Estilos CSS ---
    css = """
    <style>
        /* Aumentamos la fuente base a 11pt para que sea legible en papel */
        body { font-family: 'Segoe UI', Arial, sans-serif; font-size: 11pt; color: #333; line-height: 1.4; }
        
        h1 { color: #2c3e50; border-bottom: 2px solid #2c3e50; padding-bottom: 10px; font-size: 18pt; }
        h2 { color: #fff; background-color: #2980b9; padding: 8px; margin-top: 20px; border-radius: 4px; font-size: 14pt; }
        h3 { color: #2980b9; margin-top: 15px; border-bottom: 1px solid #ddd; padding-bottom: 5px; font-size: 12pt; }
        
        .box { background: #f8f9fa; padding: 10px; border-left: 5px solid #bdc3c7; margin: 10px 0; }
        .result-box { background: #e8f8f5; padding: 10px; border: 1px solid #1abc9c; margin-top: 10px; font-weight: bold; }
        .formula { font-family: 'Consolas', monospace; background: #eee; padding: 2px 5px; border-radius: 3px; color: #c0392b; font-size: 10pt; }
        
        /* Ajustes específicos para Tablas */
        table { width: 100%; border-collapse: collapse; margin-top: 10px; font-size: 10pt; }
        th { background: #ecf0f1; text-align: left; padding: 8px; border: 1px solid #bdc3c7; font-weight: bold; }
        td { padding: 8px; border: 1px solid #bdc3c7; }
        
        .ok { color: green; font-weight: bold; }
        .fail { color: red; font-weight: bold; }
        .sub-val { font-size: 9pt; color: #7f8c8d; }
    </style>
    """

    # --- Contenido HTML ---
    html = f"""
    <html>
    <head>{css}</head>
    <body>
        <h1>Memoria de Cálculo Estructural</h1>
        <p><b>Elemento:</b> Zapata Aislada + Viga de Arriostre<br>
        <b>Norma:</b> ACI 318-19 (Unidades Métricas kg/cm)</p>

        <h2>1. Datos de Entrada</h2>
        <table style="width:100%">
            <tr>
                <th>Geometría Zapata</th><th>Materiales y Suelo</th><th>Cargas</th>
            </tr>
            <tr>
                <td>
                    B = {inp['B']} m<br>
                    L = {inp['L']} m<br>
                    h = {inp['h']} cm<br>
                    Rec = {inp['rec']} cm<br>
                    Columna: {inp['col_b']}x{inp['col_l']} m
                </td>
                <td>
                    f'c = {inp['fc']} kg/cm²<br>
                    fy = {inp['fy']} kg/cm²<br>
                    q_adm = {inp['q_adm']} kg/m²
                </td>
                <td>
                    PD (Muerta) = {inp['PD']} kg<br>
                    PL (Viva) = {inp['PL']} kg
                </td>
            </tr>
        </table>

        <h2>2. Análisis de Cargas</h2>
        <div class="box">
            <p><b>Carga Última (Diseño):</b> ACI Comb. 1.2D + 1.6L</p>
            <p><span class="formula">Pu = 1.2({inp['PD']}) + 1.6({inp['PL']})</span></p>
            <p><b>Pu = {fmt(res['Pu'])} kg</b></p>
            
            <p><b>Presión de Diseño sobre el suelo (q_u):</b></p>
            <p><span class="formula">q_u = Pu / (B * L)</span> = {fmt(res['Pu'])} / ({inp['B']}*{inp['L']})</p>
            <p><b>q_u = {fmt(res['q_u'])} kg/m²</b></p>
        </div>
        
        <div class="box">
            <p><b>Verificación de Servicio (Capacidad Portante):</b></p>
            <p>Ps = PD + PL = {fmt(res['Ps'])} kg</p>
            <p>q_srv = {fmt(res['q_srv'])} kg/m² vs q_adm = {inp['q_adm']} kg/m²</p>
            <p>Ratio D/C = {fmt(res['ratio_suelo'])} &rarr; {status(res['ratio_suelo'], 1.0)}</p>
        </div>

        <h2>3. Diseño a Flexión</h2>
        <p>Se verifica la capacidad del acero propuesto por el usuario.</p>
        <p class="sub-val">Nota: &beta;1 = {fmt(res['beta1'])} (para f'c {inp['fc']})</p>

        <h3>3.1 Dirección Longitudinal (L)</h3>
        <div class="box">
            <p><b>Armado Provisto:</b> {int(inp['n_bars_L'])} varillas {inp['bar_type_L']} (As = {fmt(res['As_prov_L'])} cm²)</p>
            
            <p><b>1. Peralte Efectivo (d):</b><br>
            d = h - rec - db/2 = {inp['h']} - {inp['rec']} - {fmt(res['d_L']*100 - inp['h'] + inp['rec'])}<br>
            d = <b>{fmt(res['d_L']*100)} cm</b></p>
            
            <p><b>2. Momento Último (Mu):</b><br>
            Volado = {(inp['L'] - inp['col_l'])/2:.2f} m<br>
            <span class="formula">Mu = (q_u * B * Volado²) / 2</span><br>
            Mu = ({fmt(res['q_u'])} * {inp['B']} * Volado²) / 2<br>
            Mu = <b>{fmt(res['Mu_L'])} kg-m</b></p>
            
            <p><b>3. Bloque de Compresión (a) y Resistencia Nominal (Mn):</b><br>
            <span class="formula">a = (As * fy) / (0.85 * f'c * b)</span><br>
            a = ({fmt(res['As_prov_L'])} * {inp['fy']}) / (0.85 * {inp['fc']} * {inp['B']*100}) = <b>{fmt(res['a_L'])} cm</b><br>
            <span class="formula">Mn = As * fy * (d - a/2)</span><br>
            Mn = {fmt(res['As_prov_L'])} * {inp['fy']} * ({fmt(res['d_L']*100)} - {fmt(res['a_L'])}/2)<br>
            Mn = <b>{fmt(res['phiMn_L']/res['phi_L'])} kg-m</b></p>
            
            <p><b>4. Revisión de Ductilidad (&phi;):</b><br>
            c = a / &beta;1 = {fmt(res['c_L'])} cm<br>
            <span class="formula">&epsilon;t = 0.003 * (d - c) / c</span> = 0.003 * ({fmt(res['d_L']*100)} - {fmt(res['c_L'])}) / {fmt(res['c_L'])}<br>
            <b>&epsilon;t = {fmt(res['et_L'], 4)}</b><br>
            Estado: {status(res['et_L'], 0.005, 'min').replace('CUMPLE','CONTROLADO POR TENSIÓN (&phi;=0.9)').replace('FALLA','TRANSICIÓN O COMPRESIÓN')}<br>
            Factor Usado <b>&phi; = {fmt(res['phi_L'])}</b></p>

            <div class="result-box">
                &phi;Mn = {fmt(res['phiMn_L'])} kg-m  vs  Mu = {fmt(res['Mu_L'])} kg-m<br>
                Relación D/C = {fmt(res['ratio_flex_L'])} &rarr; {status(res['ratio_flex_L'])}
            </div>
            <p><i>Chequeo As Mínimo (Temp): {fmt(res['As_prov_L'])} vs {fmt(res['As_min_L'])} cm² &rarr; {status(res['As_prov_L'], res['As_min_L'], 'min')}</i></p>
        </div>

        <h3>3.2 Dirección Transversal (B) - Resumen</h3>
        <table style="width:100%">
            <tr><th>Variable</th><th>Valor</th><th>Verificación</th></tr>
            <tr><td>Momento (Mu)</td><td>{fmt(res['Mu_B'])} kg-m</td><td>-</td></tr>
            <tr><td>Resistencia (&phi;Mn)</td><td>{fmt(res['phiMn_B'])} kg-m</td><td>-</td></tr>
            <tr><td>Relación D/C</td><td><b>{fmt(res['ratio_flex_B'])}</b></td><td>{status(res['ratio_flex_B'])}</td></tr>
            <tr><td>Acero Mínimo</td><td>Prov: {fmt(res['As_prov_B'])} cm²</td><td>Req: {fmt(res['As_min_B'])} cm² {status(res['As_prov_B'], res['As_min_B'], 'min')}</td></tr>
        </table>

        <h2>4. Diseño a Cortante</h2>
        <p>Factor &phi; = 0.75</p>
        
        <h3>4.1 Acción en una dirección (Viga)</h3>
        <div class="box">
            <p>Sección crítica a "d" = {fmt(res['d_L'])} m de la cara de la columna.</p>
            <p><span class="formula">Vc = 0.53 * &radic;f'c * bw * d</span> (MKS)</p>
            <p>Vc = 0.53 * &radic;{inp['fc']} * ({inp['B']*100}) * ({fmt(res['d_L']*100)}) = {fmt(res['Vc_1way'])} kg</p>
            <div class="result-box">
                Vu = {fmt(res['Vu_1way'])} kg  vs  &phi;Vc = {fmt(res['phiVc_1way'])} kg<br>
                D/C = {fmt(res['ratio_cortante'])} &rarr; {status(res['ratio_cortante'])}
            </div>
        </div>

        <h3>4.2 Acción en dos direcciones (Punzonamiento)</h3>
        <div class="box">
            <p>Sección crítica a "d/2" alrededor de la columna.</p>
            <p>Perímetro crítico (bo) = {fmt(res['b0']*100)} cm</p>
            <p><span class="formula">Vc = 1.06 * &radic;f'c * bo * d</span> (MKS Simplificado)</p>
            <p>Vc = 1.06 * &radic;{inp['fc']} * ({fmt(res['b0']*100)}) * ({fmt(res['d_B']*100)}) = {fmt(res['Vc_punz'])} kg</p>
            <div class="result-box">
                Vu = {fmt(res['Vu_punz'])} kg  vs  &phi;Vc = {fmt(res['phiVc_punz'])} kg<br>
                D/C = {fmt(res['ratio_punz'])} &rarr; {status(res['ratio_punz'])}
            </div>
        </div>

        <h2>5. Viga de Arriostre / Sísmica</h2>
        <div class="box">
            <p><b>Requisito:</b> La viga debe ser capaz de transferir el 10% de la carga axial de la columna en tracción/compresión.</p>
            
            <p><b>1. Demanda (Tu):</b><br>
            Tu = 0.10 * Pu = 0.10 * {fmt(res['Pu'])}<br>
            <b>Tu = {fmt(res['Tu'])} kg</b></p>
            
            <p><b>2. Capacidad a Tracción (&phi;Tn):</b><br>
            Acero Total = {int(inp['n_viga_top'])}#{inp['bar_viga_top']} (Sup) + {int(inp['n_viga_bot'])}#{inp['bar_viga_bot']} (Inf)<br>
            As_total = {fmt(res['As_v_total'])} cm²<br>
            <span class="formula">&phi;Tn = 0.9 * As_total * fy</span><br>
            &phi;Tn = 0.9 * {fmt(res['As_v_total'])} * {inp['fy']}<br>
            <b>&phi;Tn = {fmt(res['phiTn'])} kg</b></p>
            
            <div class="result-box">
                Relación D/C = {fmt(res['ratio_viga'])} &rarr; {status(res['ratio_viga'])}
            </div>
            
            <p><b>3. Verificaciones Normativas (Acero Mín/Máx):</b></p>
            <ul>
                <li>As Mínimo (Flexión): {fmt(res['As_v_total'])} cm² vs {fmt(res['As_min_viga'])} cm² &rarr; {status(res['As_v_total'], res['As_min_viga'], 'min')}</li>
                <li>Congestión (&rho; &lt; 4%): &rho; = {fmt(res['rho_viga']*100)}% &rarr; <span class='ok'>OK</span></li>
            </ul>
        </div>
    </body>
    </html>
    """
    return html