import sys
import sqlite3
from PyQt5 import uic
from PyQt5.QtWidgets import QApplication, QMainWindow, QTableWidgetItem, QMessageBox


# ============================================================
#  CARDÁPIO - cada item com seu preço
# ============================================================
PRECOS = {
    "X-TUDO":        25.00,
    "X-BURGER":      15.00,
    "X-SALADA":      18.00,
    "HOT DOG":       10.00,
    "SUCO NATURAL":   8.00,
    "REFRIGERANTE":   6.00,
}


# ============================================================
#  BANCO DE DADOS - cria as tabelas se não existirem
# ============================================================
def criar_banco():
    conn = sqlite3.connect("tokufome2.db")

    # Tabela PEDIDOS: cada pedido tem uma senha e um cliente
    conn.execute("""
        CREATE TABLE IF NOT EXISTS pedidos (
            id      INTEGER PRIMARY KEY AUTOINCREMENT,
            senha   INTEGER NOT NULL,
            cliente TEXT    NOT NULL,
            status  TEXT    NOT NULL DEFAULT 'aberto',
            total   REAL   NOT NULL DEFAULT 0
        )
    """)

    # Tabela ITENS: cada item pertence a um pedido (pedido_id)
    # Um pedido pode ter VÁRIOS itens (relação 1:N)
    conn.execute("""
        CREATE TABLE IF NOT EXISTS itens (
            id         INTEGER PRIMARY KEY AUTOINCREMENT,
            pedido_id  INTEGER NOT NULL,
            item       TEXT    NOT NULL,
            quantidade INTEGER NOT NULL,
            preco      REAL   NOT NULL,
            subtotal   REAL   NOT NULL
        )
    """)

    conn.commit()
    return conn


