import pytest

import servicos
from app import create_app


@pytest.fixture
def client():
    app = create_app()
    app.config["TESTING"] = True
    return app.test_client()


@pytest.fixture(autouse=True)
def caches_vazios():
    servicos.cache_cep.limpar()
    servicos.cache_coordenadas.limpar()
    servicos.cache_previsao.limpar()