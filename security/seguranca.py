"""Autenticação por token assinado (sem dependências externas).

/login devolve um token; as rotas protegidas exigem  Authorization: Bearer <token>.
O token carrega o id do usuário e a validade, e é assinado com HMAC-SHA256: não dá para
forjar nem trocar o dono sem conhecer NEXUS_SECRET_KEY.

IMPORTANTE: defina a variável de ambiente NEXUS_SECRET_KEY no servidor (ex.: Render) com
um texto longo e aleatório. Sem ela, um segredo temporário é gerado a cada inicialização
e todos os logins caem quando o servidor reinicia.
"""
import base64
import hashlib
import hmac
import json
import os
import secrets
import time
from typing import Optional

from fastapi import Header, HTTPException, Query

from database.bancodados import conectar

DURACAO_TOKEN = 60 * 60 * 24 * 30  # 30 dias

_segredo_texto = os.environ.get("NEXUS_SECRET_KEY")
if not _segredo_texto:
    _segredo_texto = secrets.token_urlsafe(48)
    print("AVISO: NEXUS_SECRET_KEY não definida. Usando segredo temporário (logins caem ao reiniciar).")
_SEGREDO = _segredo_texto.encode()


def _b64(dados: bytes) -> str:
    return base64.urlsafe_b64encode(dados).rstrip(b"=").decode()


def _desb64(texto: str) -> bytes:
    return base64.urlsafe_b64decode(texto + "=" * (-len(texto) % 4))


def _assinar(corpo: str) -> str:
    return _b64(hmac.new(_SEGREDO, corpo.encode(), hashlib.sha256).digest())


def criar_token(usuario_id: int) -> str:
    corpo = _b64(json.dumps({"sub": usuario_id, "exp": int(time.time()) + DURACAO_TOKEN}).encode())
    return f"{corpo}.{_assinar(corpo)}"


def ler_token(token: str) -> Optional[int]:
    """Devolve o id do usuário se o token for válido e não estiver vencido; senão None."""
    try:
        corpo, assinatura = token.split(".")
        if not hmac.compare_digest(assinatura, _assinar(corpo)):
            return None
        dados = json.loads(_desb64(corpo))
        if dados["exp"] < time.time():
            return None
        return int(dados["sub"])
    except (ValueError, KeyError, TypeError, AttributeError):
        return None


def _nao_autorizado():
    return HTTPException(
        status_code=401,
        detail="Sessão inválida ou expirada. Faça login novamente.",
        headers={"WWW-Authenticate": "Bearer"},
    )


def _validar(token: Optional[str]) -> int:
    usuario_id = ler_token(token) if token else None
    if usuario_id is None:
        raise _nao_autorizado()
    conn = conectar(row=False)
    try:
        existe = conn.execute("SELECT 1 FROM usuarios WHERE id = ?", (usuario_id,)).fetchone()
    finally:
        conn.close()
    if not existe:  # conta excluída: o token antigo deixa de valer
        raise _nao_autorizado()
    return usuario_id


def usuario_atual(authorization: Optional[str] = Header(None)) -> int:
    """Dependência do FastAPI: devolve o id do usuário logado ou responde 401."""
    esquema, _, token = (authorization or "").partition(" ")
    return _validar(token if esquema.lower() == "bearer" else None)


def usuario_atual_foto(authorization: Optional[str] = Header(None), token: Optional[str] = Query(None)) -> int:
    """Igual à anterior, mas também aceita ?token=... — só para a foto, porque a tag <img> não envia cabeçalhos."""
    esquema, _, do_cabecalho = (authorization or "").partition(" ")
    return _validar(do_cabecalho if esquema.lower() == "bearer" else token)
