from flask import Flask, render_template, request

from servicos import buscar_cep, limpar_cep


def create_app():
    app = Flask(__name__)

    @app.get("/")
    def index():
        cep = request.args.get("cep", "")
        endereco = None

        if cep:
            endereco = buscar_cep(limpar_cep(cep))

        return render_template("index.html", cep=cep, endereco=endereco)

    @app.get("/saude")
    def saude():
        return {"status": "ok"}

    @app.get("/sobre")
    def sobre():
        return {"app": "clima-cep", "versao": "0.1.0"}

    return app


app = create_app()