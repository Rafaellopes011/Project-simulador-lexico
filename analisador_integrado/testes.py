import os
import sys

from analisador import Analisador
from lkit_ast import desenhar

BASE = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'exemplos')

VALIDOS = [
    '01_basico.lkit',
    '02_kits.lkit',
    '03_escopo.lkit',
    '04_completo.lkit',
]

INVALIDOS = {
    'lex_01_simbolos.lkit': [('LEXICO', 1), ('LEXICO', 2), ('LEXICO', 3), ('LEXICO', 4)],
    'sint_01_ponto_virgula.lkit': [('SINTATICO', 2)],
    'sint_02_parenteses.lkit': [('SINTATICO', 2)],
    'sint_03_bloco_aberto.lkit': [('SINTATICO', 5)],
    'sint_04_kit_ternario.lkit': [('SINTATICO', 1)],
    'sint_05_multiplos.lkit': [('SINTATICO', 2), ('SINTATICO', 5)],
    'sem_01_nao_declaradas.lkit': [('SEMANTICO', 2), ('SEMANTICO', 3)],
    'sem_02_tipos.lkit': [('SEMANTICO', 1), ('SEMANTICO', 2), ('SEMANTICO', 3),
                          ('SEMANTICO', 4), ('SEMANTICO', 5)],
    'sem_03_redeclaracao.lkit': [('SEMANTICO', 2), ('SEMANTICO', 5)],
    'sem_04_condicoes.lkit': [('SEMANTICO', 2), ('SEMANTICO', 5), ('SEMANTICO', 8)],
    'sem_05_kits.lkit': [('SEMANTICO', 3), ('SEMANTICO', 4), ('SEMANTICO', 5)],
    'sem_06_escopo.lkit': [('SEMANTICO', 6)],
    'sem_07_operadores.lkit': [('SEMANTICO', 2), ('SEMANTICO', 3), ('SEMANTICO', 4),
                               ('SEMANTICO', 5), ('SEMANTICO', 6)],
}

INLINE_ERROS = [
    ('vazio', '', []),
    ('so comentarios', '// nada\n/* bloco */', []),
    ('comentario aberto', 'int a = 1; /* sem fim', [('LEXICO', 1)]),
    ('barra simples invalida', 'int a = 1 & 2;', [('LEXICO', 1), ('SINTATICO', 1)]),
    ('sku sem digitos suficientes', 'sku s = ABC-12;\nprint(s);', [('LEXICO', 1)]),
    ('sku sufixo invalido', 'sku s = ABC-1234-Z;\nprint(s);', [('LEXICO', 1)]),
    ('chave sobrando', 'int a = 1;\n}\nprint(a);', [('SINTATICO', 2)]),
    ('else solto', 'else { }', [('SINTATICO', 1)]),
    ('kit vazio', 'kit k = ();', [('SINTATICO', 1)]),
    ('kit sem init', 'kit k;', [('SINTATICO', 1)]),
    ('comparacao encadeada', 'bool b = 1 < 2 < 3;', [('SINTATICO', 1)]),
    ('uso antes da declaracao', 'print(x);\nint x = 1;', [('SEMANTICO', 1)]),
    ('auto referencia na init', 'int x = x + 1;\nprint(x);', [('SEMANTICO', 1)]),
    ('escopo do else', 'if (true) { int a = 1; print(a); } else { print(a); }', [('SEMANTICO', 1)]),
    ('modulo por zero', 'int a = 5 % 0;\nprint(a);', [('SEMANTICO', 1)]),
    ('kit com kit', 'kit a = (CAM-0001 + BON-0001);\nkit b = (a + CAM-0002);\nprint(b);', [('SEMANTICO', 2)]),
    ('igualdade de kits', 'kit a = CAM-0001;\nkit b = CAM-0002;\nbool c = a == b;\nprint(c);', [('SEMANTICO', 3)]),
    ('igualdade de sku', 'sku a = CAM-0001;\nbool c = a == CAM-0001;\nprint(c);', []),
    ('shadowing permitido', 'int a = 1;\n{ int a = 2; print(a); }\nprint(a);', []),
    ('else if encadeado', 'int a = 1;\nif (a == 1) { print(a); } else if (a == 2) { print(a); } else { print(a); }', []),
]

PRECEDENCIA = (
    'int r = 1 + 2 * 3 - 4;\nprint(r);',
    [
        'Programa',
        '|-- Decl int r',
        '|   `-- Binario - : int',
        '|       |-- Binario + : int',
        '|       |   |-- Num 1 : int',
        '|       |   `-- Binario * : int',
        '|       |       |-- Num 2 : int',
        '|       |       `-- Num 3 : int',
        '|       `-- Num 4 : int',
        '`-- Print',
        '    `-- Var r : int',
    ],
)

