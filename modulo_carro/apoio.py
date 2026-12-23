from fastapi import HTTPException

from database.bancodados import conectar
from .utils import NaoEncontrado


def obter_conexao():
    """Dependência do FastAPI: abre uma conexão por requisição e fecha no final."""
    conn = conectar()
    try:
        yield conn
    finally:
        conn.close()


def executar(acao):
    """Roda a ação e converte os erros do módulo em respostas HTTP (404 / 422)."""
    try:
        return acao()
    except NaoEncontrado as erro:
        raise HTTPException(status_code=404, detail=str(erro))
    except ValueError as erro:
        raise HTTPException(status_code=422, detail=str(erro))


def carro_publico(carro):
    """Dados do carro para a tela. Não expõe o caminho da foto no servidor, só a URL."""
    return {
        "id": carro["id"],
        "exibicao": carro["exibicao"],  # Ex.: Fiat Argo
        "marca": carro["marca"],
        "modelo": carro["modelo"],
        "nome": carro["nome"],
        "foto_url": f"/carros/{carro['id']}/foto" if carro["foto"] else None,
        "data_cadastro": carro["data_cadastro"],
    }
