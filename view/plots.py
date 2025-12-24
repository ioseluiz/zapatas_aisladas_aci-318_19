from matplotlib.backends.backend_qt5agg import FigureCanvasQTAgg as FigureCanvas
from matplotlib.figure import Figure
import matplotlib.patches as patches
import matplotlib.pyplot as plt

import io
import base64

class Canvas(FigureCanvas):
    def __init__(self, parent=None, width=5, height=4, dpi=100):
        # constrained_layout ayuda a que los textos no se salgan
        self.fig = Figure(figsize=(width, height), dpi=dpi, constrained_layout=True)
        super().__init__(self.fig)
        self.setParent(parent)

    def plot_zapata(self, data):
        self.fig.clear()
        
        # --- DATOS ---
        inp = data['inputs']
        B = inp['B']
        L = inp['L']
        c1 = inp['col_b']
        c2 = inp['col_l']
        h_m = inp['h'] / 100.0
        Df = inp.get('Df', 1.5)
        
        n_L = int(inp['n_bars_L'])
        n_B = int(inp['n_bars_B'])
        
        # ==========================================
        # SUBPLOT 1: VISTA EN PLANTA
        # ==========================================
        ax1 = self.fig.add_subplot(131)
        
        # Zapata
        rect = patches.Rectangle((0, 0), B, L, linewidth=2, edgecolor='black', facecolor='#f0f0f0')
        ax1.add_patch(rect)
        
        # Columna
        col_x = (B - c1) / 2
        col_y = (L - c2) / 2
        col = patches.Rectangle((col_x, col_y), c1, c2, linewidth=1.5, edgecolor='black', facecolor='#a0a0a0', hatch='///')
        ax1.add_patch(col)
        
        # Aceros
        rec = inp['rec'] / 100.0
        # Dir L (Azul - Verticales)
        if n_L > 0:
            step_L = (B - 2*rec) / (n_L + 1)
            for i in range(1, n_L + 1):
                x_pos = rec + i * step_L
                ax1.plot([x_pos, x_pos], [rec, L - rec], color='blue', lw=1.5, alpha=0.7)
            ax1.text(B/2, 0.5*rec, f"{n_L} varillas Dir L", color='blue', ha='center', fontsize=7)

        # Dir B (Rojo - Horizontales)
        if n_B > 0:
            step_B = (L - 2*rec) / (n_B + 1)
            for i in range(1, n_B + 1):
                y_pos = rec + i * step_B
                ax1.plot([rec, B - rec], [y_pos, y_pos], color='red', lw=1.5, alpha=0.7)
            ax1.text(0.5*rec, L/2, f"{n_B} varillas Dir B", color='red', va='center', rotation=90, fontsize=7)

        ax1.set_xlim(-0.1 * B, 1.1 * B)
        ax1.set_ylim(-0.1 * L, 1.1 * L)
        ax1.set_aspect('equal')
        ax1.set_title("Planta")
        ax1.axis('off')

        # ==========================================
        # SUBPLOT 2: ELEVACIÓN (PERFIL)
        # ==========================================
        ax2 = self.fig.add_subplot(132)
        
        # 1. Zapata
        rect_elev = patches.Rectangle((0, 0), B, h_m, linewidth=2, edgecolor='black', facecolor='#e0e0e0')
        ax2.add_patch(rect_elev)
        
        # 2. Columna
        h_col_total = (Df - h_m) + 0.5 
        rect_col = patches.Rectangle((col_x, h_m), c1, h_col_total, linewidth=1.5, edgecolor='black', facecolor='white')
        ax2.add_patch(rect_col)
        
        # 3. Nivel de Terreno Natural (N.T.N) - Línea Marrón
        ax2.plot([-0.2*B, 1.2*B], [Df, Df], color='#8B4513', linewidth=2, linestyle='--')
        ax2.text(-0.2*B, Df, "N.T.N (0.00)", color='#8B4513', va='bottom', fontsize=8, fontweight='bold')
        
        # 4. Relleno de Suelo
        soil_left = patches.Rectangle((0, h_m), col_x, Df - h_m, linewidth=0, facecolor='#f4a460', alpha=0.3, hatch='...')
        ax2.add_patch(soil_left)
        soil_right = patches.Rectangle((col_x + c1, h_m), (B - (col_x + c1)), Df - h_m, linewidth=0, facecolor='#f4a460', alpha=0.3, hatch='...')
        ax2.add_patch(soil_right)

        # ----------------------------------------------------
        # 5. COTA DE DESPLANTE (Df) MEJORADA
        # ----------------------------------------------------
        # Posición X para la línea de cota (alejada a la derecha)
        x_dim = B * 1.35 
        
        # Líneas de proyección (Extension lines)
        # Desde el N.T.N hacia la derecha
        ax2.plot([B, x_dim], [Df, Df], color='black', linestyle='--', linewidth=0.5)
        # Desde el fondo hacia la derecha
        ax2.plot([B, x_dim], [0, 0], color='black', linestyle='--', linewidth=0.5)
        
        # Flecha de cota (doble punta)
        ax2.annotate("", xy=(x_dim, Df), xytext=(x_dim, 0),
                     arrowprops=dict(arrowstyle='<|-|>', color='black', lw=1.0))
        
        # Texto de la cota (a la derecha de la flecha)
        ax2.text(x_dim + B*0.05, Df/2, f"Df = {Df} m", 
                 rotation=90, va='center', ha='left', fontsize=9, fontweight='bold')
        
        # Cota de h (Espesor zapata) - Al lado izquierdo para equilibrar
        ax2.annotate("", xy=(-0.15*B, h_m), xytext=(-0.15*B, 0),
                     arrowprops=dict(arrowstyle='<|-|>', color='black', lw=0.8))
        ax2.text(-0.18*B, h_m/2, f"h={inp['h']}cm", rotation=90, va='center', ha='right', fontsize=8)
        # ----------------------------------------------------

        # Carga Pu
        ax2.arrow(B/2, h_m + h_col_total + 0.2, 0, -0.4, head_width=B*0.05, head_length=0.1, fc='red', ec='red')
        ax2.text(B/2, h_m + h_col_total + 0.3, f"Pu={data['Pu']/1000:.1f} ton", color='red', ha='center')

        # Presión Suelo
        color_suelo = 'green' if data['ratio_suelo'] <= 1.0 else 'red'
        ax2.text(B/2, -0.4, f"q_u={data['q_u']/1000:.1f} t/m²", color=color_suelo, ha='center', fontsize=8)
        
        # Ajustar límites para que quepa la nueva cota a la derecha
        ax2.set_xlim(-0.4 * B, 1.6 * B) 
        ax2.set_ylim(-0.8, Df + 1.0)
        ax2.set_aspect('equal')
        ax2.set_title("Elevación")
        ax2.axis('off')

        # ==========================================
        # SUBPLOT 3: VIGA SÍSMICA (REAL)
        # ==========================================
        ax3 = self.fig.add_subplot(133)
        
        # Datos Viga
        bv = inp.get('b_viga', 30) # cm
        hv = inp.get('h_viga', 40) # cm
        rec_v = 4.0 # cm
        
        # Dibujar Sección
        # Escala visual simple 1:1 en unidades arbitrarias (usaremos cm directo)
        viga = patches.Rectangle((0, 0), bv, hv, linewidth=2, edgecolor='black', facecolor='#fff')
        ax3.add_patch(viga)
        
        # Estribo
        estribo = patches.Rectangle((rec_v, rec_v), bv - 2*rec_v, hv - 2*rec_v, 
                                    linewidth=1.5, edgecolor='green', fill=False, linestyle='-')
        ax3.add_patch(estribo)
        
        # Dibujar Barras
        # Barras Superiores
        n_top = int(inp.get('n_viga_top', 2))
        if n_top > 0:
            # Distribuir en el ancho disponible arriba
            y_top = hv - rec_v - 1.0 # bajamos un poco del estribo
            space_top = (bv - 2*rec_v) / (n_top + 1) if n_top > 1 else (bv)/2
            start_x = rec_v
            
            if n_top == 1:
                ax3.add_patch(patches.Circle((bv/2, y_top), 1.2, color='blue'))
            else:
                gap = (bv - 2*rec_v - 2) / (n_top - 1)
                for i in range(n_top):
                    cx = rec_v + 1 + i * gap
                    ax3.add_patch(patches.Circle((cx, y_top), 1.2, color='blue'))

        # Barras Inferiores
        n_bot = int(inp.get('n_viga_bot', 2))
        if n_bot > 0:
            y_bot = rec_v + 1.0
            if n_bot == 1:
                ax3.add_patch(patches.Circle((bv/2, y_bot), 1.2, color='red'))
            else:
                gap = (bv - 2*rec_v - 2) / (n_bot - 1)
                for i in range(n_bot):
                    cx = rec_v + 1 + i * gap
                    ax3.add_patch(patches.Circle((cx, y_bot), 1.2, color='red'))

        # Etiquetas
        ax3.text(bv/2, hv + 2, f"Viga {bv}x{hv} cm", ha='center', fontweight='bold')
        ax3.text(bv/2, -5, f"Sup: {int(inp['n_viga_top'])}{inp['bar_viga_top']}\nInf: {int(inp['n_viga_bot'])}{inp['bar_viga_bot']}", 
                 ha='center', va='top', fontsize=9, bbox=dict(boxstyle="round", fc="#eee"))
        
        # Estado D/C
        color_viga = 'green' if data['ratio_viga'] <= 1.0 else 'red'
        ax3.text(bv/2, hv/2, f"D/C = {data['ratio_viga']:.2f}", color=color_viga, ha='center', fontweight='bold', fontsize=10)

        ax3.set_xlim(-5, bv + 5)
        ax3.set_ylim(-15, hv + 10)
        ax3.set_aspect('equal')
        ax3.axis('off')

        self.draw()

    def get_plot_as_base64(self):
        """Captura la figura actual y la devuelve como string Base64 para HTML."""
        buf = io.BytesIO()
        # Guardamos la figura en el buffer de memoria como PNG
        self.fig.savefig(buf, format='png', bbox_inches='tight', dpi=150)
        buf.seek(0)
        # Convertimos a base64
        img_base64 = base64.b64encode(buf.getvalue()).decode('utf-8')
        buf.close()
        return img_base64