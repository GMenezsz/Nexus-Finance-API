from .utils import NaoEncontrado, tratar_texto, para_data_iso


def nome_exibicao(marca, modelo):
    """Texto que aparece na tela. Ex.: 'Fiat Argo', 'Ford Focus', 'Chevrolet Astra'."""
    return f"{tratar_texto(marca)} {tratar_texto(modelo)}".strip()


def cadastrar_carro(conn, marca, modelo, nome=""):
    marca = tratar_texto(marca)
    modelo = tratar_texto(modelo)
    if not marca or not modelo:
        raise ValueError("Marca e modelo são obrigatórios.")
    cursor = conn.execute(
        "INSERT INTO carros (nome, marca, modelo, data_cadastro) VALUES (?, ?, ?, ?)",
        (tratar_texto(nome), marca, modelo, para_data_iso()),
    )
    conn.commit()
    return cursor.lastrowid


def buscar_carro(conn, carro_id):
    linha = conn.execute("SELECT * FROM carros WHERE id = ?", (carro_id,)).fetchone()
    if linha is None:
        raise NaoEncontrado(f"Carro {carro_id} não encontrado.")
    carro = dict(linha)
    carro["exibicao"] = nome_exibicao(carro["marca"], carro["modelo"])
    return carro


def listar_carros(conn):
    return [buscar_carro(conn, linha["id"]) for linha in conn.execute("SELECT id FROM carros ORDER BY id")]


def atualizar_carro(conn, carro_id, marca=None, modelo=None, nome=None):
    """Só altera o que for enviado (None = mantém o valor atual)."""
    atual = buscar_carro(conn, carro_id)
    nova_marca = tratar_texto(marca) if marca is not None else atual["marca"]
    novo_modelo = tratar_texto(modelo) if modelo is not None else atual["modelo"]
    novo_nome = tratar_texto(nome) if nome is not None else atual["nome"]
    if not nova_marca or not novo_modelo:
        raise ValueError("Marca e modelo são obrigatórios.")
    conn.execute(
        "UPDATE carros SET nome = ?, marca = ?, modelo = ? WHERE id = ?",
        (novo_nome, nova_marca, novo_modelo, carro_id),
    )
    conn.commit()
    return buscar_carro(conn, carro_id)


def excluir_carro(conn, carro_id):
    """Apaga o carro e, em cascata, seus gastos e custos fixos. Retorna o caminho da foto (para limpar o arquivo)."""
    carro = buscar_carro(conn, carro_id)
    conn.execute("DELETE FROM carros WHERE id = ?", (carro_id,))
    conn.commit()
    return carro["foto"]
