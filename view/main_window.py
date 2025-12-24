from PyQt5.QtPrintSupport import QPrinter
from PyQt5.QtWidgets import (QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, 
                             QFormLayout, QLabel, QLineEdit, QPushButton, 
                             QTabWidget, QTextEdit, QScrollArea, QGroupBox, 
                             QComboBox, QGridLayout, QFileDialog, QMessageBox) # Añadido QFileDialog y QMessageBox
from PyQt5.QtGui import QTextDocument # Añadido
from PyQt5.QtCore import Qt
from .plots import Canvas

class MainWindow(QMainWindow):
    def __init__(self, controller):
        super().__init__()
        self.controller = controller
        self.setWindowTitle("Revisión Estructural: Zapatas y Vigas de Arriostre")
        self.setGeometry(100, 100, 1300, 850)
        self.inputs = {}
        self.init_ui()

    def init_ui(self):
        main_widget = QWidget()
        self.setCentralWidget(main_widget)
        main_layout = QHBoxLayout(main_widget)

        # --- SCROLL AREA IZQUIERDA ---
        input_scroll = QScrollArea()
        input_container = QWidget()
        main_form = QVBoxLayout()
        
        # 1. Zapata Geometría
        g_geo = QGroupBox("Zapata: Geometría y Materiales")
        f_geo = QFormLayout()
        self.add_input(f_geo, "B (Ancho) [m]", "2.6")
        self.add_input(f_geo, "L (Largo) [m]", "2.6")
        self.add_input(f_geo, "h (Espesor) [cm]", "35")
        self.add_input(f_geo, "Df (Desplante) [m]", "1.5")
        self.add_input(f_geo, "rec (Recubrimiento) [cm]", "7.5")
        self.add_input(f_geo, "f'c [kg/cm2]", "280")
        self.add_input(f_geo, "fy [kg/cm2]", "4200")
        self.add_input(f_geo, "q_adm [kg/m2]", "10000")
        self.add_input(f_geo, "Columna B [m]", "0.25")
        self.add_input(f_geo, "Columna L [m]", "0.25")
        g_geo.setLayout(f_geo)
        main_form.addWidget(g_geo)

        # 2. Zapata Refuerzo
        g_ref = QGroupBox("Zapata: Refuerzo")
        f_ref = QGridLayout()
        
        self.combo_bar_L = self.create_combo("#6")
        self.qty_bar_L = QLineEdit("12")
        f_ref.addWidget(QLabel("Dir L (Largo):"), 0, 0)
        f_ref.addWidget(self.qty_bar_L, 0, 1)
        f_ref.addWidget(QLabel("barras"), 0, 2)
        f_ref.addWidget(self.combo_bar_L, 0, 3)

        self.combo_bar_B = self.create_combo("#6")
        self.qty_bar_B = QLineEdit("12")
        f_ref.addWidget(QLabel("Dir B (Ancho):"), 1, 0)
        f_ref.addWidget(self.qty_bar_B, 1, 1)
        f_ref.addWidget(QLabel("barras"), 1, 2)
        f_ref.addWidget(self.combo_bar_B, 1, 3)
        g_ref.setLayout(f_ref)
        main_form.addWidget(g_ref)

        # 3. Viga de Arriostre (NUEVO)
        g_viga = QGroupBox("Viga Sísmica / Arriostre")
        f_viga = QFormLayout()
        
        # Dimensiones
        hbox_dim = QHBoxLayout()
        self.v_b = QLineEdit("30")
        self.v_h = QLineEdit("40")
        hbox_dim.addWidget(QLabel("b [cm]:"))
        hbox_dim.addWidget(self.v_b)
        hbox_dim.addWidget(QLabel("h [cm]:"))
        hbox_dim.addWidget(self.v_h)
        f_viga.addRow(hbox_dim)
        
        # Armado
        grid_v = QGridLayout()
        
        self.combo_v_top = self.create_combo("#5")
        self.qty_v_top = QLineEdit("3")
        grid_v.addWidget(QLabel("Acero Sup:"), 0, 0)
        grid_v.addWidget(self.qty_v_top, 0, 1)
        grid_v.addWidget(self.combo_v_top, 0, 2)
        
        self.combo_v_bot = self.create_combo("#5")
        self.qty_v_bot = QLineEdit("3")
        grid_v.addWidget(QLabel("Acero Inf:"), 1, 0)
        grid_v.addWidget(self.qty_v_bot, 1, 1)
        grid_v.addWidget(self.combo_v_bot, 1, 2)
        
        f_viga.addRow(grid_v)
        g_viga.setLayout(f_viga)
        main_form.addWidget(g_viga)

        # 4. Cargas
        g_load = QGroupBox("Cargas Axiales")
        f_load = QFormLayout()
        self.add_input(f_load, "PD (Muerta) [kg]", "44133")
        self.add_input(f_load, "PL (Viva) [kg]", "16279")
        g_load.setLayout(f_load)
        main_form.addWidget(g_load)

        # Boton
        btn = QPushButton("CALCULAR REVISIÓN")
        btn.setStyleSheet("background-color: #007bff; color: white; font-weight: bold; padding: 10px;")
        btn.clicked.connect(self.on_calculate)
        main_form.addWidget(btn)

        btn_pdf = QPushButton("EXPORTAR REPORTE PDF")
        btn_pdf.setStyleSheet("background-color: #dc3545; color: white; font-weight: bold; padding: 10px; margin-top: 5px;")
        btn_pdf.clicked.connect(self.on_export_pdf)
        main_form.addWidget(btn_pdf)

        input_container.setLayout(main_form)
        input_scroll.setWidget(input_container)
        input_scroll.setWidgetResizable(True)
        input_scroll.setMaximumWidth(400)

        # --- TABS DERECHA ---
        self.tabs = QTabWidget()
        self.canvas = Canvas(self, width=8, height=6)
        self.result_text = QTextEdit()
        self.result_text.setReadOnly(True)
        self.html_view = QTextEdit()
        
        self.tabs.addTab(self.canvas, "Gráficos Detallados")
        self.tabs.addTab(self.result_text, "Resumen Rápido")
        self.tabs.addTab(self.html_view, "Memoria de Cálculo (HTML)")

        main_layout.addWidget(input_scroll)
        main_layout.addWidget(self.tabs)

    def create_combo(self, default):
        c = QComboBox()
        c.addItems(["#3", "#4", "#5", "#6", "#7", "#8", "#10"])
        c.setCurrentText(default)
        return c

    def add_input(self, layout, label, default):
        line = QLineEdit(default)
        self.inputs[label] = line
        layout.addRow(label, line)

    def on_calculate(self):
        data = {}
        try:
            # Parsear inputs generales
            for label, field in self.inputs.items():
                first = label.split(" ")[0]
                if first == "B": key = "B"
                elif first == "L": key = "L"
                elif first == "Df": key = "Df"
                elif "f'c" in label: key = "fc"
                elif "q_adm" in label: key = "q_adm"
                elif "Columna B" in label: key = "col_b"
                elif "Columna L" in label: key = "col_l"
                elif "PD" in label: key = "PD"
                elif "PL" in label: key = "PL"
                else: key = first.lower()
                data[key] = float(field.text())

            # Zapata Ref
            data['bar_type_L'] = self.combo_bar_L.currentText()
            data['n_bars_L'] = float(self.qty_bar_L.text())
            data['bar_type_B'] = self.combo_bar_B.currentText()
            data['n_bars_B'] = float(self.qty_bar_B.text())

            # Viga Data
            data['b_viga'] = float(self.v_b.text())
            data['h_viga'] = float(self.v_h.text())
            data['bar_viga_top'] = self.combo_v_top.currentText()
            data['n_viga_top'] = float(self.qty_v_top.text())
            data['bar_viga_bot'] = self.combo_v_bot.currentText()
            data['n_viga_bot'] = float(self.qty_v_bot.text())

            self.controller.handle_calculate(data)
        except Exception as e:
            self.result_text.setText(f"Error: {str(e)}")

    def update_view(self, results, report_html):
        # 1. Generar Resumen Rápido (Texto plano)
        r = results # Alias corto
        
        # Helpers para status texto
        def st(ratio): return "OK" if ratio <= 1.0 else "FALLA"
        
        summary_text = f"""
        RESUMEN EJECUTIVO DE CÁLCULO
        ========================================
        
        1. ESTADO DE CARGAS
           Pu (Diseño):   {r['Pu']:.2f} kg
           q_u (Suelo):   {r['q_u']:.2f} kg/m2
           Cap. Portante: D/C = {r['ratio_suelo']:.2f} [{st(r['ratio_suelo'])}]
           
        2. EFICIENCIA ESTRUCTURAL (D/C)
           Cortante Viga:      {r['ratio_cortante']:.2f} [{st(r['ratio_cortante'])}]
           Cortante Punz.:     {r['ratio_punz']:.2f}     [{st(r['ratio_punz'])}]
           Flexión Eje Largo:  {r['ratio_flex_L']:.2f}   [{st(r['ratio_flex_L'])}]
           Flexión Eje Corto:  {r['ratio_flex_B']:.2f}   [{st(r['ratio_flex_B'])}]
           Viga Arriostre:     {r['ratio_viga']:.2f}     [{st(r['ratio_viga'])}]
           
        3. ARMADO VALIDADO
           Zapata Dir L: {int(r['inputs']['n_bars_L'])} varillas {r['inputs']['bar_type_L']}
           Zapata Dir B: {int(r['inputs']['n_bars_B'])} varillas {r['inputs']['bar_type_B']}
           Viga: {int(r['inputs']['n_viga_top'])}{r['inputs']['bar_viga_top']} (Sup) + {int(r['inputs']['n_viga_bot'])}{r['inputs']['bar_viga_bot']} (Inf)
           
        ========================================
        Nota: Para ver ecuaciones, sustitución de valores y 
        pasos intermedios, revise la pestaña "Memoria de Cálculo".
        """
        
        # Asignar a las pestañas correspondientes
        self.result_text.setText(summary_text)  # Pestaña Resumen
        self.html_view.setHtml(report_html)     # Pestaña Detallada
        
        # Actualizar gráficos
        self.canvas.plot_zapata(results)


    def on_export_pdf(self):
        # 1. Verificar si hay datos
        html_content = self.html_view.toHtml()
        if not html_content or len(html_content) < 100:
            QMessageBox.warning(self, "Alerta", "Primero debe realizar un cálculo para exportar.")
            return

        # 2. Obtener imagen de los gráficos en base64
        try:
            img_data = self.canvas.get_plot_as_base64()
        except Exception as e:
            QMessageBox.critical(self, "Error", f"No se pudo capturar el gráfico: {e}")
            return

        # 3. Combinar HTML + Imagen
        # Agregamos un salto de página CSS y la imagen
        html_with_plot = html_content + f"""
        <br><hr>
        <div style="page-break-before: always; text-align: center;">
            <h2>Gráficos Generados</h2>
            <img src="data:image/png;base64,{img_data}" width="600">
        </div>
        """

        # 4. Diálogo para guardar archivo
        filename, _ = QFileDialog.getSaveFileName(self, "Guardar PDF", "Memoria_Calculo.pdf", "PDF Files (*.pdf)")
        
        if filename:
            if not filename.endswith(".pdf"):
                filename += ".pdf"
                
            # 5. Configurar Impresora PDF
            printer = QPrinter(QPrinter.HighResolution)
            printer.setOutputFormat(QPrinter.PdfFormat)
            printer.setOutputFileName(filename)
            printer.setPageSize(QPrinter.A4)
            # Margenes (izq, top, der, bot, unidades)
            printer.setPageMargins(10, 10, 10, 10, QPrinter.Millimeter) 

            # 6. Renderizar HTML en un documento temporal y imprimir
            doc = QTextDocument()
            doc.setHtml(html_with_plot)
            try:
                doc.print_(printer)
                QMessageBox.information(self, "Éxito", f"Reporte guardado correctamente en:\n{filename}")
            except Exception as e:
                QMessageBox.critical(self, "Error", f"Error al generar el PDF: {e}")