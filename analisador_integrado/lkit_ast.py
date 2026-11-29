class No:
    __slots__ = ('tipo', 'filhos', 'valor', 'linha', 'coluna', 'tipo_sem')

    def __init__(self, tipo, filhos=None, valor=None, linha=0, coluna=0):
        self.tipo = tipo
        self.filhos = filhos if filhos is not None else []
        self.valor = valor
        self.linha = linha
        self.coluna = coluna
        self.tipo_sem = None

    def rotulo(self):
        partes = [self.tipo]
        if self.valor is not None:
            if isinstance(self.valor, tuple):
                partes.append(' '.join(str(v) for v in self.valor))
            else:
                partes.append(str(self.valor))
        if self.tipo_sem:
            partes.append(f': {self.tipo_sem}')
        return ' '.join(partes)


def desenhar(no, prefixo='', ultimo=True, raiz=True):
    if raiz:
        linhas = [no.rotulo()]
        novo_prefixo = ''
    else:
        linhas = [prefixo + ('`-- ' if ultimo else '|-- ') + no.rotulo()]
        novo_prefixo = prefixo + ('    ' if ultimo else '|   ')
    for i, filho in enumerate(no.filhos):
        linhas.extend(desenhar(filho, novo_prefixo, i == len(no.filhos) - 1, False))
    return linhas
