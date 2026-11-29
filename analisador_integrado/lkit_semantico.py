class Simbolo:
    __slots__ = ('nome', 'tipo', 'linha', 'coluna', 'escopo', 'nivel', 'inicializado', 'usos', 'obs')

    def __init__(self, nome, tipo, linha, coluna, escopo, nivel, inicializado, obs=''):
        self.nome = nome
        self.tipo = tipo
        self.linha = linha
        self.coluna = coluna
        self.escopo = escopo
        self.nivel = nivel
        self.inicializado = inicializado
        self.usos = 0
        self.obs = obs


class TabelaSimbolos:
    def __init__(self):
        self.pilha = []
        self.todos = []

    def abrir(self, rotulo):
        self.pilha.append((rotulo, {}))

    def fechar(self):
        return list(self.pilha.pop()[1].values())

    def local(self, nome):
        return self.pilha[-1][1].get(nome)

    def buscar(self, nome):
        for _, simbolos in reversed(self.pilha):
            if nome in simbolos:
                return simbolos[nome]
        return None

    def declarar(self, nome, tipo, linha, coluna, inicializado, obs=''):
        rotulo, simbolos = self.pilha[-1]
        simbolo = Simbolo(nome, tipo, linha, coluna, rotulo, len(self.pilha) - 1, inicializado, obs)
        simbolos[nome] = simbolo
        self.todos.append(simbolo)
        return simbolo


OPS_ARITMETICOS = {'+', '-', '*', '/', '%'}
OPS_RELACIONAIS = {'<', '>', '<=', '>='}
OPS_IGUALDADE = {'==', '!='}
OPS_LOGICOS = {'&&', '||'}


def texto_kit(no):
    if no.tipo == 'Kit':
        return f"({texto_kit(no.filhos[0])})"
    if no.tipo == 'KitSoma':
        return f"({texto_kit(no.filhos[0])}+{texto_kit(no.filhos[1])})"
    return str(no.valor)


def profundidade_kit(no):
    if no.tipo in ('Kit', 'KitSoma'):
        return 1 + max(profundidade_kit(f) for f in no.filhos)
    return 0


def folhas_kit(no):
    if no.tipo in ('Kit', 'KitSoma'):
        return [f for filho in no.filhos for f in folhas_kit(filho)]
    return [no]


