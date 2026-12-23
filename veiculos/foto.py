from pathlib import Path

from .utils import tratar_caminho
from .veiculo import buscar_carro

PASTA_FOTOS = Path(__file__).resolve().parent / "dados" / "fotos"
EXTENSOES_PERMITIDAS = {".jpg", ".jpeg", ".png", ".webp"}
TAMANHO_MAXIMO = 5 * 1024 * 1024  # 5 MB


def _parece_imagem(conteudo):
    """Confere o conteúdo (JPEG, PNG ou WEBP), não só a extensão do nome."""
    return (
        conteudo.startswith(b"\xff\xd8\xff")
        or conteudo.startswith(b"\x89PNG\r\n\x1a\n")
        or (conteudo[:4] == b"RIFF" and conteudo[8:12] == b"WEBP")
    )


def _dentro_da_pasta(caminho, pasta):
    try:
        Path(caminho).resolve().relative_to(Path(pasta).resolve())
        return True
    except ValueError:
        return False


def apagar_arquivo_foto(caminho, pasta_fotos=None):
    """Apaga o arquivo só se ele estiver dentro da pasta de fotos do módulo."""
    if not caminho:
        return
    pasta = Path(pasta_fotos) if pasta_fotos else PASTA_FOTOS
    arquivo = Path(caminho)
    if _dentro_da_pasta(arquivo, pasta) and arquivo.is_file():
        arquivo.unlink()


def salvar_foto(conn, usuario_id, carro_id, conteudo, nome_arquivo, pasta_fotos=None):
    """Grava a foto do carro (bytes) e guarda o caminho no cadastro. Retorna o caminho salvo."""
    carro = buscar_carro(conn, carro_id, usuario_id)  # garante que o carro existe e é do usuário
    extensao = Path(tratar_caminho(nome_arquivo)).suffix.lower()
    if extensao not in EXTENSOES_PERMITIDAS:
        raise ValueError("Formato de foto não aceito. Use JPG, PNG ou WEBP.")
    if not conteudo or len(conteudo) > TAMANHO_MAXIMO:
        raise ValueError("Foto vazia ou maior que 5 MB.")
    if not _parece_imagem(conteudo):
        raise ValueError("O arquivo enviado não é uma imagem válida.")

    pasta = Path(pasta_fotos) if pasta_fotos else PASTA_FOTOS
    pasta.mkdir(parents=True, exist_ok=True)
    destino = pasta / f"carro_{carro_id}{extensao}"  # nome gerado: ignora o nome enviado
    destino.write_bytes(conteudo)

    antiga = carro["foto"]
    if antiga and Path(antiga).resolve() != destino.resolve():
        apagar_arquivo_foto(antiga, pasta)  # troca de formato (ex.: jpg -> png)

    conn.execute("UPDATE carros SET foto = ? WHERE id = ? AND usuario_id = ?", (str(destino), carro_id, usuario_id))
    conn.commit()
    return str(destino)