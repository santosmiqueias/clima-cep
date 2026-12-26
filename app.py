from flask import Flask

def create_app():
    app = Flask(__name__)

    @app.get("/")
    def index():
        return "<h1>Clima por CEP</h1><p>Olá, Flask! </p>"

    @app.get("/saude")
    def saude():
        return {"status": "ok"}

    return app

app = create_app()
