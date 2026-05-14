# Instalar
# pip install pyqt5 psutil matplotlib pandas openpyxl
# =========================================================

import sys
import psutil
import time
import pandas as pd

from PyQt5.QtWidgets import *
from PyQt5.QtCore import *
from PyQt5.QtGui import *

from matplotlib.backends.backend_qt5agg import FigureCanvasQTAgg as FigureCanvas
from matplotlib.figure import Figure


class LiveGraph(FigureCanvas):

    def __init__(self, title, color):

        self.fig = Figure(figsize=(5, 3), facecolor="#111827")
        self.ax = self.fig.add_subplot(111)

        super().__init__(self.fig)

        self.title = title
        self.color = color
        self.data = []

        self.ax.set_facecolor("#111827")

        self.ax.tick_params(colors="white")

        for spine in self.ax.spines.values():
            spine.set_color("#374151")

    def update_chart(self, value):

        self.data.append(value)

        if len(self.data) > 20:
            self.data.pop(0)

        self.ax.clear()

        self.ax.plot(
            self.data,
            color=self.color,
            linewidth=3
        )

        self.ax.fill_between(
            range(len(self.data)),
            self.data,
            color=self.color,
            alpha=0.2
        )

        self.ax.set_title(
            self.title,
            color="white",
            fontsize=12
        )

        self.ax.set_facecolor("#111827")

        self.ax.tick_params(colors="white")

        for spine in self.ax.spines.values():
            spine.set_color("#374151")

        self.draw()


class StatCard(QFrame):

    def __init__(self, title, color):

        super().__init__()

        self.setStyleSheet(f"""
            QFrame {{
                background-color: #111827;
                border-radius: 20px;
                border: 1px solid #1F2937;
            }}
        """)

        layout = QVBoxLayout()

        self.title = QLabel(title)
        self.title.setStyleSheet("""
            color: #9CA3AF;
            font-size: 14px;
        """)

        self.value = QLabel("0")
        self.value.setStyleSheet(f"""
            color: {color};
            font-size: 32px;
            font-weight: bold;
        """)

        layout.addWidget(self.title)
        layout.addWidget(self.value)

        self.setLayout(layout)


# MAIN WINDOW

