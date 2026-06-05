import sys
import sqlite3
from PyQt5 import uic
from PyQt5.QtWidgets import QApplication, QMainWindow, QTableWidgetItem, QMessageBox

PRECOS = {
    "X-Burger - R$ 15,00": 15.0,
    "X-Salada - R$ 18,00": 18.0,
    "Hot Dog - R$ 10,00": 10.0,
    "Refrigerante - R$ 6,00": 6.0,
    "Suco Natural - R$ 8,00": 8.0,
}


def criar_banco():
    conn = sqlite3.connect("pedidos.db")
    conn.execute("""
        CREATE TABLE IF NOT EXISTS pedidos (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            cliente TEXT NOT NULL,
            item TEXT NOT NULL,
            quantidade INTEGER NOT NULL,
            total REAL NOT NULL
        )
    """)
    conn.commit()
    return conn


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        uic.loadUi("pedidos.ui", self)

        self.conn = criar_banco()

        self.btnSalvar.clicked.connect(self.salvar_pedido)
        self.btnLimpar.clicked.connect(self.limpar_campos)

        self.tblPedidos.horizontalHeader().setStretchLastSection(True)
        self.carregar_pedidos()

    def salvar_pedido(self):
        cliente = self.txtCliente.text().strip()
        if not cliente:
            QMessageBox.warning(self, "Atenção", "Preencha o nome do cliente!")
            return

        item = self.cmbItem.currentText()
        qtd = self.spnQtd.value()
        total = PRECOS[item] * qtd

        self.conn.execute(
            "INSERT INTO pedidos (cliente, item, quantidade, total) VALUES (?, ?, ?, ?)",
            (cliente, item, qtd, total),
        )
        self.conn.commit()

        QMessageBox.information(self, "Sucesso", "Pedido salvo!")
        self.limpar_campos()
        self.carregar_pedidos()

    def limpar_campos(self):
        self.txtCliente.clear()
        self.cmbItem.setCurrentIndex(0)
        self.spnQtd.setValue(1)

    def carregar_pedidos(self):
        self.tblPedidos.setRowCount(0)
        cursor = self.conn.execute(
            "SELECT cliente, item, quantidade, total FROM pedidos ORDER BY id DESC"
        )
        for row_data in cursor:
            row = self.tblPedidos.rowCount()
            self.tblPedidos.insertRow(row)
            self.tblPedidos.setItem(row, 0, QTableWidgetItem(row_data[0]))
            self.tblPedidos.setItem(row, 1, QTableWidgetItem(row_data[1]))
            self.tblPedidos.setItem(row, 2, QTableWidgetItem(str(row_data[2])))
            self.tblPedidos.setItem(row, 3, QTableWidgetItem(f"R$ {row_data[3]:.2f}"))


if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = MainWindow()
    window.show()
    sys.exit(app.exec_())
