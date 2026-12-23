from datetime import date, datetime
from decimal import Decimal, InvalidOperation, ROUND_HALF_UP

CENTAVOS = Decimal("0.01")


class NaoEncontrado(ValueError):
    """Erro usado quando o registro não existe (API responde 404).
    Herda de ValueError para manter o padrão da API (422 nos demais erros)."""


def tratar_texto(texto):
    """Limpa espaços extras e deixa no formato Título."""
    if texto is None:
        return ""
    # .split() separa e já ignora espaços duplicados; .join() junta com 1 espaço
    return " ".join(str(texto).split()).title()


def tratar_caminho(caminho):
    """Remove só os espaços das pontas de um caminho de arquivo."""
    if not caminho:
        return ""
    return str(caminho).strip()


def para_decimal(valor, campo="valor"):
    """Converte um valor positivo para Decimal com 2 casas decimais.
    Aceita: 150, 150.5, '150,50' e '1.234,56' (se tiver vírgula, ela vira decimal).
    """
    if isinstance(valor, Decimal):
        numero = valor
    else:
        # Tira 'R$', espaços e deixa o formato pronto pro Decimal
        texto = str(valor).strip().replace("R$", "").replace(" ", "")
        if "," in texto:
            texto = texto.replace(".", "").replace(",", ".")
        try:
            numero = Decimal(texto)
        except InvalidOperation:
            raise ValueError(f"{campo.capitalize()} inválido: {valor!r}")

    if numero <= 0:
        raise ValueError(f"{campo.capitalize()} deve ser maior que zero.")

    # Arredonda na regra comercial padrão (ROUND_HALF_UP)
    return numero.quantize(CENTAVOS, rounding=ROUND_HALF_UP)


def para_data_iso(data=None):
    """Converte data para o padrão 'AAAA-MM-DD'.
    Aceita: date/datetime, 'AAAA-MM-DD' ou 'DD/MM/AAAA'.
    Se não vier nada, assume a data de hoje.
    """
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
    """Formata um número no padrão brasileiro: R$ 1.234,56."""
    texto = f"{Decimal(valor):,.2f}"
    # Truque clássico: troca ',' e '.' usando um 'X' no meio do caminho
    return "R$ " + texto.replace(",", "X").replace(".", ",").replace("X", ".")