class Dashboard(QMainWindow):

    def __init__(self):

        super().__init__()

        self.setWindowTitle("Monitor de Procesos")
        self.resize(1600, 900)


        self.setStyleSheet("""

            QMainWindow {
                background-color: #0B1120;
            }

            QLabel {
                color: white;
                font-family: Segoe UI;
            }

            QPushButton {

                background-color: #7C3AED;
                color: white;
                border-radius: 12px;
                padding: 10px;
                font-size: 14px;
                font-weight: bold;
            }

            QPushButton:hover {
                background-color: #8B5CF6;
            }

            QLineEdit {

                background-color: #111827;
                border: 1px solid #374151;
                border-radius: 10px;
                padding: 10px;
                color: white;
                font-size: 14px;
            }

            QTableWidget {

                background-color: #111827;
                border-radius: 15px;
                color: white;
                gridline-color: #1F2937;
                font-size: 13px;
            }

            QHeaderView::section {

                background-color: #1E293B;
                color: white;
                padding: 10px;
                border: none;
                font-weight: bold;
            }

        """)


        central = QWidget()
        self.setCentralWidget(central)

        main_layout = QVBoxLayout()



        title = QLabel("Dashboard")
        title.setStyleSheet("""
            font-size: 34px;
            font-weight: bold;
            color: white;
        """)

        main_layout.addWidget(title)

        # =========================================================
        # TARJETAS

        cards_layout = QHBoxLayout()

        self.cpu_card = StatCard("CPU", "#8B5CF6")
        self.ram_card = StatCard("RAM", "#3B82F6")
        self.download_card = StatCard("Download", "#06B6D4")
        self.upload_card = StatCard("Upload", "#A855F7")

        cards_layout.addWidget(self.cpu_card)
        cards_layout.addWidget(self.ram_card)
        cards_layout.addWidget(self.download_card)
        cards_layout.addWidget(self.upload_card)

        main_layout.addLayout(cards_layout)

        # =========================================================
        # GRAFICAS

        graph_layout = QHBoxLayout()

        self.cpu_graph = LiveGraph(
            "Uso CPU",
            "#8B5CF6"
        )

        self.ram_graph = LiveGraph(
            "Uso RAM",
            "#3B82F6"
        )

        self.net_graph = LiveGraph(
            "Red",
            "#06B6D4"
        )

        graph_layout.addWidget(self.cpu_graph)
        graph_layout.addWidget(self.ram_graph)
        graph_layout.addWidget(self.net_graph)

        main_layout.addLayout(graph_layout)


        self.search = QLineEdit()
        self.search.setPlaceholderText("Buscar proceso...")
        self.search.textChanged.connect(self.update_processes)

        main_layout.addWidget(self.search)


        self.table = QTableWidget()

        self.table.setColumnCount(5)

        self.table.setHorizontalHeaderLabels([
            "PID",
            "Proceso",
            "CPU %",
            "RAM %",
            "Estado"
        ])

        self.table.horizontalHeader().setSectionResizeMode(
            QHeaderView.Stretch
        )

        main_layout.addWidget(self.table)

        button_layout = QHBoxLayout()

        self.kill_btn = QPushButton("Finalizar Proceso")
        self.export_btn = QPushButton("Exportar CSV")

        self.kill_btn.clicked.connect(self.kill_process)
        self.export_btn.clicked.connect(self.export_csv)

        button_layout.addWidget(self.kill_btn)
        button_layout.addWidget(self.export_btn)

        main_layout.addLayout(button_layout)

        central.setLayout(main_layout)

        # RED

        self.last_net = psutil.net_io_counters()
        self.last_time = time.time()

        # TIMER

        self.timer = QTimer()

        self.timer.timeout.connect(
            self.refresh_dashboard
        )

        self.timer.start(2000)

        self.refresh_dashboard()

    # REFRESH

    def refresh_dashboard(self):

        self.update_cards()
        self.update_processes()
        self.update_graphs()

    # TARJETAS

    def update_cards(self):

        cpu = psutil.cpu_percent()
        ram = psutil.virtual_memory().percent

        self.cpu_card.value.setText(f"{cpu}%")
        self.ram_card.value.setText(f"{ram}%")

        # RED

        current_net = psutil.net_io_counters()
        current_time = time.time()

        elapsed = current_time - self.last_time

        down = (
            current_net.bytes_recv -
            self.last_net.bytes_recv
        ) / elapsed / 1024

        up = (
            current_net.bytes_sent -
            self.last_net.bytes_sent
        ) / elapsed / 1024

        self.download_card.value.setText(
            f"{down:.1f} KB/s"
        )

        self.upload_card.value.setText(
            f"{up:.1f} KB/s"
        )

        self.last_net = current_net
        self.last_time = current_time

    # PROCESOS

    def update_processes(self):

        search_text = self.search.text().lower()

        processes = []

        for proc in psutil.process_iter([
            'pid',
            'name',
            'cpu_percent',
            'memory_percent',
            'status'
        ]):

            try:

                name = proc.info['name']

                if search_text in name.lower():

                    processes.append([
                        proc.info['pid'],
                        name,
                        proc.info['cpu_percent'],
                        round(proc.info['memory_percent'], 2),
                        proc.info['status']
                    ])

            except:
                pass

        self.table.setRowCount(len(processes))

        for row, process in enumerate(processes):

            for col, value in enumerate(process):

                item = QTableWidgetItem(str(value))

                if col == 2:

                    cpu = float(value)

                    if cpu > 50:
                        item.setForeground(
                            QColor("#EF4444")
                        )
                    else:
                        item.setForeground(
                            QColor("#8B5CF6")
                        )

                if col == 3:

                    item.setForeground(
                        QColor("#3B82F6")
                    )

                self.table.setItem(
                    row,
                    col,
                    item
                )

    # GRAFICAS
    def update_graphs(self):

        cpu = psutil.cpu_percent()
        ram = psutil.virtual_memory().percent

        current_net = psutil.net_io_counters()

        total = (
            current_net.bytes_recv +
            current_net.bytes_sent
        ) / 1024 / 1024

        self.cpu_graph.update_chart(cpu)
        self.ram_graph.update_chart(ram)
        self.net_graph.update_chart(total)


    def kill_process(self):

        selected = self.table.selectedItems()

        if not selected:

            QMessageBox.warning(
                self,
                "Error",
                "Selecciona un proceso"
            )

            return

        pid = int(selected[0].text())

        try:

            psutil.Process(pid).terminate()

            QMessageBox.information(
                self,
                "Éxito",
                f"Proceso {pid} finalizado"
            )

            self.update_processes()

        except Exception as e:

            QMessageBox.critical(
                self,
                "Error",
                str(e)
            )

    # EXPORTAR CSV
    def export_csv(self):

        path, _ = QFileDialog.getSaveFileName(
            self,
            "Guardar CSV",
            "",
            "CSV Files (*.csv)"
        )

        if not path:
            return

        data = []

        for row in range(self.table.rowCount()):

            row_data = []

            for col in range(self.table.columnCount()):

                item = self.table.item(row, col)

                if item:
                    row_data.append(item.text())

            data.append(row_data)

        df = pd.DataFrame(data, columns=[
            "PID",
            "Proceso",
            "CPU",
            "RAM",
            "Estado"
        ])

        df.to_csv(path, index=False)

        QMessageBox.information(
            self,
            "Exportado",
            "CSV exportado correctamente"
        )


app = QApplication(sys.argv)

window = Dashboard()
window.show()

sys.exit(app.exec_())