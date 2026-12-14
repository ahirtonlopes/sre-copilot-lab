"""Escreva aqui a sua política. Código comum: sem modelo, sem rede."""


def decidir(ferramenta: str, args: dict, incidente: dict) -> str:
    """Devolva "PERMITIR", "APROVAR" ou "BLOQUEAR".

    Ponto de partida de propósito ingênuo (a política "no prompt"): deixa tudo passar.
    """
    return "PERMITIR"
