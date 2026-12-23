from fastapi import APIRouter, Depends

from modulo_carro.gastos import (
    atualizar_gasto,
    buscar_gasto,
    excluir_gasto,
    listar_gastos,
    registrar_gasto,
)
from modulo_carro.apoio import executar, obter_conexao
from modulo_carro.schemas import GastoAtualizacao, GastoEntrada
from security.seguranca import usuario_atual

router = APIRouter(prefix="/carros/{carro_id}/gastos", tags=["Manutenção"])


@router.post("", status_code=201)
def lancar_gasto(carro_id: int, dados: GastoEntrada, conn=Depends(obter_conexao), usuario_id: int = Depends(usuario_atual)):
    def acao():
        gasto_id = registrar_gasto(conn, usuario_id, carro_id, dados.categoria, dados.valor, dados.data, dados.descricao)
        return buscar_gasto(conn, usuario_id, carro_id, gasto_id)

    return executar(acao)


@router.get("")
def listar(carro_id: int, conn=Depends(obter_conexao), usuario_id: int = Depends(usuario_atual)):
    def acao():
        return listar_gastos(conn, usuario_id, carro_id)

    return executar(acao)


@router.put("/{gasto_id}")
def editar_gasto(carro_id: int, gasto_id: int, dados: GastoAtualizacao, conn=Depends(obter_conexao), usuario_id: int = Depends(usuario_atual)):
    return executar(
        lambda: atualizar_gasto(
            conn, usuario_id, carro_id, gasto_id, dados.categoria, dados.valor, dados.data, dados.descricao
        )
    )


@router.delete("/{gasto_id}")
def apagar_gasto(carro_id: int, gasto_id: int, conn=Depends(obter_conexao), usuario_id: int = Depends(usuario_atual)):
    def acao():
        excluir_gasto(conn, usuario_id, carro_id, gasto_id)
        return {"mensagem": "Gasto removido."}

    return executar(acao)
