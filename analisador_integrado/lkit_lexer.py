import ply.lex as lex
from ply.lex import TOKEN

from lkit_erros import Relatorio

RESERVADAS = {
    'int': 'TINT',
    'bool': 'TBOOL',
    'sku': 'TSKU',
    'kit': 'TKIT',
    'if': 'IF',
    'else': 'ELSE',
    'while': 'WHILE',
    'print': 'PRINT',
    'true': 'TRUE',
    'false': 'FALSE',
}

TOKENS = (
    'ID', 'NUM', 'SKULIT',
    'SEMI', 'LPAREN', 'RPAREN', 'LBRACE', 'RBRACE', 'ASSIGN',
    'PLUS', 'MINUS', 'TIMES', 'DIVIDE', 'MOD',
    'LT', 'GT', 'LE', 'GE', 'EQ', 'NE',
    'AND', 'OR', 'NOT',
) + tuple(RESERVADAS.values())

NOMES = {
    'ID': 'identificador', 'NUM': 'numero', 'SKULIT': 'SKU',
    'SEMI': "';'", 'LPAREN': "'('", 'RPAREN': "')'", 'LBRACE': "'{'", 'RBRACE': "'}'",
    'ASSIGN': "'='", 'PLUS': "'+'", 'MINUS': "'-'", 'TIMES': "'*'", 'DIVIDE': "'/'",
    'MOD': "'%'", 'LT': "'<'", 'GT': "'>'", 'LE': "'<='", 'GE': "'>='", 'EQ': "'=='",
    'NE': "'!='", 'AND': "'&&'", 'OR': "'||'", 'NOT': "'!'", '$end': 'fim do arquivo',
}
NOMES.update({tipo: f"'{lexema}'" for lexema, tipo in RESERVADAS.items()})

TIPOS_DECLARACAO = {'TINT', 'TBOOL', 'TSKU', 'TKIT'}

PADRAO_SKU =r'[A-Z]{3}-[0-9]{4,}(?:-[PMG])?(?![A-Za-z0-9_-])'
PADRAO_LEXEMA_INVALIDO = r'[A-Z][A-Za-z0-9_]*(?:-[A-Za-z0-9_]+)*'


class LexerLKIT:
    tokens = TOKENS
    t_ignore = ' \t\r\n'

    t_SEMI = r';'
    t_LPAREN = r'\('
    t_RPAREN = r'\)'
    t_LBRACE = r'\{'
    t_RBRACE = r'\}'
    t_PLUS = r'\+'
    t_MINUS = r'-'
    t_TIMES = r'\*'
    t_DIVIDE = r'/'
    t_MOD = r'%'
    t_LE = r'<='
    t_GE = r'>='
    t_EQ = r'=='
    t_NE = r'!='
    t_LT = r'<'
    t_GT = r'>'
    t_ASSIGN = r'='
    t_AND = r'&&'
    t_OR = r'\|\|'
    t_NOT = r'!'

    def __init__(self):
        self.relatorio = Relatorio()
        self.ultimo_tipo = None
        self.lexer = lex.lex(module=self)

    def tokenizar(self, relatorio):
        self.relatorio = relatorio
        self.ultimo_tipo = None
        self.lexer.input(relatorio.texto)
        tokens = []
        for t in iter(self.lexer.token, None):
            self.ultimo_tipo = t.type
            tokens.append(t)
        return tokens

    def _erro(self, t, mensagem):
        linha, coluna = self.relatorio.posicao(t.lexpos)
        self.relatorio.registrar('LEXICO', linha, coluna, mensagem)

    @TOKEN(r'//[^\n]*')
    def t_COMENTARIO_LINHA(self, t):
        return None

    @TOKEN(r'/\*(.|\n)*?\*/')
    def t_COMENTARIO_BLOCO(self, t):
        return None

    @TOKEN(r'/\*')
    def t_COMENTARIO_ABERTO(self, t):
        self._erro(t, 'comentario de bloco nao terminado')
        t.lexer.lexpos = len(t.lexer.lexdata)
        return None

    @TOKEN(PADRAO_SKU)
    def t_SKULIT(self, t):
        return t

    @TOKEN(PADRAO_LEXEMA_INVALIDO)
    def t_LEXEMA_INVALIDO(self, t):
        self._erro(t, f"lexema invalido '{t.value}': SKU deve seguir [A-Z]{{3}}-[0-9]{{4,}}(-[PMG])? "
                      "e identificadores comecam com letra minuscula")
        t.type = 'ID' if self.ultimo_tipo in TIPOS_DECLARACAO else 'SKULIT'
        return t

    @TOKEN(r'[a-z_][A-Za-z0-9_]*')
    def t_ID(self, t):
        t.type = RESERVADAS.get(t.value, 'ID')
        return t

    @TOKEN(r'[0-9]+')
    def t_NUM(self, t):
        return t

    def t_error(self, t):
        self._erro(t, f"caractere ilegal {t.value[0]!r}")
        t.lexer.skip(1)
