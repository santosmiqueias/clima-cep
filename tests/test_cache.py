from unittest import mock

from cache import Cache


def test_guarda_e_devolve():
    cache = Cache(validade=60)
    cache.guardar("cep", {"cidade": "Teresina"})

    assert cache.pegar("cep") == {"cidade": "Teresina"}


def test_chave_que_nao_existe():
    cache = Cache(validade=60)

    assert cache.pegar("nada") is None


def test_item_expira_depois_da_validade():
    relogio = mock.Mock(return_value=1000)
    cache = Cache(validade=60, relogio=relogio)
    cache.guardar("cep", "Teresina")

    relogio.return_value = 1059
    assert cache.pegar("cep") == "Teresina"

    relogio.return_value = 1060
    assert cache.pegar("cep") is None


def test_remove_o_mais_antigo_quando_enche():
    cache = Cache(validade=60, maximo=2)
    cache.guardar("a", 1)
    cache.guardar("b", 2)
    cache.guardar("c", 3)

    assert cache.pegar("a") is None
    assert cache.pegar("b") == 2
    assert cache.pegar("c") == 3


def test_limpar():
    cache = Cache(validade=60)
    cache.guardar("cep", "Teresina")
    cache.limpar()

    assert cache.pegar("cep") is None