# ============================================================
#  JANELA PRINCIPAL
# ============================================================
class MainWindow(QMainWindow):

    def __init__(self):
        super().__init__()

        # Carrega a tela desenhada no Qt Designer
        uic.loadUi("tokufome-ds2.ui", self)

        # Conecta ao banco de dados
        self.conn = criar_banco()

        # Variável que guarda o ID do pedido aberto (None = nenhum)
        self.pedido_atual = None

        # ---- CONECTA CADA BOTÃO À SUA FUNÇÃO ----
        # Quando clicar no botão → executa a função
        self.btnNovoPedido.clicked.connect(self.novo_pedido)
        self.btnAdicionar.clicked.connect(self.adicionar_item)
        self.btnFechar.clicked.connect(self.fechar_pedido)
        self.btnCancelar.clicked.connect(self.cancelar_pedido)

        # Ajusta a tabela para preencher o espaço
        self.tblItens.horizontalHeader().setStretchLastSection(True)

        # Começa com os campos de item DESABILITADOS
        # (só habilita depois de abrir um pedido)
        self.habilitar_campos(False)
        self.lblSenha.setText("SENHA: --")
        self.lblTotal.setText("TOTAL: R$ 0,00")

    # --------------------------------------------------------
    #  GERA A PRÓXIMA SENHA
    #  Pega a maior senha do banco e soma 1
    # --------------------------------------------------------
    def proxima_senha(self):
        cursor = self.conn.execute("SELECT MAX(senha) FROM pedidos")
        ultima_senha = cursor.fetchone()[0]  # pega o resultado
        if ultima_senha is None:
            return 1              # primeiro pedido do dia
        return ultima_senha + 1   # próxima senha

    # --------------------------------------------------------
    #  BOTÃO "NOVO PEDIDO"
    #  Cria o pedido no banco e gera a senha
    # --------------------------------------------------------
    def novo_pedido(self):
        # Pega o nome digitado na tela
        cliente = self.txtCliente.text().strip()

        # Valida: não pode estar vazio
        if not cliente:
            QMessageBox.warning(self, "Atenção", "Preencha o nome do cliente!")
            return

        # Valida: não pode abrir 2 pedidos ao mesmo tempo
        if self.pedido_atual:
            QMessageBox.warning(self, "Atenção", "Feche o pedido atual antes de abrir um novo!")
            return

        # Gera a senha e salva no banco
        senha = self.proxima_senha()
        cursor = self.conn.execute(
            "INSERT INTO pedidos (senha, cliente) VALUES (?, ?)",
            (senha, cliente),
        )
        self.conn.commit()

        # Guarda o ID do pedido aberto
        self.pedido_atual = cursor.lastrowid

        # Atualiza a tela
        self.lblSenha.setText(f"SENHA: {senha}")
        self.txtCliente.setEnabled(False)      # trava o nome
        self.btnNovoPedido.setEnabled(False)   # trava o botão
        self.habilitar_campos(True)            # libera os itens

        QMessageBox.information(
            self, "Novo Pedido",
            f"Pedido aberto!\nCliente: {cliente}\nSenha: {senha}"
        )

    # --------------------------------------------------------
    #  BOTÃO "ADICIONAR ITEM"
    #  Adiciona um item ao pedido atual
    # --------------------------------------------------------
    def adicionar_item(self):
        # Pega a quantidade da tela
        quantidade = self.spnQtd.value()
        if quantidade < 1:
            QMessageBox.warning(self, "Atenção", "Quantidade deve ser pelo menos 1!")
            return

        # Pega o item selecionado e calcula o subtotal
        item = self.cmbItem.currentText()       # ex: "X-BURGER"
        preco = PRECOS[item]                     # ex: 15.00
        subtotal = preco * quantidade            # ex: 15.00 * 2 = 30.00

        # Salva o item no banco
        self.conn.execute(
            "INSERT INTO itens (pedido_id, item, quantidade, preco, subtotal) VALUES (?, ?, ?, ?, ?)",
            (self.pedido_atual, item, quantidade, preco, subtotal),
        )
        self.conn.commit()

        # Atualiza a tabela na tela
        self.carregar_itens()
        self.spnQtd.setValue(0)

    # --------------------------------------------------------
    #  CARREGA OS ITENS DO PEDIDO ATUAL NA TABELA
    #  Busca do banco → mostra na tela
    # --------------------------------------------------------
    def carregar_itens(self):
        # Limpa a tabela
        self.tblItens.setRowCount(0)
        total_geral = 0

        # Busca todos os itens deste pedido
        cursor = self.conn.execute(
            "SELECT item, quantidade, preco, subtotal FROM itens WHERE pedido_id = ?",
            (self.pedido_atual,),
        )

        # Para cada item, adiciona uma linha na tabela
        for row_data in cursor:
            row = self.tblItens.rowCount()
            self.tblItens.insertRow(row)
            self.tblItens.setItem(row, 0, QTableWidgetItem(row_data[0]))              # item
            self.tblItens.setItem(row, 1, QTableWidgetItem(str(row_data[1])))          # qtd
            self.tblItens.setItem(row, 2, QTableWidgetItem(f"R$ {row_data[2]:.2f}"))   # preço
            self.tblItens.setItem(row, 3, QTableWidgetItem(f"R$ {row_data[3]:.2f}"))   # subtotal
            total_geral += row_data[3]

        # Atualiza o total na tela
        self.lblTotal.setText(f"TOTAL: R$ {total_geral:.2f}")

    # --------------------------------------------------------
    #  BOTÃO "FECHAR PEDIDO"
    #  Finaliza o pedido e mostra o resumo
    # --------------------------------------------------------
    def fechar_pedido(self):
        if not self.pedido_atual:
            QMessageBox.warning(self, "Atenção", "Nenhum pedido aberto!")
            return

        # Soma todos os subtotais deste pedido
        cursor = self.conn.execute(
            "SELECT SUM(subtotal) FROM itens WHERE pedido_id = ?",
            (self.pedido_atual,),
        )
        total = cursor.fetchone()[0] or 0

        if total == 0:
            QMessageBox.warning(self, "Atenção", "Adicione pelo menos um item!")
            return

        # Atualiza o status para "fechado" e salva o total
        self.conn.execute(
            "UPDATE pedidos SET status = 'fechado', total = ? WHERE id = ?",
            (total, self.pedido_atual),
        )
        self.conn.commit()

        # Busca os dados para mostrar o resumo
        cursor = self.conn.execute(
            "SELECT senha, cliente FROM pedidos WHERE id = ?",
            (self.pedido_atual,),
        )
        senha, cliente = cursor.fetchone()

        # Mostra o resumo final
        QMessageBox.information(
            self, "Pedido Fechado",
            f"Pedido finalizado!\n\n"
            f"Cliente: {cliente}\n"
            f"Senha: {senha}\n"
            f"Total: R$ {total:.2f}\n\n"
            f"Obrigado!"
        )

        # Limpa tudo para o próximo cliente
        self.resetar_tela()

    # --------------------------------------------------------
    #  BOTÃO "CANCELAR"
    #  Apaga o pedido e todos os itens do banco
    # --------------------------------------------------------
    def cancelar_pedido(self):
        if not self.pedido_atual:
            QMessageBox.warning(self, "Atenção", "Nenhum pedido aberto!")
            return

        # Pergunta se tem certeza
        resposta = QMessageBox.question(
            self, "Cancelar", "Tem certeza que deseja cancelar o pedido?"
        )

        if resposta == QMessageBox.Yes:
            # Apaga os itens e o pedido do banco
            self.conn.execute("DELETE FROM itens WHERE pedido_id = ?", (self.pedido_atual,))
            self.conn.execute("DELETE FROM pedidos WHERE id = ?", (self.pedido_atual,))
            self.conn.commit()

            QMessageBox.information(self, "Cancelado", "Pedido cancelado!")
            self.resetar_tela()

    # --------------------------------------------------------
    #  RESETA A TELA PARA O PRÓXIMO CLIENTE
    # --------------------------------------------------------
    def resetar_tela(self):
        self.pedido_atual = None
        self.txtCliente.clear()
        self.txtCliente.setEnabled(True)
        self.btnNovoPedido.setEnabled(True)
        self.habilitar_campos(False)
        self.tblItens.setRowCount(0)
        self.lblSenha.setText("SENHA: --")
        self.lblTotal.setText("TOTAL: R$ 0,00")
        self.spnQtd.setValue(0)

    # --------------------------------------------------------
    #  HABILITA/DESABILITA OS CAMPOS DE ITEM
    #  True = libera  |  False = trava
    # --------------------------------------------------------
    def habilitar_campos(self, habilitado):
        self.cmbItem.setEnabled(habilitado)
        self.spnQtd.setEnabled(habilitado)
        self.btnAdicionar.setEnabled(habilitado)
        self.btnFechar.setEnabled(habilitado)
        self.btnCancelar.setEnabled(habilitado)


# ============================================================
#  INICIALIZA O PROGRAMA
# ============================================================
if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = MainWindow()
    window.show()
    sys.exit(app.exec_())
