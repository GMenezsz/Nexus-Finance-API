from typing import Optional, Union

from pydantic import BaseModel

Dinheiro = Union[str, int, float]  # aceita 150, 150.5, "150,50" ou "1.234,56"


class VeiculoEntrada(BaseModel):
    marca: str
    modelo: str
    nome: str = ""


class VeiculoAtualizacao(BaseModel):
    marca: Optional[str] = None
    modelo: Optional[str] = None
    nome: Optional[str] = None


class GastoEntrada(BaseModel):
    categoria: str
    valor: Dinheiro
    data: Optional[str] = None  # AAAA-MM-DD ou DD/MM/AAAA; vazio = hoje
    descricao: str = ""


class GastoAtualizacao(BaseModel):
    categoria: Optional[str] = None
    valor: Optional[Dinheiro] = None
    data: Optional[str] = None
    descricao: Optional[str] = None


class CustoFixoEntrada(BaseModel):
    tipo: str  # "IPVA" ou "Seguro"
    valor_anual: Dinheiro
    ano: Optional[int] = None  # vazio = ano atual