from unittest import mock

import requests

from dados_falsos import CEP_TERESINA, GEO_TERESINA, PREVISAO, resposta_falsa


def apis_funcionando(url, **kwargs):
    if "brasilapi" in url:
        return resposta_falsa(200, CEP_TERESINA)
    if "geocoding" in url:
        return resposta_falsa(200, GEO_TERESINA)
    return resposta_falsa(200, PREVISAO)


def previsao_fora_do_ar(url, **kwargs):
    if "api.open-meteo.com" in url:
        raise requests.ConnectionError
    return apis_funcionando(url, **kwargs)


def test_pagina_inicial(client):
    resposta = client.get("/")

    assert resposta.status_code == 200
    assert "Clima por CEP" in resposta.text
    assert 'class="erro"' not in resposta.text


def test_saude(client):
    resposta = client.get("/saude")

    assert resposta.status_code == 200
    assert resposta.json == {"status": "ok"}


def test_cep_invalido(client):
    resposta = client.get("/?cep=123")

    assert resposta.status_code == 400
    assert "Digite os 8 números do CEP." in resposta.text


@mock.patch("servicos.requests.get", side_effect=apis_funcionando)
def test_busca_completa(falso_get, client):
    resposta = client.get("/?cep=64000-040")

    assert resposta.status_code == 200
    assert "Teresina – PI" in resposta.text
    assert "sáb 26/12" in resposta.text
    assert 'id="dados-previsao"' in resposta.text
    assert falso_get.call_count == 3


@mock.patch("servicos.requests.get", side_effect=previsao_fora_do_ar)
def test_previsao_fora_do_ar_mantem_o_endereco(falso_get, client):
    resposta = client.get("/?cep=64000-040")

    assert resposta.status_code == 503
    assert "Teresina – PI" in resposta.text
    assert "Um serviço externo não respondeu" in resposta.text
    assert 'id="grafico"' not in resposta.text


@mock.patch("servicos.requests.get")
def test_html_da_api_e_escapado(falso_get, client):
    cep_malicioso = dict(CEP_TERESINA, city="<script>alert(1)</script>")
    falso_get.return_value = resposta_falsa(200, cep_malicioso)

    resposta = client.get("/?cep=64000-040")

    assert "<script>alert(1)</script>" not in resposta.text
    assert "&lt;script&gt;alert(1)&lt;/script&gt;" in resposta.text


@mock.patch("servicos.requests.get", side_effect=apis_funcionando)
def test_segunda_busca_usa_o_cache(falso_get, client):
    client.get("/?cep=64000-040")
    assert falso_get.call_count == 3

    resposta = client.get("/?cep=64000040")

    assert resposta.status_code == 200
    assert "Teresina – PI" in resposta.text
    assert falso_get.call_count == 3


@mock.patch("servicos.requests.get")
def test_erro_nao_fica_no_cache(falso_get, client):
    falso_get.side_effect = requests.ConnectionError
    assert client.get("/?cep=64000-040").status_code == 503

    falso_get.side_effect = apis_funcionando
    assert client.get("/?cep=64000-040").status_code == 200