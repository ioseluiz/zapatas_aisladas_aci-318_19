from model.calculations import ZapataCalculator
from utils.report_generator import generate_html

class AppController:
    def __init__(self):
        self.model = ZapataCalculator()
        self.view = None # Se asigna al crear la ventana

    def set_view(self, view):
        self.view = view

    def handle_calculate(self, inputs):
        # 1. Llamar al modelo
        results = self.model.calcular(inputs)
        
        # 2. Generar Reporte
        report = generate_html(results)
        
        # 3. Actualizar Vista
        self.view.update_view(results, report)