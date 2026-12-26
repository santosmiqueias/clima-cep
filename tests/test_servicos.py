from unittest import mock

import pytest
import requests

from dados_falsos import CEP_TERESINA, GEO_TERESINA, PREVISAO, resposta_falsa
from servicos import (
    CepInvalido,
    CepNaoEncontrado,
    CidadeNaoEncontrada,
    ServicoIndisponivel,
    buscar_cep,
    buscar_coordenadas,
    buscar_previsao,
    formatar_dia,
    limpar_cep,
    sem_acento,
)


@pytest.mark.parametrize(
    "texto, esperado",
    [
        ("64000-040", "64000040"),
        ("64.000-040", "64000040"),
        (" 64000040 ", "64000040"),
        ("abcdefgh", ""),
    ],
)
def test_limpar_cep(texto, esperado):
    assert limpar_cep(texto) == esperado


def test_sem_acento():
    assert sem_acento("Piauí") == "piaui"
    assert sem_acento("SÃO PAULO") == "sao paulo"


def test_formatar_dia():
    assert formatar_dia("2026-12-26") == "sáb 26/12"
    assert formatar_dia("2027-01-01") == "sex 01/01"


@mock.patch("servicos.requests.get")
def test_cep_invalido_nem_chama_a_api(falso_get):
    with pytest.raises(CepInvalido):
        buscar_cep("123")
    falso_get.assert_not_called()


@mock.patch("servicos.requests.get")
def test_cep_encontrado(falso_get):
    falso_get.return_value = resposta_falsa(200, CEP_TERESINA)

    endereco = buscar_cep("64000-040")

    assert endereco == {
        "cep": "64000040",
        "estado": "PI",
        "cidade": "Teresina",
        "bairro": "Centro",
        "rua": "Praça da Liberdade",
    }
    url_chamada = falso_get.call_args.args[0]
    assert url_chamada.endswith("/64000040")


@pytest.mark.parametrize(
    "status, erro_esperado",
    [
        (404, CepNaoEncontrado),
        (400, CepInvalido),
        (500, ServicoIndisponivel),
    ],
)
@mock.patch("servicos.requests.get")
def test_cep_com_erro_da_api(falso_get, status, erro_esperado):
    falso_get.return_value = resposta_falsa(status)
    with pytest.raises(erro_esperado):
        buscar_cep("64000040")


@mock.patch("servicos.requests.get", side_effect=requests.Timeout)
def test_cep_com_api_fora_do_ar(falso_get):
    with pytest.raises(ServicoIndisponivel):
        buscar_cep("64000040")


@mock.patch("servicos.requests.get")
def test_cep_com_resposta_estranha(falso_get):
    falso_get.return_value = resposta_falsa(200, {"mensagem": "oi"})
    with pytest.raises(ServicoIndisponivel):
        buscar_cep("64000040")


@mock.patch("servicos.requests.get")
def test_coordenadas_filtra_pelo_estado(falso_get):
    falso_get.return_value = resposta_falsa(200, GEO_TERESINA)

    assert buscar_coordenadas("Teresina", "PI") == (-5.09, -42.80)


@mock.patch("servicos.requests.get")
def test_coordenadas_sem_resultado(falso_get):
    falso_get.return_value = resposta_falsa(200, {})
    with pytest.raises(CidadeNaoEncontrada):
        buscar_coordenadas("Cidade Inventada", "PI")


@mock.patch("servicos.requests.get")
def test_previsao_monta_os_dias(falso_get):
    falso_get.return_value = resposta_falsa(200, PREVISAO)

    dias = buscar_previsao(-5.09, -42.80)

    assert len(dias) == 2
    assert dias[0] == {
        "dia": "sáb 26/12",
        "emoji": "🌧️",
        "descricao": "Pancadas de chuva",
        "maxima": 38,
        "minima": 25,
        "chuva": 76,
    }
    assert dias[1]["descricao"] == "Nublado"
    assert dias[1]["chuva"] is None