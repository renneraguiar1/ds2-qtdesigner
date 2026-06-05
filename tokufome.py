import sys
import sqlite3
from PyQt5 import uic
from PyQt5.QtWidgets import QApplication, QMainWindow, QTableWidgetItem, QMessageBox


def criar_banco():
    conn = sqlite3.connect("tokufome.db")
    conn.execute("""
        CREATE TABLE IF NOT EXISTS pedidos (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            cliente TEXT NOT NULL,
            telefone TEXT NOT NULL,
            pedido TEXT NOT NULL,
            quantidade INTEGER NOT NULL
        )
    """)
    conn.commit()
    return conn


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        uic.loadUi("tokufome.ui", self)

        self.conn = criar_banco()

        # Conecta os botoes
        self.btnEnviar.clicked.connect(self.salvar_pedido)
        self.btnLimpar.clicked.connect(self.limpar_campos)
        self.btnApagar.clicked.connect(self.apagar_pedido)

        self.tableWidget.horizontalHeader().setStretchLastSection(True)
        self.carregar_pedidos()

    def salvar_pedido(self):
        cliente = self.txtCliente.text().strip()
        telefone = self.txtTelefone.text().strip()
        pedido = self.cmbPedido.currentText()   # pega a opcao selecionada
        quantidade = self.spnQtd.value()

        if not cliente:
            QMessageBox.warning(self, "Atenção", "Preencha o nome do cliente!")
            return

        if not telefone:
            QMessageBox.warning(self, "Atenção", "Preencha o telefone!")
            return

        if quantidade < 1:
            QMessageBox.warning(self, "Atenção", "Quantidade deve ser pelo menos 1!")
            return

        self.conn.execute(
            "INSERT INTO pedidos (cliente, telefone, pedido, quantidade) VALUES (?, ?, ?, ?)",
            (cliente, telefone, pedido, quantidade),
        )
        self.conn.commit()

        QMessageBox.information(self, "Sucesso", "Pedido salvo!")
        self.limpar_campos()
        self.carregar_pedidos()

    def limpar_campos(self):
        self.txtCliente.clear()
        self.txtTelefone.clear()
        self.cmbPedido.setCurrentIndex(0)
        self.spnQtd.setValue(0)

    def apagar_pedido(self):
        linha = self.tableWidget.currentRow()
        if linha < 0:
            QMessageBox.warning(self, "Atenção", "Selecione um pedido na tabela!")
            return

        cliente = self.tableWidget.item(linha, 0).text()
        resposta = QMessageBox.question(
            self, "Confirmar", f"Apagar o pedido de {cliente}?"
        )

        if resposta == QMessageBox.Yes:
            id_pedido = self.tableWidget.item(linha, 0).data(1000)
            self.conn.execute("DELETE FROM pedidos WHERE id = ?", (id_pedido,))
            self.conn.commit()
            QMessageBox.information(self, "Sucesso", "Pedido apagado!")
            self.carregar_pedidos()

    def carregar_pedidos(self):
        self.tableWidget.setRowCount(0)
        cursor = self.conn.execute(
            "SELECT id, cliente, telefone, pedido, quantidade FROM pedidos ORDER BY id DESC"
        )
        for row_data in cursor:
            row = self.tableWidget.rowCount()
            self.tableWidget.insertRow(row)

            item_cliente = QTableWidgetItem(row_data[1])
            item_cliente.setData(1000, row_data[0])  # guarda o ID escondido

            self.tableWidget.setItem(row, 0, item_cliente)
            self.tableWidget.setItem(row, 1, QTableWidgetItem(row_data[2]))
            self.tableWidget.setItem(row, 2, QTableWidgetItem(row_data[3]))
            self.tableWidget.setItem(row, 3, QTableWidgetItem(str(row_data[4])))


if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = MainWindow()
    window.show()
    sys.exit(app.exec_())
