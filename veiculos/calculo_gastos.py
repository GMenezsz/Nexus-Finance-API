from datetime import date
from decimal import Decimal

from .veiculo import buscar_carro
from .utils import CENTAVOS, formatar_brl
from .fixos import buscar_custo_fixo_anual

ZERO = Decimal("0.00")


def _indice_mes(ano, mes):
    """Converte (ano, mês) em um número único de meses.
    Facilita comparar intervalos sem quebrar na virada de ano."""
    return ano * 12 + (mes - 1)


def calcular_media_carro(conn, carro_id, mes_filtro=None, ano_filtro=None, janela_meses=12):
    """Calcula a média mensal de gastos do carro.

    - Manutenção é irregular: soma os gastos dos últimos `janela_meses` meses (até o mês de referência)
      e divide pelo número de meses considerados. Se o carro tem menos histórico que a janela,
      divide só pelos meses que ele realmente tem (mínimo 1), para não diluir a média.
    - IPVA e seguro são mensais: valor anual / 12.

    A rota já confere o dono do carro antes de chamar esta função.
    Os gastos são lidos direto do banco, para não depender da assinatura de listar_gastos.
    """
    carro = buscar_carro(conn, carro_id)

    # Se não avisar mês/ano, usa o mês atual como referência
    hoje = date.today()
    mes = mes_filtro if mes_filtro is not None else hoje.month
    ano = ano_filtro if ano_filtro is not None else hoje.year

    # Define a janela fechada [inicio .. fim]
    fim = _indice_mes(ano, mes)
    inicio = fim - janela_meses + 1

    # Cada linha vem como (categoria, valor, data)
    gastos = conn.execute(
        "SELECT categoria, valor, data FROM gastos_manutencao WHERE carro_id = ?", (carro_id,)
    ).fetchall()

    # Descobre o início real do histórico para não dividir por meses em que o carro nem existia
    primeira_data = min([g[2] for g in gastos] + [carro["data_cadastro"]])
    primeiro = _indice_mes(int(primeira_data[:4]), int(primeira_data[5:7]))
    meses_considerados = max(1, min(janela_meses, fim - primeiro + 1))

    # Soma apenas as manutenções dentro da janela de referência
    total_manutencao = ZERO
    por_categoria = {}
    for categoria, valor_texto, data in gastos:
        indice = _indice_mes(int(data[:4]), int(data[5:7]))
        if inicio <= indice <= fim:
            valor = Decimal(valor_texto)
            total_manutencao += valor
            por_categoria[categoria] = por_categoria.get(categoria, ZERO) + valor

    media_manutencao = (total_manutencao / meses_considerados).quantize(CENTAVOS)

    # Custos fixos anuais entram rateados por 12 meses (se houver valor cadastrado)
    ipva_anual = buscar_custo_fixo_anual(conn, carro_id, "Ipva", ano)
    seguro_anual = buscar_custo_fixo_anual(conn, carro_id, "Seguro", ano)
    ipva_mensal = (ipva_anual / 12).quantize(CENTAVOS) if ipva_anual else ZERO
    seguro_mensal = (seguro_anual / 12).quantize(CENTAVOS) if seguro_anual else ZERO

    return {
        "carro": carro["exibicao"],
        "foto": carro["foto"],
        "mes_referencia": f"{ano}-{mes:02d}",
        "meses_considerados": meses_considerados,
        "manutencao_total": total_manutencao,
        "manutencao_media_mensal": media_manutencao,
        "ipva_mensal": ipva_mensal,
        "seguro_mensal": seguro_mensal,
        "media_mensal_total": media_manutencao + ipva_mensal + seguro_mensal,
        "por_categoria": por_categoria,
    }


def formatar_resultado(r):
    """Monta o resumo em texto pronto para exibir na tela.
    A primeira linha traz o nome do carro (ex.: 'Fiat Argo')."""
    return "\n".join(
        [
            r["carro"],
            f"Média mensal total: {formatar_brl(r['media_mensal_total'])}",
            f"  Manutenção (média de {r['meses_considerados']} mês(es)): {formatar_brl(r['manutencao_media_mensal'])}",
            f"  IPVA (anual / 12): {formatar_brl(r['ipva_mensal'])}",
            f"  Seguro (anual / 12): {formatar_brl(r['seguro_mensal'])}",
        ]
    )