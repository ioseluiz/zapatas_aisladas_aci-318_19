import math

class ZapataCalculator:
    def __init__(self):
        # Base de datos de barras
        self.BARS_DB = {
            "#3": {'area': 0.71, 'diam': 0.95},
            "#4": {'area': 1.27, 'diam': 1.27},
            "#5": {'area': 1.98, 'diam': 1.59},
            "#6": {'area': 2.85, 'diam': 1.91},
            "#7": {'area': 3.88, 'diam': 2.22},
            "#8": {'area': 5.07, 'diam': 2.54},
            "#10": {'area': 8.17, 'diam': 3.23}
        }

    def get_bar_area(self, type_str):
        return self.BARS_DB.get(type_str, {'area':0})['area']

    def get_bar_diam(self, type_str):
        return self.BARS_DB.get(type_str, {'diam':0})['diam'] / 100.0

    def calcular(self, inputs):
        # 1. Inputs y Materiales
        B, L = inputs['B'], inputs['L']
        h, rec = inputs['h'] / 100.0, inputs['rec'] / 100.0
        fc, fy = inputs['fc'], inputs['fy']
        q_adm = inputs['q_adm']
        col_b, col_l = inputs['col_b'], inputs['col_l']
        PD, PL = inputs['PD'], inputs['PL']

        # 2. Cargas
        Pu = 1.2 * PD + 1.6 * PL
        Ps = PD + PL
        q_u = Pu / (B * L)
        q_srv = Ps / (B * L)
        ratio_suelo = q_srv / q_adm if q_adm > 0 else 99

        # 3. Geometría Acero
        bar_L, n_L = inputs['bar_type_L'], inputs['n_bars_L']
        bar_B, n_B = inputs['bar_type_B'], inputs['n_bars_B']
        
        As_prov_L = n_L * self.get_bar_area(bar_L)
        As_prov_B = n_B * self.get_bar_area(bar_B)
        
        db_L = self.get_bar_diam(bar_L)
        db_B = self.get_bar_diam(bar_B)
        
        # d efectivos
        d_L = h - rec - (db_L / 2) 
        d_B = h - rec - db_L - (db_B / 2)

        # 4. Flexión Detallada
        beta1 = 0.85 if fc <= 280 else max(0.65, 0.85 - 0.05 * (fc - 280) / 70)
        
        # Acero Mínimo (Temperatura)
        As_min_L_req = 0.0018 * (B * 100) * (h * 100)
        As_min_B_req = 0.0018 * (L * 100) * (h * 100)

        def calc_flex(Mu, As, d, b_width):
            if As == 0: return 0, 0, 0, 0, 0, 99
            
            # Bloque de compresion 'a'
            a = (As * fy) / (0.85 * fc * b_width) # cm
            
            # Momento Nominal Mn
            Mn = As * fy * ((d * 100) - (a / 2)) / 100 # kg-m
            
            # Deformación unitaria (Ductilidad)
            c = a / beta1
            dt = d * 100
            # Evitar div por cero si c es muy pequeño
            if c <= 0: c = 0.001 
            epsilon_t = 0.003 * ((dt - c) / c)
            
            # Factor Phi
            if epsilon_t >= 0.005: phi = 0.9
            elif epsilon_t <= 0.002: phi = 0.65
            else: phi = 0.65 + 0.25 * (epsilon_t - 0.002) / 0.003
            
            phiMn = phi * Mn
            ratio = Mu / phiMn if phiMn > 0 else 99
            return phiMn, a, c, epsilon_t, phi, ratio

        # Dir L
        L_volado = (L - col_l) / 2
        Mu_L = (q_u * B * (L_volado**2)) / 2
        phiMn_L, a_L, c_L, et_L, phi_L, ratio_flex_L = calc_flex(Mu_L, As_prov_L, d_L, B*100)
        
        # Dir B
        B_volado = (B - col_b) / 2
        Mu_B = (q_u * L * (B_volado**2)) / 2
        phiMn_B, a_B, c_B, et_B, phi_B, ratio_flex_B = calc_flex(Mu_B, As_prov_B, d_B, L*100)

        # 5. Cortantes Detallados
        # Unidireccional
        phi_v = 0.75
        Vu_1way = q_u * B * (L_volado - d_L)
        Vc_1way = 0.53 * math.sqrt(fc) * (B * 100) * (d_L * 100)
        phiVc_1way = phi_v * Vc_1way
        ratio_cortante = Vu_1way / phiVc_1way if phiVc_1way > 0 else 99
        
        # Punzonamiento
        d_avg = (d_L + d_B) / 2
        b0 = 2*(col_b + d_avg) + 2*(col_l + d_avg)
        
        # Area punzonamiento
        # correccion: Area crítica es col + d
        b_crit = col_b + d_avg
        l_crit = col_l + d_avg
        Area_punz_crit = b_crit * l_crit
        Vu_punz = Pu - (q_u * Area_punz_crit)
        
        Vc_punz = 1.06 * math.sqrt(fc) * (b0*100) * (d_avg*100)
        phiVc_punz = phi_v * Vc_punz
        ratio_punz = Vu_punz / phiVc_punz if phiVc_punz > 0 else 99

        # 6. Viga
        b_v = inputs.get('b_viga', 30)
        h_v = inputs.get('h_viga', 40)
        
        As_v_top = inputs.get('n_viga_top', 0) * self.get_bar_area(inputs.get('bar_viga_top', '#4'))
        As_v_bot = inputs.get('n_viga_bot', 0) * self.get_bar_area(inputs.get('bar_viga_bot', '#4'))
        As_v_total = As_v_top + As_v_bot
        
        Tu = 0.10 * Pu
        phiTn = 0.9 * As_v_total * fy
        
        # --- CORRECCIÓN CLAVE: CALCULAR EL RATIO AQUÍ ---
        ratio_viga = Tu / phiTn if phiTn > 0 else 99
        
        # Acero Min Viga
        d_v = h_v - 5 
        vmin1 = (0.8 * math.sqrt(fc) / fy) * b_v * d_v
        vmin2 = (14 / fy) * b_v * d_v
        As_min_viga = max(vmin1, vmin2)
        rho_viga = As_v_total / (b_v*h_v)

        return {
            'inputs': inputs,
            'Pu': Pu, 'Ps': Ps, 'q_u': q_u, 'q_srv': q_srv, 'ratio_suelo': ratio_suelo,
            'd_L': d_L, 'd_B': d_B, 'beta1': beta1,
            # Flexion L
            'Mu_L': Mu_L, 'phiMn_L': phiMn_L, 'As_prov_L': As_prov_L, 
            'a_L': a_L, 'c_L': c_L, 'et_L': et_L, 'phi_L': phi_L, 'As_min_L': As_min_L_req,
            'ratio_flex_L': ratio_flex_L,
            # Flexion B
            'Mu_B': Mu_B, 'phiMn_B': phiMn_B, 'As_prov_B': As_prov_B,
            'a_B': a_B, 'c_B': c_B, 'et_B': et_B, 'phi_B': phi_B, 'As_min_B': As_min_B_req,
            'ratio_flex_B': ratio_flex_B,
            # Cortante
            'Vu_1way': Vu_1way, 'Vc_1way': Vc_1way, 'phiVc_1way': phiVc_1way, 'ratio_cortante': ratio_cortante,
            'Vu_punz': Vu_punz, 'Vc_punz': Vc_punz, 'phiVc_punz': phiVc_punz, 'b0': b0, 'ratio_punz': ratio_punz,
            # Viga
            'Tu': Tu, 'phiTn': phiTn, 'As_v_total': As_v_total, 
            'As_min_viga': As_min_viga, 'rho_viga': rho_viga, 'ratio_viga': ratio_viga
        }