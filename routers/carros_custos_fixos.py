from fastapi import APIRouter, Depends

from modulo_carro.fixos import definir_custo_fixo, excluir_custo_fixo, listar_custos_fixos
from modulo_carro.apoio import executar, obter_conexao
from modulo_carro.schemas import CustoFixoEntrada
from security.seguranca import usuario_atual

router = APIRouter(prefix="/carros/{carro_id}/custos-fixos", tags=["IPVA e Seguro"])


@router.get("")
def listar(carro_id: int, conn=Depends(obter_conexao), usuario_id: int = Depends(usuario_atual)):
    return executar(lambda: listar_custos_fixos(conn, usuario_id, carro_id))


@router.put("")
def definir(carro_id: int, dados: CustoFixoEntrada, conn=Depends(obter_conexao), usuario_id: int = Depends(usuario_atual)):
    """Cria ou atualiza o valor ANUAL de IPVA ou Seguro (a divisão por 12 é feita na média)."""
    return executar(lambda: definir_custo_fixo(conn, usuario_id, carro_id, dados.tipo, dados.valor_anual, dados.ano))


@router.delete("/{tipo}/{ano}")
def apagar(carro_id: int, tipo: str, ano: int, conn=Depends(obter_conexao), usuario_id: int = Depends(usuario_atual)):
    def acao():
        excluir_custo_fixo(conn, usuario_id, carro_id, tipo, ano)
        return {"mensagem": "Custo fixo removido."}

    return executar(acao)
