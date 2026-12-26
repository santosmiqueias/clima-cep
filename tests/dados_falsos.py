from unittest import mock


def resposta_falsa(status, dados=None):
    resposta = mock.Mock(status_code=status)
    resposta.json.return_value = dados
    return resposta


CEP_TERESINA = {
    "cep": "64000040",
    "state": "PI",
    "city": "Teresina",
    "neighborhood": "Centro",
    "street": "Praça da Liberdade",
}

GEO_TERESINA = {
    "results": [
        {"name": "Teresina de Goiás", "admin1": "Goiás", "latitude": -13.78, "longitude": -47.27},
        {"name": "Teresina", "admin1": "Piauí", "latitude": -5.09, "longitude": -42.80},
    ]
}

PREVISAO = {
    "daily": {
        "time": ["2026-12-26", "2026-12-27"],
        "weather_code": [81, 3],
        "temperature_2m_max": [38.4, 36.6],
        "temperature_2m_min": [25.2, 24.9],
        "precipitation_probability_max": [76, None],
    }
}