LOGICA = (
    'bool b = true || false && !true;\nprint(b);',
    [
        'Programa',
        '|-- Decl bool b',
        '|   `-- Binario || : bool',
        '|       |-- Bool true : bool',
        '|       `-- Binario && : bool',
        '|           |-- Bool false : bool',
        '|           `-- Unario ! : bool',
        '|               `-- Bool true : bool',
        '`-- Print',
        '    `-- Var b : bool',
    ],
)


def ler(pasta, nome):
    with open(os.path.join(BASE, pasta, nome), encoding='utf-8') as f:
        return f.read()


def assinatura(resultado):
    return sorted((o.categoria, o.linha) for o in resultado.relatorio.erros)


def verificar(nome, condicao, detalhe, falhas):
    if not condicao:
        falhas.append(f"{nome}: {detalhe}")


def executar():
    analisador = Analisador()
    falhas = []
    total = 0

    for nome in VALIDOS:
        total += 1
        r = analisador.executar(ler('validos', nome))
        verificar(nome, r.aceito and r.arvore is not None and r.tabela is not None,
                  f"esperado aceito, obtido {assinatura(r)}", falhas)

    for nome, esperado in INVALIDOS.items():
        total += 1
        r = analisador.executar(ler('invalidos', nome))
        verificar(nome, assinatura(r) == sorted(esperado),
                  f"esperado {sorted(esperado)}, obtido {assinatura(r)}", falhas)

    for nome, codigo, esperado in INLINE_ERROS:
        total += 1
        r = analisador.executar(codigo)
        verificar(nome, assinatura(r) == sorted(esperado),
                  f"esperado {sorted(esperado)}, obtido {assinatura(r)}", falhas)

    for nome, (codigo, arvore) in (('precedencia aritmetica', PRECEDENCIA), ('precedencia logica', LOGICA)):
        total += 1
        r = analisador.executar(codigo)
        obtido = desenhar(r.arvore) if r.arvore else None
        verificar(nome, obtido == arvore, f"arvore divergente:\n" + '\n'.join(obtido or []), falhas)

    total += 1
    r = analisador.executar(ler('validos', '03_escopo.lkit'))
    escopos = [(s.nome, s.escopo, s.nivel) for s in r.tabela.todos]
    esperado = [('x', 'global', 0), ('x', 'bloco@L2', 1), ('y', 'se@L6', 1)]
    verificar('tabela de simbolos com escopos', escopos == esperado, f"obtido {escopos}", falhas)

    total += 1
    r = analisador.executar(ler('validos', '02_kits.lkit'))
    kits = {s.nome: s.obs for s in r.tabela.todos if s.tipo == 'kit'}
    esperado = {
        'combo': '(camisa+(BON-0001+TEN-1999-G)) prof=2 itens=3',
        'simples': 'CAM-0042-M prof=0 itens=1',
        'unico': '((BON-0001)) prof=2 itens=1',
    }
    verificar('observacao dos kits', kits == esperado, f"obtido {kits}", falhas)

    total += 1
    r = analisador.executar('int a;\nprint(a);\nint b = 1;')
    avisos = [(o.linha, o.mensagem) for o in r.relatorio.avisos]
    esperado = [(2, "variavel 'a' usada antes de receber valor"),
                (3, "variavel 'b' declarada mas nunca utilizada")]
    verificar('avisos', r.aceito and avisos == esperado, f"obtido {avisos}", falhas)

    total += 1
    r = analisador.executar('int a = 1;\nint b = (a + 2;\nprint(b);')
    ocorrencia = r.relatorio.erros[0]
    verificar('posicao do erro sintatico', (ocorrencia.linha, ocorrencia.coluna) == (2, 15),
              f"obtido {(ocorrencia.linha, ocorrencia.coluna)}", falhas)

    total += 1
    r1 = analisador.executar('int a = ;')
    r2 = analisador.executar('int a = 1;')
    verificar('estado limpo entre execucoes', not r1.aceito and r2.aceito,
              f"{assinatura(r1)} / {assinatura(r2)}", falhas)

    for falha in falhas:
        print(f"FALHA {falha}")
    print(f"{total - len(falhas)}/{total} testes passaram")
    return 1 if falhas else 0


if __name__ == '__main__':
    sys.exit(executar())
