from dataclasses import dataclass


@dataclass(frozen=True)
class Ocorrencia:
    categoria: str
    linha: int
    coluna: int
    mensagem: str


class Relatorio:
    def __init__(self, texto=''):
        self.texto = texto
        self.ocorrencias = []

    def posicao(self, lexpos):
        linha = self.texto.count('\n', 0, lexpos) + 1
        coluna = lexpos - self.texto.rfind('\n', 0, lexpos)
        return linha, coluna

    def fim(self):
        linhas = self.texto.split('\n')
        return len(linhas), len(linhas[-1]) + 1

    def registrar(self, categoria, linha, coluna, mensagem):
        self.ocorrencias.append(Ocorrencia(categoria, linha, coluna, mensagem))

    def contar(self, categoria):
        return sum(1 for o in self.ocorrencias if o.categoria == categoria)

    @property
    def erros(self):
        return sorted((o for o in self.ocorrencias if o.categoria != 'AVISO'),
                      key=lambda o: (o.linha, o.coluna))

    @property
    def avisos(self):
        return sorted((o for o in self.ocorrencias if o.categoria == 'AVISO'),
                      key=lambda o: (o.linha, o.coluna))
