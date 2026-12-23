from datetime import date

from .veiculo import buscar_carro
from .utils import NaoEncontrado, tratar_texto, para_decimal

TIPOS_ACEITOS = ("Ipva", "Seguro")


def definir_custo_fixo(conn, usuario_id, carro_id, tipo, valor_anual, ano=None):
    """Guarda o valor ANUAL de IPVA ou Seguro. A divisão por 12 é feita no cálculo da média.
    Chamar de novo para o mesmo carro/tipo/ano atualiza o valor."""
    buscar_carro(conn, carro_id, usuario_id)
    tipo = tratar_texto(tipo)
    if tipo not in TIPOS_ACEITOS:
        raise ValueError("Tipo deve ser IPVA ou Seguro.")
    ano = int(ano) if ano else date.today().year
    valor = str(para_decimal(valor_anual, "valor anual"))
    conn.execute(
        """INSERT INTO custos_fixos (carro_id, tipo, ano, valor_anual) VALUES (?, ?, ?, ?)
           ON CONFLICT (carro_id, tipo, ano) DO UPDATE SET valor_anual = excluded.valor_anual""",
        (carro_id, tipo, ano, valor),
    )
    conn.commit()
    return {"tipo": tipo, "ano": ano, "valor_anual": valor}


def listar_custos_fixos(conn, usuario_id, carro_id):
    buscar_carro(conn, carro_id, usuario_id)
    linhas = conn.execute(
        "SELECT tipo, ano, valor_anual FROM custos_fixos WHERE carro_id = ? ORDER BY ano DESC, tipo",
        (carro_id,),
    ).fetchall()
    return [dict(linha) for linha in linhas]


def excluir_custo_fixo(conn, usuario_id, carro_id, tipo, ano):
    buscar_carro(conn, carro_id, usuario_id)
    cursor = conn.execute(
        "DELETE FROM custos_fixos WHERE carro_id = ? AND tipo = ? AND ano = ?",
        (carro_id, tratar_texto(tipo), int(ano)),
    )
    conn.commit()
    if cursor.rowcount == 0:
        raise NaoEncontrado("Custo fixo não encontrado para esse tipo e ano.")


def buscar_custo_fixo_anual(conn, carro_id, tipo, ano):
    """Valor anual do ano pedido; se não houver, o mais recente anterior. Sem registro = None."""
    linha = conn.execute(
        """SELECT valor_anual FROM custos_fixos
           WHERE carro_id = ? AND tipo = ? AND ano <= ? ORDER BY ano DESC LIMIT 1""",
        (carro_id, tratar_texto(tipo), ano),
    ).fetchone()
    return None if linha is None else para_decimal(linha["valor_anual"])