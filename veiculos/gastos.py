from .veiculo import buscar_carro
from .utils import NaoEncontrado, tratar_texto, para_decimal, para_data_iso


def registrar_gasto(conn, usuario_id, carro_id, categoria, valor, data=None, descricao=""):
    buscar_carro(conn, carro_id, usuario_id)
    categoria = tratar_texto(categoria)
    if not categoria:
        raise ValueError("Categoria é obrigatória.")
    cursor = conn.execute(
        "INSERT INTO gastos_manutencao (carro_id, categoria, descricao, valor, data) VALUES (?, ?, ?, ?, ?)",
        (carro_id, categoria, tratar_texto(descricao), str(para_decimal(valor)), para_data_iso(data)),
    )
    conn.commit()
    return cursor.lastrowid


def listar_gastos(conn, usuario_id, carro_id):
    buscar_carro(conn, carro_id, usuario_id)
    linhas = conn.execute(
        "SELECT * FROM gastos_manutencao WHERE carro_id = ? ORDER BY data, id", (carro_id,)
    ).fetchall()
    return [dict(linha) for linha in linhas]


def buscar_gasto(conn, usuario_id, carro_id, gasto_id):
    buscar_carro(conn, carro_id, usuario_id)
    linha = conn.execute(
        "SELECT * FROM gastos_manutencao WHERE id = ? AND carro_id = ?", (gasto_id, carro_id)
    ).fetchone()
    if linha is None:
        raise NaoEncontrado(f"Gasto {gasto_id} não encontrado para o carro {carro_id}.")
    return dict(linha)


def atualizar_gasto(conn, usuario_id, carro_id, gasto_id, categoria=None, valor=None, data=None, descricao=None):
    """Só altera o que for enviado (None = mantém o valor atual)."""
    atual = buscar_gasto(conn, usuario_id, carro_id, gasto_id)
    nova_categoria = tratar_texto(categoria) if categoria is not None else atual["categoria"]
    if not nova_categoria:
        raise ValueError("Categoria é obrigatória.")
    novo_valor = str(para_decimal(valor)) if valor is not None else atual["valor"]
    nova_data = para_data_iso(data) if data is not None else atual["data"]
    nova_descricao = tratar_texto(descricao) if descricao is not None else atual["descricao"]
    conn.execute(
        "UPDATE gastos_manutencao SET categoria = ?, valor = ?, data = ?, descricao = ? WHERE id = ? AND carro_id = ?",
        (nova_categoria, novo_valor, nova_data, nova_descricao, gasto_id, carro_id),
    )
    conn.commit()
    return buscar_gasto(conn, usuario_id, carro_id, gasto_id)


def excluir_gasto(conn, usuario_id, carro_id, gasto_id):
    buscar_gasto(conn, usuario_id, carro_id, gasto_id)
    conn.execute("DELETE FROM gastos_manutencao WHERE id = ? AND carro_id = ?", (gasto_id, carro_id))
    conn.commit()