from datetime import date, datetime
from decimal import Decimal, InvalidOperation, ROUND_HALF_UP

CENTAVOS = Decimal("0.01")


class NaoEncontrado(ValueError):
    """Registro inexistente (a API responde 404). Herda de ValueError, que a API responde como 422."""


def tratar_texto(texto):
    """strip + title, também colapsando espaços repetidos. Ex.: '  fiat   ARGO ' -> 'Fiat Argo'."""
    if texto is None:
        return ""
    return " ".join(str(texto).split()).title()


def tratar_caminho(caminho):
    """Só strip: caminho de arquivo não pode ser alterado com title()."""
    return str(caminho).strip() if caminho else ""


def para_decimal(valor, campo="valor"):
    """Converte para Decimal positivo com 2 casas.
    Aceita 150, 150.5, '150,50' e '1.234,56' (vírgula = decimal quando presente)."""
    if isinstance(valor, Decimal):
        numero = valor
    else:
        texto = str(valor).strip().replace("R$", "").replace(" ", "")
        if "," in texto:
            texto = texto.replace(".", "").replace(",", ".")
        try:
            numero = Decimal(texto)
        except InvalidOperation:
            raise ValueError(f"{campo.capitalize()} inválido: {valor!r}")
    if numero <= 0:
        raise ValueError(f"{campo.capitalize()} deve ser maior que zero.")
    return numero.quantize(CENTAVOS, rounding=ROUND_HALF_UP)


def para_data_iso(data=None):
    """Retorna 'AAAA-MM-DD'. Aceita date, 'AAAA-MM-DD' ou 'DD/MM/AAAA'. Sem data = hoje."""
    if data is None or str(data).strip() == "":
        return date.today().isoformat()
    if isinstance(data, (date, datetime)):
        return data.strftime("%Y-%m-%d")
    texto = str(data).strip()
    for formato in ("%Y-%m-%d", "%d/%m/%Y"):
        try:
            return datetime.strptime(texto, formato).strftime("%Y-%m-%d")
        except ValueError:
            continue
    raise ValueError(f"Data inválida: {data!r}. Use AAAA-MM-DD ou DD/MM/AAAA.")


def formatar_brl(valor):
    texto = f"{Decimal(valor):,.2f}"
    return "R$ " + texto.replace(",", "X").replace(".", ",").replace("X", ".")
