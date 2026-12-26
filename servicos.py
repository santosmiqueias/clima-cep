import requests

USER_AGENT = "clima-cep/0.1 (projeto de estudo)"
URL_CEP = "https://brasilapi.com.br/api/cep/v1/{cep}"


def limpar_cep(texto):
    return "".join(c for c in texto if c.isdigit())

def buscar_cep(cep):
    resposta = requests.get(
        URL_CEP.format(cep=cep),
        headers={"User-Agent": USER_AGENT},
        timeout=5,
    )
    resposta.raise_for_status()
    dados = resposta.json()

    return {
        "cep": dados["cep"],
        "estado": dados["state"],
        "cidade": dados["city"],
        "bairro": dados.get("neighborhood") or "",
        "rua": dados.get("street") or "",
    }