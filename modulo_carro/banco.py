import sqlite3
from pathlib import Path

CAMINHO_PADRAO = Path(__file__).resolve().parent / "dados" / "carros.db"


def conectar(caminho_db=None):
    """Abre (e cria, se preciso) o banco do módulo. Banco próprio, não mexe no da API.
    Uma conexão por requisição; check_same_thread=False porque o FastAPI pode trocar de thread."""
    caminho = Path(caminho_db) if caminho_db else CAMINHO_PADRAO
    caminho.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(str(caminho), check_same_thread=False)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    criar_tabelas(conn)
    return conn


def criar_tabelas(conn):
    # Valores ficam como TEXT para preservar o Decimal exato.
    conn.executescript(
        """
        CREATE TABLE IF NOT EXISTS carros (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nome TEXT NOT NULL DEFAULT '',
            marca TEXT NOT NULL,
            modelo TEXT NOT NULL,
            foto TEXT NOT NULL DEFAULT '',
            data_cadastro TEXT NOT NULL
        );

        CREATE TABLE IF NOT EXISTS gastos_manutencao (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            carro_id INTEGER NOT NULL REFERENCES carros(id) ON DELETE CASCADE,
            categoria TEXT NOT NULL,
            descricao TEXT NOT NULL DEFAULT '',
            valor TEXT NOT NULL,
            data TEXT NOT NULL
        );

        CREATE TABLE IF NOT EXISTS custos_fixos (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            carro_id INTEGER NOT NULL REFERENCES carros(id) ON DELETE CASCADE,
            tipo TEXT NOT NULL,
            ano INTEGER NOT NULL,
            valor_anual TEXT NOT NULL,
            UNIQUE (carro_id, tipo, ano)
        );
        """
    )
    conn.commit()
