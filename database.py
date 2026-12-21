import sqlite3

NOME_BD = "tarefas.db"

def obter_conexao():
    conexao = sqlite3.connect(NOME_BD)
    conexao.row_factory = sqlite3.Row
    return conexao

def criar_tabelas():
    conexao = obter_conexao()
    conexao.execute("""
        CREATE TABLE IF NOT EXISTS tarefas (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            titulo TEXT NOT NULL,
            descricao TEXT,
            concluida INTEGER NOT NULL DEFAULT 0,
            criada_em TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
        )
    """)
    conexao.commit()
    conexao.close()
    