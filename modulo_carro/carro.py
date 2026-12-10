from .utils import NaoEncontrado, tratar_texto, para_data_iso


def nome_exibicao(marca, modelo):
    """Texto que aparece na tela. Ex.: 'Fiat Argo', 'Ford Focus', 'Chevrolet Astra'."""
    return f"{tratar_texto(marca)} {tratar_texto(modelo)}".strip()


def cadastrar_carro(conn, usuario_id, marca, modelo, nome=""):
    marca = tratar_texto(marca)
    modelo = tratar_texto(modelo)
    if not marca or not modelo:
        raise ValueError("Marca e modelo são obrigatórios.")
    cursor = conn.execute(
        "INSERT INTO carros (usuario_id, nome, marca, modelo, data_cadastro) VALUES (?, ?, ?, ?, ?)",
        (usuario_id, tratar_texto(nome), marca, modelo, para_data_iso()),
    )
    conn.commit()
    return cursor.lastrowid


def buscar_carro(conn, carro_id, usuario_id=None):
    """Com usuario_id, só devolve o carro se ele for DESSE usuário (senão responde 404, sem revelar que existe).
    Sem usuario_id não confere o dono: use só em código interno que já validou o carro."""
    if usuario_id is None:
        linha = conn.execute("SELECT * FROM carros WHERE id = ?", (carro_id,)).fetchone()
    else:
        linha = conn.execute(
            "SELECT * FROM carros WHERE id = ? AND usuario_id = ?", (carro_id, usuario_id)
        ).fetchone()
    if linha is None:
        raise NaoEncontrado(f"Carro {carro_id} não encontrado.")
    carro = dict(linha)
    carro["exibicao"] = nome_exibicao(carro["marca"], carro["modelo"])
    return carro


def listar_carros(conn, usuario_id):
    linhas = conn.execute("SELECT id FROM carros WHERE usuario_id = ? ORDER BY id", (usuario_id,)).fetchall()
    return [buscar_carro(conn, linha["id"], usuario_id) for linha in linhas]


def atualizar_carro(conn, usuario_id, carro_id, marca=None, modelo=None, nome=None):
    """Só altera o que for enviado (None = mantém o valor atual)."""
    atual = buscar_carro(conn, carro_id, usuario_id)
    nova_marca = tratar_texto(marca) if marca is not None else atual["marca"]
    novo_modelo = tratar_texto(modelo) if modelo is not None else atual["modelo"]
    novo_nome = tratar_texto(nome) if nome is not None else atual["nome"]
    if not nova_marca or not novo_modelo:
        raise ValueError("Marca e modelo são obrigatórios.")
    conn.execute(
        "UPDATE carros SET nome = ?, marca = ?, modelo = ? WHERE id = ? AND usuario_id = ?",
        (novo_nome, nova_marca, novo_modelo, carro_id, usuario_id),
    )
    conn.commit()
    return buscar_carro(conn, carro_id, usuario_id)


def excluir_carro(conn, usuario_id, carro_id):
    """Apaga o carro e, em cascata, seus gastos e custos fixos. Retorna o caminho da foto (para limpar o arquivo)."""
    carro = buscar_carro(conn, carro_id, usuario_id)
    conn.execute("DELETE FROM carros WHERE id = ? AND usuario_id = ?", (carro_id, usuario_id))
    conn.commit()
    return carro["foto"]