class AnalisadorSemantico:
    def __init__(self, relatorio):
        self.relatorio = relatorio
        self.tabela = TabelaSimbolos()

    def analisar(self, raiz):
        self.tabela.abrir('global')
        for filho in raiz.filhos:
            self.visitar(filho)
        self._fechar_escopo()
        return self.tabela

    def _erro(self, no, mensagem):
        self.relatorio.registrar('SEMANTICO', no.linha, no.coluna, mensagem)

    def _fechar_escopo(self):
        for simbolo in self.tabela.fechar():
            if simbolo.usos == 0:
                self.relatorio.registrar(
                    'AVISO', simbolo.linha, simbolo.coluna,
                    f"variavel '{simbolo.nome}' declarada mas nunca utilizada")

    def visitar(self, no):
        tipo = getattr(self, 'v_' + no.tipo)(no)
        if tipo:
            no.tipo_sem = tipo
        return tipo

    def _bloco(self, no, rotulo):
        self.tabela.abrir(rotulo)
        for filho in no.filhos:
            self.visitar(filho)
        self._fechar_escopo()

    def _condicao(self, no, construcao):
        tipo = self.visitar(no)
        if tipo not in (None, 'bool'):
            self._erro(no, f"condicao do '{construcao}' deve ser bool, obtido {tipo}")

    def _declarar(self, no, tipo, nome, inicializado, obs=''):
        existente = self.tabela.local(nome)
        if existente is not None:
            self._erro(no, f"variavel '{nome}' ja declarada neste escopo (linha {existente.linha})")
            return None
        return self.tabela.declarar(nome, tipo, no.linha, no.coluna, inicializado, obs)

    def v_Programa(self, no):
        for filho in no.filhos:
            self.visitar(filho)

    def v_Bloco(self, no):
        self._bloco(no, f"bloco@L{no.linha}")

    def v_Decl(self, no):
        tipo, nome = no.valor
        if no.filhos:
            obtido = self.visitar(no.filhos[0])
            if obtido not in (None, tipo):
                self._erro(no, f"tipo incompativel na declaracao de '{nome}': esperado {tipo}, obtido {obtido}")
        self._declarar(no, tipo, nome, bool(no.filhos))

    def v_DeclKit(self, no):
        _, nome = no.valor
        kit = no.filhos[0]
        self._folha_kit(kit)
        vistos = set()
        for folha in folhas_kit(kit):
            chave = (folha.tipo, folha.valor)
            if chave in vistos:
                self._erro(folha, f"elemento '{folha.valor}' repetido no kit '{nome}'")
            vistos.add(chave)
        obs = f"{texto_kit(kit)} prof={profundidade_kit(kit)} itens={len(folhas_kit(kit))}"
        self._declarar(no, 'kit', nome, True, obs)

    def v_Atrib(self, no):
        obtido = self.visitar(no.filhos[0])
        simbolo = self.tabela.buscar(no.valor)
        if simbolo is None:
            self._erro(no, f"atribuicao a variavel nao declarada '{no.valor}'")
            return
        if simbolo.tipo == 'kit':
            self._erro(no, f"kit '{no.valor}' nao pode ser reatribuido")
            return
        if obtido not in (None, simbolo.tipo):
            self._erro(no, f"tipo incompativel na atribuicao a '{no.valor}': esperado {simbolo.tipo}, obtido {obtido}")
        simbolo.inicializado = True

    def v_Se(self, no):
        self._condicao(no.filhos[0], 'if')
        self._bloco(no.filhos[1], f"se@L{no.linha}")
        if len(no.filhos) == 3:
            self.visitar(no.filhos[2])

    def v_Senao(self, no):
        filho = no.filhos[0]
        if filho.tipo == 'Bloco':
            self._bloco(filho, f"senao@L{no.linha}")
        else:
            self.visitar(filho)

    def v_Enquanto(self, no):
        self._condicao(no.filhos[0], 'while')
        self._bloco(no.filhos[1], f"enquanto@L{no.linha}")

    def v_Print(self, no):
        self.visitar(no.filhos[0])

    def v_Num(self, no):
        return 'int'

    def v_Bool(self, no):
        return 'bool'

    def v_Sku(self, no):
        return 'sku'

    def v_Var(self, no):
        simbolo = self.tabela.buscar(no.valor)
        if simbolo is None:
            self._erro(no, f"variavel '{no.valor}' nao declarada")
            return None
        simbolo.usos += 1
        if not simbolo.inicializado:
            self.relatorio.registrar('AVISO', no.linha, no.coluna,
                                     f"variavel '{no.valor}' usada antes de receber valor")
        return simbolo.tipo

    def v_Unario(self, no):
        obtido = self.visitar(no.filhos[0])
        esperado = 'bool' if no.valor == '!' else 'int'
        if obtido not in (None, esperado):
            self._erro(no, f"operador '{no.valor}' exige operando {esperado}, obtido {obtido}")
        return esperado

    def v_Binario(self, no):
        op = no.valor
        esq = self.visitar(no.filhos[0])
        dir_ = self.visitar(no.filhos[1])
        if op in OPS_IGUALDADE:
            if esq and dir_ and esq != dir_:
                self._erro(no, f"operador '{op}' compara tipos diferentes: {esq} e {dir_}")
            elif esq == 'kit':
                self._erro(no, f"operador '{op}' nao se aplica a kits")
            return 'bool'
        esperado = 'bool' if op in OPS_LOGICOS else 'int'
        for tipo in (esq, dir_):
            if tipo not in (None, esperado):
                self._erro(no, f"operador '{op}' exige operandos {esperado}, obtido {esq or '?'} e {dir_ or '?'}")
                break
        if op in ('/', '%') and no.filhos[1].tipo == 'Num' and no.filhos[1].valor == 0:
            self._erro(no, "divisao por zero")
        return 'bool' if op in OPS_RELACIONAIS or op in OPS_LOGICOS else 'int'

    def _folha_kit(self, no):
        tipo = self.visitar(no)
        if no.tipo == 'Var' and tipo not in (None, 'sku'):
            self._erro(no, f"elemento de kit deve ser do tipo sku, '{no.valor}' e {tipo}")
        return tipo

    def v_Kit(self, no):
        for filho in no.filhos:
            self._folha_kit(filho)
        return 'kit'

    def v_KitSoma(self, no):
        for filho in no.filhos:
            self._folha_kit(filho)
        return 'kit'
