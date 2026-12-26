import time


class Cache:
    def __init__(self, validade, maximo=1000, relogio=time.monotonic):
        self.validade = validade
        self.maximo = maximo
        self.relogio = relogio
        self.dados = {}

    def pegar(self, chave):
        item = self.dados.get(chave)
        if item is None:
            return None

        valor, expira_em = item
        if self.relogio() >= expira_em:
            del self.dados[chave]
            return None
        return valor

    def guardar(self, chave, valor):
        if chave not in self.dados and len(self.dados) >= self.maximo:
            mais_antiga = next(iter(self.dados))
            del self.dados[mais_antiga]
        self.dados[chave] = (valor, self.relogio() + self.validade)

    def limpar(self):
        self.dados.clear()