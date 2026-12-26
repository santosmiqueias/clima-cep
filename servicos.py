import unicodedata
from datetime import date

import requests

from cache import Cache

USER_AGENT = "clima-cep/0.1 (projeto de estudo)"
URL_CEP = "https://brasilapi.com.br/api/cep/v1/{cep}"
URL_GEOCODING = "https://geocoding-api.open-meteo.com/v1/search"
URL_PREVISAO = "https://api.open-meteo.com/v1/forecast"
TIMEOUT = 5

ESTADOS = {
    "AC": "Acre", "AL": "Alagoas", "AP": "Amapá", "AM": "Amazonas",
    "BA": "Bahia", "CE": "Ceará", "DF": "Distrito Federal",
    "ES": "Espírito Santo", "GO": "Goiás", "MA": "Maranhão",
    "MT": "Mato Grosso", "MS": "Mato Grosso do Sul", "MG": "Minas Gerais",
    "PA": "Pará", "PB": "Paraíba", "PR": "Paraná", "PE": "Pernambuco",
    "PI": "Piauí", "RJ": "Rio de Janeiro", "RN": "Rio Grande do Norte",
    "RS": "Rio Grande do Sul", "RO": "Rondônia", "RR": "Roraima",
    "SC": "Santa Catarina", "SP": "São Paulo", "SE": "Sergipe",
    "TO": "Tocantins",
}

TEMPO = {
    0: ("☀️", "Céu limpo"),
    1: ("🌤️", "Poucas nuvens"),
    2: ("⛅", "Parcialmente nublado"),
    3: ("☁️", "Nublado"),
    45: ("🌫️", "Neblina"),
    48: ("🌫️", "Neblina"),
    51: ("🌦️", "Garoa fraca"),
    53: ("🌦️", "Garoa"),
    55: ("🌦️", "Garoa forte"),
    61: ("🌧️", "Chuva fraca"),
    63: ("🌧️", "Chuva"),
    65: ("🌧️", "Chuva forte"),
    80: ("🌦️", "Pancadas de chuva"),
    81: ("🌧️", "Pancadas de chuva"),
    82: ("⛈️", "Pancadas fortes"),
    95: ("⛈️", "Trovoada"),
    96: ("⛈️", "Trovoada com granizo"),
    99: ("⛈️", "Trovoada com granizo"),
}

DIAS_DA_SEMANA = ["seg", "ter", "qua", "qui", "sex", "sáb", "dom"]

UM_MINUTO = 60
UMA_HORA = 60 * UM_MINUTO
UM_DIA = UMA_HORA

cache_cep = Cache(validade=UM_DIA)
cache_coordenadas = Cache(validade=7 * UM_DIA)
cache_previsao = Cache(validade=30 * UM_MINUTO)

class ErroCep(Exception):
    status = 500


class CepInvalido(ErroCep):
    status = 400


class CepNaoEncontrado(ErroCep):
    status = 404


class CidadeNaoEncontrada(ErroCep):
    status = 404


class ServicoIndisponivel(ErroCep):
    status = 503


def limpar_cep(texto):
    return "".join(c for c in texto if c.isdigit())


def sem_acento(texto):
    decomposto = unicodedata.normalize("NFD", texto)
    return "".join(c for c in decomposto if not unicodedata.combining(c)).lower()


def formatar_dia(data_iso):
    dia = date.fromisoformat(data_iso)
    return f"{DIAS_DA_SEMANA[dia.weekday()]} {dia:%d/%m}"


def chamar_api(url, params=None):
    try:
        return requests.get(
            url,
            params=params,
            headers={"User-Agent": USER_AGENT},
            timeout=TIMEOUT,
        )
    except requests.RequestException as erro:
        raise ServicoIndisponivel(
            "Um serviço externo não respondeu. Tente de novo em instantes."
        ) from erro


def buscar_cep(texto):
    cep = limpar_cep(texto)
    if len(cep) != 8:
        raise CepInvalido("Digite os 8 números do CEP.")

    guardado = cache_cep.pegar(cep)
    if guardado:
        return guardado

    resposta = chamar_api(URL_CEP.format(cep=cep))

    if resposta.status_code == 404:
        raise CepNaoEncontrado(f"Não encontramos o CEP {cep}.")
    if resposta.status_code == 400:
        raise CepInvalido("Digite os 8 números do CEP.")
    if resposta.status_code != 200:
        raise ServicoIndisponivel(
            f"O serviço de CEP está com problemas (erro {resposta.status_code})."
        )

    try:
        dados = resposta.json()
        endereco = {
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

    cache_cep.guardar(cep, endereco)
    return endereco

def buscar_coordenadas(cidade, estado):
    chave = (cidade, estado)
    guardado = cache_coordenadas.pegar(chave)
    if guardado:
        return guardado

    resposta = chamar_api(
        URL_GEOCODING,
        {"name": cidade, "count": 10, "language": "pt", "countryCode": "BR"}
    )
    if resposta.status_code != 200:
        raise ServicoIndisponivel("O serviço de mapas está com problemas.")

    try:
        resultados = resposta.json().get("results", [])
    except ValueError as erro:
        raise ServicoIndisponivel("O serviço de mapas respondeu algo inesperado.") from erro

    nome_do_estado = sem_acento(ESTADOS.get(estado, ""))
    for lugar in resultados:
        if sem_acento(lugar.get("admin1", "")) == nome_do_estado:
            coordenadas = (lugar["latitude"], lugar["longitude"])
            cache_coordenadas.guardar(chave, coordenadas)
            return coordenadas

    raise CidadeNaoEncontrada(f"Não encontramos a previsão para {cidade} – {estado}.")
    

def buscar_previsao(latitude, longitude):
    chave = (latitude, longitude)
    guardado = cache_previsao.pegar(chave)
    if guardado:
        return guardado

    resposta = chamar_api(
        URL_PREVISAO,
        {
            "latitude": latitude,
            "longitude": longitude,
            "daily": "weather_code,temperature_2m_max,temperature_2m_min,"
                     "precipitation_probability_max",
            "timezone": "auto",
        },
    )
    if resposta.status_code != 200:
        raise ServicoIndisponivel("O serviço de previsão está com problemas.")

    try:
        diario = resposta.json()["daily"]
        dias = []
        for data, codigo, maxima, minima, chuva in zip(
            diario["time"],
            diario["weather_code"],
            diario["temperature_2m_max"],
            diario["temperature_2m_min"],
            diario["precipitation_probability_max"],
        ):
            emoji, descricao = TEMPO.get(codigo, ("🌡️", "Tempo instável"))
            dias.append({
                "dia": formatar_dia(data),
                "emoji": emoji,
                "descricao": descricao,
                "maxima": round(maxima),
                "minima": round(minima),
                "chuva": chuva,
            })
    except (ValueError, KeyError, TypeError) as erro:
        raise ServicoIndisponivel(
            "O serviço de previsão respondeu algo inesperado."
        ) from erro

    cache_previsao.guardar(chave, dias)
    return dias