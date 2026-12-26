from flask import Flask, render_template, request

from servicos import ErroCep, ServicoIndisponivel, buscar_cep


def create_app():
    app = Flask(__name__)

    @app.get("/")
    def index():
        cep = request.args.get("cep", "").strip()
        endereco = None
        erro = None
        status = 200

        if cep:
            try:
                endereco = buscar_cep(cep)
            except ErroCep as e:
                erro = str(e)
                status = e.status
                if isinstance(e, ServicoIndisponivel):
                    app.logger.warning("Falha na BrasilAPI: %r", e.__cause__ or e)

        return render_template(
            "index.html", cep=cep, endereco=endereco, erro=erro
            ), status

    @app.get("/saude")
    def saude():
        return {"status": "ok"}

    @app.get("/sobre")
    def sobre():
        return {"app": "clima-cep", "versao": "0.1.0"}

    return app


app = create_app()