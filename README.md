# 🌦️ Clima por CEP

[![Testes](https://github.com/santosmiqueias/clima-cep/actions/workflows/testes.yml/badge.svg)](https://github.com/santosmiqueias/clima-cep/actions/workflows/testes.yml)
![Python](https://img.shields.io/badge/Python-3.13+-3776AB?logo=python&logoColor=white)
![Flask](https://img.shields.io/badge/Flask-3.1-000000?logo=flask&logoColor=white)
![Licença](https://img.shields.io/badge/licen%C3%A7a-MIT-green)

Digite um **CEP** e veja a **previsão do tempo dos próximos 7 dias** para a cidade, com gráfico de temperatura e chance de chuva.

![Página com a previsão de Teresina](docs/desktop.png)

## ✨ Funcionalidades

- 🔎 Busca de endereço pelo CEP (com ou sem hífen)
- 🗺️ Conversão da cidade em coordenadas, filtrando pelo estado certo (existe Teresina no Piauí e Teresina de Goiás!)
- ☀️ Destaque do dia e lista dos 7 dias, com emoji e descrição do tempo
- 📈 Gráfico com máxima, mínima e chance de chuva (Chart.js)
- ⚠️ Mensagens claras para CEP inválido, CEP inexistente e API fora do ar
- ⚡ Cache com prazos diferentes: 1 dia para o CEP, 7 dias para as coordenadas e 30 minutos para a previsão
- 📱 Layout responsivo

<img src="docs/celular.png" alt="Versão para celular" width="300">

## 🔗 Como funciona
```
CEP
 → BrasilAPI ............... cidade e estado
 → Open-Meteo Geocoding .... latitude e longitude
 → Open-Meteo Forecast ..... previsão de 7 dias
```

Nenhuma das APIs precisa de chave de acesso.

## 🛠️ Tecnologias

- **Python** + **Flask** (application factory e templates Jinja)
- **requests** para chamar as APIs
- **Chart.js** para o gráfico
- **pytest** + `unittest.mock` para os testes
- **GitHub Actions** para rodar os testes a cada push

## ▶️ Como rodar

```bash
git clone https://github.com/santosmiqueias/clima-cep.git
cd clima-cep
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
flask --app app run --debug --port 5001
```

Abra http://127.0.0.1:5001 e teste com o CEP `64000-040` ou `01310-100`.

## 🧪 Testes

```bash
pip install -r requirements-dev.txt
pytest -v
```

São 29 testes. Todas as chamadas às APIs são simuladas com mocks, então os testes rodam **sem internet** e em menos de 1 segundo. Eles cobrem:

- os casos de erro (CEP inválido, inexistente, API fora do ar, resposta inesperada)
- o filtro por estado no geocoding
- a falha parcial (o endereço continua na tela quando só a previsão falha)
- a proteção contra XSS (HTML vindo da API é escapado)
- o cache, inclusive a expiração, usando um relógio falso

## 📁 Estrutura

```
clima-cep/
├── app.py              # rotas do Flask
├── servicos.py         # chamadas às APIs e regras de negócio
├── cache.py            # cache em memória com prazo de validade
├── templates/
│   └── index.html
├── static/
│   ├── style.css
│   └── grafico.js
└── tests/
    ├── conftest.py     # fixtures
    ├── dados_falsos.py # respostas falsas das APIs
    ├── test_app.py
    ├── test_cache.py
    └── test_servicos.py
```

## 📚 O que aprendi

- Consumir APIs REST com `requests`: parâmetros, timeout, User-Agent e códigos de status
- Tratar erros com uma hierarquia de exceções própria, cada uma com o seu status HTTP
- Passar dados do Python para o JavaScript com segurança (`tojson`)
- Testar código que depende de APIs com mocks, fixtures e `parametrize`
- Implementar um cache com prazo de validade e testar a expiração sem esperar
- Configurar integração contínua com GitHub Actions

## 🙏 Dados

- [BrasilAPI](https://brasilapi.com.br): CEP
- [Open-Meteo](https://open-meteo.com): geocoding e previsão do tempo

## 📄 Licença

[MIT](LICENSE)