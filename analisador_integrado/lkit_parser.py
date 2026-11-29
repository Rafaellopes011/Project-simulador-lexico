import ply.yacc as yacc

from lkit_ast import No
from lkit_erros import Relatorio
from lkit_lexer import TOKENS, NOMES

ORDEM = {nome: i for i, nome in enumerate(TOKENS)}
LIMITE_ESPERADOS = 6


class FluxoTokens:
    def __init__(self, tokens):
        self.tokens = tokens
        self.indice = 0
        self.lineno = 1
        self.lexpos = 0

    def input(self, dados):
        return None

    def token(self):
        if self.indice >= len(self.tokens):
            return None
        t = self.tokens[self.indice]
        self.indice += 1
        self.lexpos = t.lexpos
        return t


class ParserLKIT:
    tokens = TOKENS
    start = 'programa'
    precedence = (
        ('left', 'OR'),
        ('left', 'AND'),
        ('nonassoc', 'EQ', 'NE'),
        ('nonassoc', 'LT', 'GT', 'LE', 'GE'),
        ('left', 'PLUS', 'MINUS'),
        ('left', 'TIMES', 'DIVIDE', 'MOD'),
        ('right', 'NOT', 'UMINUS'),
    )

    def __init__(self):
        self.relatorio = Relatorio()
        self.parser = yacc.yacc(module=self, write_tables=False, debug=False,
                                errorlog=yacc.NullLogger())

    def analisar(self, tokens, relatorio):
        self.relatorio = relatorio
        fluxo = FluxoTokens(tokens)
        return self.parser.parse(lexer=fluxo, tokenfunc=fluxo.token)

    def _no(self, p, tipo, idx, filhos=None, valor=None):
        linha, coluna = self.relatorio.posicao(p.lexpos(idx))
        return No(tipo, filhos if filhos is not None else [], valor, linha, coluna)

    def p_programa(self, p):
        "programa : comandos"
        p[0] = No('Programa', p[1], None, 1, 1)

    def p_comandos_lista(self, p):
        "comandos : comandos comando"
        p[0] = p[1] + ([p[2]] if p[2] is not None else [])

    def p_comandos_vazio(self, p):
        "comandos :"
        p[0] = []

    def p_comando(self, p):
        """comando : declaracao
                   | atribuicao
                   | condicional
                   | repeticao
                   | impressao
                   | bloco"""
        p[0] = p[1]

    def p_comando_erro(self, p):
        "comando : error SEMI"
        p[0] = None

    def p_tipo(self, p):
        """tipo : TINT
                | TBOOL
                | TSKU"""
        p[0] = p[1]

    def p_declaracao(self, p):
        "declaracao : tipo ID SEMI"
        p[0] = self._no(p, 'Decl', 2, [], (p[1], p[2]))

    def p_declaracao_init(self, p):
        "declaracao : tipo ID ASSIGN expr SEMI"
        p[0] = self._no(p, 'Decl', 2, [p[4]], (p[1], p[2]))

    def p_declaracao_kit(self, p):
        "declaracao : TKIT ID ASSIGN kitexpr SEMI"
        p[0] = self._no(p, 'DeclKit', 2, [p[4]], ('kit', p[2]))

    def p_atribuicao(self, p):
        "atribuicao : ID ASSIGN expr SEMI"
        p[0] = self._no(p, 'Atrib', 1, [p[3]], p[1])

    def p_condicional(self, p):
        "condicional : IF LPAREN expr RPAREN bloco"
        p[0] = self._no(p, 'Se', 1, [p[3], p[5]])

    def p_condicional_senao_bloco(self, p):
        "condicional : IF LPAREN expr RPAREN bloco ELSE bloco"
        senao = self._no(p, 'Senao', 6, [p[7]])
        p[0] = self._no(p, 'Se', 1, [p[3], p[5], senao])

    def p_condicional_senao_se(self, p):
        "condicional : IF LPAREN expr RPAREN bloco ELSE condicional"
        senao = self._no(p, 'Senao', 6, [p[7]])
        p[0] = self._no(p, 'Se', 1, [p[3], p[5], senao])

    def p_repeticao(self, p):
        "repeticao : WHILE LPAREN expr RPAREN bloco"
        p[0] = self._no(p, 'Enquanto', 1, [p[3], p[5]])

    def p_impressao(self, p):
        "impressao : PRINT LPAREN expr RPAREN SEMI"
        p[0] = self._no(p, 'Print', 1, [p[3]])

    def p_bloco(self, p):
        "bloco : LBRACE comandos RBRACE"
        p[0] = self._no(p, 'Bloco', 1, p[2])

    def p_bloco_erro(self, p):
        "bloco : LBRACE comandos error RBRACE"
        p[0] = self._no(p, 'Bloco', 1, p[2])

    def p_expr_binaria(self, p):
        """expr : expr PLUS expr
                | expr MINUS expr
                | expr TIMES expr
                | expr DIVIDE expr
                | expr MOD expr
                | expr LT expr
                | expr GT expr
                | expr LE expr
                | expr GE expr
                | expr EQ expr
                | expr NE expr
                | expr AND expr
                | expr OR expr"""
        p[0] = self._no(p, 'Binario', 2, [p[1], p[3]], p[2])

    def p_expr_nao(self, p):
        "expr : NOT expr"
        p[0] = self._no(p, 'Unario', 1, [p[2]], '!')

    def p_expr_negativo(self, p):
        "expr : MINUS expr %prec UMINUS"
        p[0] = self._no(p, 'Unario', 1, [p[2]], '-')

    def p_expr_grupo(self, p):
        "expr : LPAREN expr RPAREN"
        p[0] = p[2]

    def p_expr_num(self, p):
        "expr : NUM"
        p[0] = self._no(p, 'Num', 1, None, int(p[1]))

    def p_expr_bool(self, p):
        """expr : TRUE
                | FALSE"""
        p[0] = self._no(p, 'Bool', 1, None, p[1])

    def p_expr_sku(self, p):
        "expr : SKULIT"
        p[0] = self._no(p, 'Sku', 1, None, p[1])

    def p_expr_var(self, p):
        "expr : ID"
        p[0] = self._no(p, 'Var', 1, None, p[1])

    def p_kit_sku(self, p):
        "kitexpr : SKULIT"
        p[0] = self._no(p, 'Sku', 1, None, p[1])

    def p_kit_var(self, p):
        "kitexpr : ID"
        p[0] = self._no(p, 'Var', 1, None, p[1])

    def p_kit_grupo(self, p):
        "kitexpr : LPAREN kitexpr RPAREN"
        p[0] = self._no(p, 'Kit', 1, [p[2]])

    def p_kit_soma(self, p):
        "kitexpr : LPAREN kitexpr PLUS kitexpr RPAREN"
        p[0] = self._no(p, 'KitSoma', 1, [p[2], p[4]], '+')

    def p_error(self, t):
        if t is None:
            linha, coluna = self.relatorio.fim()
            encontrado = 'fim do arquivo inesperado'
        else:
            linha, coluna = self.relatorio.posicao(t.lexpos)
            encontrado = f"token inesperado '{t.value}'"
        self.relatorio.registrar('SINTATICO', linha, coluna, encontrado + self._esperados())

    def _aceita(self, pilha, nome):
        pilha = list(pilha)
        while True:
            acao = self.parser.action[pilha[-1]].get(nome)
            if acao is None:
                return False
            if acao >= 0:
                return True
            producao = self.parser.productions[-acao]
            if producao.len:
                del pilha[-producao.len:]
            pilha.append(self.parser.goto[pilha[-1]][producao.name])

    def _esperados(self):
        pilha = self.parser.statestack
        candidatos = [n for n in self.parser.action[pilha[-1]] if n != 'error']
        nomes = sorted((n for n in candidatos if self._aceita(pilha, n)),
                       key=lambda n: ORDEM.get(n, len(ORDEM)))
        if not nomes:
            return ''
        texto = ', '.join(NOMES.get(n, n) for n in nomes[:LIMITE_ESPERADOS])
        if len(nomes) > LIMITE_ESPERADOS:
            texto += ', ...'
        return f"; esperado: {texto}"
