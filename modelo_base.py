"""
MODELO BASE - Copie este arquivo e troque tudo que tem "TROCAR"

Para usar:
  1. Copie modelo_base.ui  → meu_sistema.ui
  2. Copie modelo_base.py  → meu_sistema.py
  3. Troque os nomes marcados com TROCAR
  4. Rode: python3 meu_sistema.py
"""

import sys
import sqlite3
from PyQt5 import uic
from PyQt5.QtWidgets import QApplication, QMainWindow, QTableWidgetItem, QMessageBox


# ╔══════════════════════════════════════════════════════════════╗
# ║  PASSO 1: Troque o nome do arquivo .ui                      ║
# ╚══════════════════════════════════════════════════════════════╝
ARQUIVO_TELA = "modelo_base.ui"  # TROCAR: nome do seu arquivo .ui

# ╔══════════════════════════════════════════════════════════════╗
# ║  PASSO 2: Troque o nome do banco de dados                   ║
# ╚══════════════════════════════════════════════════════════════╝
ARQUIVO_BANCO = "meu_banco.db"  # TROCAR: nome do seu banco


def criar_banco():
    conn = sqlite3.connect(ARQUIVO_BANCO)
    # ╔══════════════════════════════════════════════════════════╗
    # ║  PASSO 3: Troque a tabela e as colunas                  ║
    # ║                                                          ║
    # ║  Tipos disponiveis:                                      ║
    # ║    TEXT    = texto  (nome, cidade, email)                 ║
    # ║    INTEGER = numero inteiro (idade, quantidade)           ║
    # ║    REAL    = numero decimal (preco, nota)                 ║
    # ╚══════════════════════════════════════════════════════════╝
    conn.execute("""
        CREATE TABLE IF NOT EXISTS registros (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            campo1 TEXT NOT NULL,
            campo2 TEXT NOT NULL,
            campo3 INTEGER NOT NULL
        )
    """)
    # TROCAR: troque "registros" pelo nome da sua tabela
    # TROCAR: troque campo1, campo2, campo3 pelas suas colunas
    conn.commit()
    return conn


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        uic.loadUi(ARQUIVO_TELA, self)

        self.conn = criar_banco()

        # Conecta os botoes (esses names vem do .ui)
        self.btnSalvar.clicked.connect(self.salvar)
        self.btnLimpar.clicked.connect(self.limpar)

        self.tblRegistros.horizontalHeader().setStretchLastSection(True)
        self.carregar()

    def salvar(self):
        # ╔══════════════════════════════════════════════════════╗
        # ║  PASSO 4: Pegue os valores da tela                  ║
        # ║                                                      ║
        # ║  .text()        → para QLineEdit                    ║
        # ║  .currentText() → para QComboBox                    ║
        # ║  .value()       → para QSpinBox / QDoubleSpinBox    ║
        # ║  .isChecked()   → para QCheckBox                    ║
        # ║  .toPlainText() → para QTextEdit                    ║
        # ╚══════════════════════════════════════════════════════╝
        valor1 = self.txtCampo1.text().strip()      # TROCAR: nome do seu campo
        valor2 = self.cmbCampo2.currentText()       # TROCAR: nome do seu campo
        valor3 = self.spnCampo3.value()             # TROCAR: nome do seu campo

        # Validacao simples
        if not valor1:
            QMessageBox.warning(self, "Atenção", "Preencha o primeiro campo!")
            return

        # ╔══════════════════════════════════════════════════════╗
        # ║  PASSO 5: Salve no banco                             ║
        # ╚══════════════════════════════════════════════════════╝
        self.conn.execute(
            "INSERT INTO registros (campo1, campo2, campo3) VALUES (?, ?, ?)",
            (valor1, valor2, valor3),
        )
        # TROCAR: troque "registros" e os nomes das colunas
        self.conn.commit()

        QMessageBox.information(self, "Sucesso", "Registro salvo!")
        self.limpar()
        self.carregar()

    def limpar(self):
        self.txtCampo1.clear()           # TROCAR: nome do seu campo
        self.cmbCampo2.setCurrentIndex(0) # TROCAR: nome do seu campo
        self.spnCampo3.setValue(1)        # TROCAR: nome do seu campo

    def carregar(self):
        # ╔══════════════════════════════════════════════════════╗
        # ║  PASSO 6: Carregue do banco para a tabela            ║
        # ╚══════════════════════════════════════════════════════╝
        self.tblRegistros.setRowCount(0)
        cursor = self.conn.execute(
            "SELECT campo1, campo2, campo3 FROM registros ORDER BY id DESC"
        )
        # TROCAR: troque os nomes das colunas

        for row_data in cursor:
            row = self.tblRegistros.rowCount()
            self.tblRegistros.insertRow(row)
            self.tblRegistros.setItem(row, 0, QTableWidgetItem(str(row_data[0])))
            self.tblRegistros.setItem(row, 1, QTableWidgetItem(str(row_data[1])))
            self.tblRegistros.setItem(row, 2, QTableWidgetItem(str(row_data[2])))
            # Se tiver mais colunas, adicione mais linhas aqui (row, 3), (row, 4)...


if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = MainWindow()
    window.show()
    sys.exit(app.exec_())
