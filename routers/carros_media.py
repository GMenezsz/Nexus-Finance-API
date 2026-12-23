from typing import Optional

from fastapi import APIRouter, Depends, Query

from modulo_carro.media_gastos import calcular_media_carro, formatar_resultado
from modulo_carro.apoio import executar, obter_conexao
from modulo_carro.carro import buscar_carro
from security.seguranca import usuario_atual

router = APIRouter(prefix="/carros/{carro_id}/media", tags=["Média de gastos"])


@router.get("")
def media_do_carro(
    carro_id: int,
    mes: Optional[int] = Query(None, ge=1, le=12),
    ano: Optional[int] = Query(None, ge=2000, le=2100),
    janela_meses: int = Query(12, ge=1, le=60),
    conn=Depends(obter_conexao),
    usuario_id: int = Depends(usuario_atual),
):
    """Média mensal de gastos. `texto` já vem pronto para a tela (primeira linha: 'Fiat Argo')."""

    def acao():
        buscar_carro(conn, carro_id, usuario_id)  # confere o dono antes de calcular
        r = calcular_media_carro(conn, carro_id, mes, ano, janela_meses)
        return {
            "carro": r["carro"],
            "foto_url": f"/carros/{carro_id}/foto" if r["foto"] else None,
            "mes_referencia": r["mes_referencia"],
            "meses_considerados": r["meses_considerados"],
            "manutencao_total": str(r["manutencao_total"]),
            "manutencao_media_mensal": str(r["manutencao_media_mensal"]),
            "ipva_mensal": str(r["ipva_mensal"]),
            "seguro_mensal": str(r["seguro_mensal"]),
            "media_mensal_total": str(r["media_mensal_total"]),
            "por_categoria": {cat: str(valor) for cat, valor in r["por_categoria"].items()},
            "texto": formatar_resultado(r),
        }

    return executar(acao)
