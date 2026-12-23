from pathlib import Path

from fastapi import APIRouter, Depends, File, HTTPException, UploadFile
from fastapi.responses import FileResponse

from modulo_carro.carro import atualizar_carro, buscar_carro, cadastrar_carro, excluir_carro, listar_carros
from modulo_carro.foto import TAMANHO_MAXIMO, apagar_arquivo_foto, salvar_foto
from modulo_carro.apoio import carro_publico, executar, obter_conexao
from modulo_carro.schemas import CarroAtualizacao, CarroEntrada
from security.seguranca import usuario_atual, usuario_atual_foto

router = APIRouter(prefix="/carros", tags=["Carros"])


@router.post("", status_code=201)
def criar_carro(dados: CarroEntrada, conn=Depends(obter_conexao), usuario_id: int = Depends(usuario_atual)):
    def acao():
        carro_id = cadastrar_carro(conn, usuario_id, dados.marca, dados.modelo, dados.nome)
        return carro_publico(buscar_carro(conn, carro_id, usuario_id))

    return executar(acao)


@router.get("")
def listar(conn=Depends(obter_conexao), usuario_id: int = Depends(usuario_atual)):
    return [carro_publico(carro) for carro in listar_carros(conn, usuario_id)]


@router.get("/{carro_id}")
def obter_carro(carro_id: int, conn=Depends(obter_conexao), usuario_id: int = Depends(usuario_atual)):
    return executar(lambda: carro_publico(buscar_carro(conn, carro_id, usuario_id)))


@router.put("/{carro_id}")
def editar_carro(carro_id: int, dados: CarroAtualizacao, conn=Depends(obter_conexao), usuario_id: int = Depends(usuario_atual)):
    return executar(
        lambda: carro_publico(atualizar_carro(conn, usuario_id, carro_id, dados.marca, dados.modelo, dados.nome))
    )


@router.delete("/{carro_id}")
def apagar_carro(carro_id: int, conn=Depends(obter_conexao), usuario_id: int = Depends(usuario_atual)):
    def acao():
        foto = excluir_carro(conn, usuario_id, carro_id)  # gastos e custos fixos saem junto (cascata)
        apagar_arquivo_foto(foto)
        return {"mensagem": "Carro removido."}

    return executar(acao)


@router.post("/{carro_id}/foto")
def enviar_foto(carro_id: int, arquivo: UploadFile = File(...), conn=Depends(obter_conexao), usuario_id: int = Depends(usuario_atual)):
    def acao():
        conteudo = arquivo.file.read(TAMANHO_MAXIMO + 1)  # lê um byte a mais só para detectar excesso
        salvar_foto(conn, usuario_id, carro_id, conteudo, arquivo.filename or "")
        return {"foto_url": f"/carros/{carro_id}/foto"}

    return executar(acao)


@router.get("/{carro_id}/foto")
def ver_foto(carro_id: int, conn=Depends(obter_conexao), usuario_id: int = Depends(usuario_atual_foto)):
    carro = executar(lambda: buscar_carro(conn, carro_id, usuario_id))
    if not carro["foto"] or not Path(carro["foto"]).is_file():
        raise HTTPException(status_code=404, detail="Este carro ainda não tem foto.")
    return FileResponse(carro["foto"])
