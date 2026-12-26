import requests

USER_AGENT = "clima-cep/0.1 (projeto de estudo)"
URL_CEP = "https://brasilapi.com.br/api/cep/v1/{cep}"
TIMEOUT = 5


class ErroCep(Exception):
    status = 500


class CepInvalido(ErroCep):
    status = 400


class CepNaoEncontrado(ErroCep):
    status = 404


class ServicoIndisponivel(ErroCep):
    status = 503


def limpar_cep(texto):
    return "".join(c for c in texto if c.isdigit())

def buscar_cep(texto):
    cep = limpar_cep(texto)
    if len(cep) != 8:
        raise CepInvalido("Digite os 8 números do CEP.")

    try:
        resposta = requests.get(
            URL_CEP.format(cep=cep),
            headers={"User-Agent": USER_AGENT},
            timeout=TIMEOUT,
        )
    except requests.RequestException as erro:
        raise ServicoIndisponivel(
            "O serviço de CEP não respondeu. Tente de novo em instantes."
        ) from erro

    if resposta.status_code == 404:
        raise CepNaoEncontrado(f"Não encontramos o CEP {cep}.")
    if resposta.status_code == 400:
        raise CepNaoEncontrado(f"Digite os 8 números do CEP.")
    if resposta.status_code != 200:
        raise ServicoIndisponivel(
            f"O serviço de CEP está com problemas (erro {resposta.status_code})."
        )

    try:
        dados = resposta.json()
        return { 
            "cep": dados["cep"],
            "estado": dados["state"],
            "cidade": dados["city"],
           "bairro": dados.get("neighborhood") or "",
            "rua": dados.get("street") or "",
        }
    except (ValueError, KeyError) as erro:
        raise ServicoIndisponivel(
            "O serviço de CEP respondeu algo inesperado."
        ) from erro