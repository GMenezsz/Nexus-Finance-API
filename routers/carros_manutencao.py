from fastapi import APIRouter, Depends

from modulo_carro.carro import buscar_carro
from modulo_carro.gastos import (
    atualizar_gasto,
    buscar_gasto,
    excluir_gasto,
    listar_gastos,
    registrar_gasto,
)
from modulo_carro.apoio import executar, obter_conexao
from modulo_carro.schemas import GastoAtualizacao, GastoEntrada

router = APIRouter(prefix="/carros/{carro_id}/gastos", tags=["Manutenção"])


@router.post("", status_code=201)
def lancar_gasto(carro_id: int, dados: GastoEntrada, conn=Depends(obter_conexao)):
    def acao():
        gasto_id = registrar_gasto(conn, carro_id, dados.categoria, dados.valor, dados.data, dados.descricao)
        return buscar_gasto(conn, carro_id, gasto_id)

    return executar(acao)


@router.get("")
def listar(carro_id: int, conn=Depends(obter_conexao)):
    def acao():
        buscar_carro(conn, carro_id)
        return listar_gastos(conn, carro_id)

    return executar(acao)


@router.put("/{gasto_id}")
def editar_gasto(carro_id: int, gasto_id: int, dados: GastoAtualizacao, conn=Depends(obter_conexao)):
    return executar(
        lambda: atualizar_gasto(
            conn, carro_id, gasto_id, dados.categoria, dados.valor, dados.data, dados.descricao
        )
    )


@router.delete("/{gasto_id}")
def apagar_gasto(carro_id: int, gasto_id: int, conn=Depends(obter_conexao)):
    def acao():
        excluir_gasto(conn, carro_id, gasto_id)
        return {"mensagem": "Gasto removido."}

    return executar(acao)
