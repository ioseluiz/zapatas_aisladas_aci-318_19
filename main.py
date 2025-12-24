import sys
from PyQt5.QtWidgets import QApplication
from controller.app_controller import AppController
from view.main_window import MainWindow

def main():
    app = QApplication(sys.argv)
    
    # Instanciar MVC
    controller = AppController()
    view = MainWindow(controller)
    controller.set_view(view)
    
    view.show()
    sys.exit(app.exec_())

if __name__ == "__main__":
    main()