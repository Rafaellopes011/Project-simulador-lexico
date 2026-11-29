import argparse
import sys
from dataclasses import dataclass

from lkit_ast import desenhar
from lkit_erros import Relatorio
from lkit_lexer import LexerLKIT
from lkit_parser import ParserLKIT
from lkit_semantico import AnalisadorSemantico


@dataclass
class Resultado:
    relatorio: Relatorio
    tokens: list
    arvore: object
    tabela: object

    @property
    def aceito(self):
        return not self.relatorio.erros

    @property
    def semantica_executada(self):
        return self.tabela is not None


class Analisador:
    def __init__(self):
        self.lexer = LexerLKIT()
        self.parser = ParserLKIT()

    def executar(self, texto):
        relatorio = Relatorio(texto)
        tokens = self.lexer.tokenizar(relatorio)
        arvore = self.parser.analisar(tokens, relatorio)
        tabela = None
        if relatorio.contar('LEXICO') + relatorio.contar('SINTATICO') == 0 and arvore is not None:
            tabela = AnalisadorSemantico(relatorio).analisar(arvore)
        elif arvore is not None:
            arvore = None
        return Resultado(relatorio, tokens, arvore, tabela)


def tabular(cabecalho, linhas):
    larguras = [max(len(str(l[i])) for l in [cabecalho] + linhas) for i in range(len(cabecalho))]
    formato = ' | '.join(f'{{:<{w}}}' for w in larguras)
    saida = [formato.format(*cabecalho), '-+-'.join('-' * w for w in larguras)]
    saida.extend(formato.format(*[str(c) for c in l]) for l in linhas)
    return saida


def secao(titulo):
    return f"\n=== {titulo} ==="


def imprimir_tokens(resultado):
    print(secao('TOKENS'))
    linhas = []
    for t in resultado.tokens:
        linha, coluna = resultado.relatorio.posicao(t.lexpos)
        linhas.append((f"{linha}:{coluna}", t.type, t.value))
    print('\n'.join(tabular(('Pos', 'Token', 'Lexema'), linhas)) if linhas else '(nenhum)')


def imprimir_arvore(resultado):
    print(secao('ARVORE SINTATICA'))
    if resultado.arvore is None:
        print('(nao gerada: ha erros lexicos ou sintaticos)')
    else:
        print('\n'.join(desenhar(resultado.arvore)))


def imprimir_tabela(resultado):
    print(secao('TABELA DE SIMBOLOS'))
    if not resultado.semantica_executada:
        print('(nao gerada: analise semantica nao executada)')
        return
    simbolos = resultado.tabela.todos
    if not simbolos:
        print('(vazia)')
        return
    linhas = [(s.nome, s.tipo, f"{s.escopo} (nivel {s.nivel})", f"{s.linha}:{s.coluna}",
               'sim' if s.inicializado else 'nao', s.usos, s.obs) for s in simbolos]
    cabecalho = ('Nome', 'Tipo', 'Escopo', 'Decl', 'Inicializada', 'Usos', 'Observacao')
    print('\n'.join(tabular(cabecalho, linhas)))


def imprimir_ocorrencias(resultado):
    rel = resultado.relatorio
    print(secao('ERROS E AVISOS'))
    ocorrencias = sorted(rel.ocorrencias, key=lambda o: (o.linha, o.coluna))
    if not ocorrencias:
        print('(nenhum)')
    for o in ocorrencias:
        print(f"[{o.categoria}] linha {o.linha}, coluna {o.coluna}: {o.mensagem}")
    if not resultado.semantica_executada and rel.erros:
        print('Analise semantica nao executada: corrija os erros lexicos e sintaticos primeiro.')


def imprimir_resultado(resultado):
    rel = resultado.relatorio
    status = 'ACEITO' if resultado.aceito else 'REJEITADO'
    print(secao('RESULTADO'))
    print(f"{status} | erros: {rel.contar('LEXICO')} lexicos, {rel.contar('SINTATICO')} sintaticos, "
          f"{rel.contar('SEMANTICO')} semanticos | avisos: {rel.contar('AVISO')}")


def relatar(nome, texto, analisador, mostrar_tokens, mostrar_arvore):
    print(f"\n##### {nome} #####")
    resultado = analisador.executar(texto)
    if mostrar_tokens:
        imprimir_tokens(resultado)
    if mostrar_arvore:
        imprimir_arvore(resultado)
    imprimir_tabela(resultado)
    imprimir_ocorrencias(resultado)
    imprimir_resultado(resultado)
    return resultado


def main():
    ap = argparse.ArgumentParser(description='Analisador lexico, sintatico e semantico LKIT')
    ap.add_argument('arquivos', nargs='*', help='arquivos .lkit a analisar')
    ap.add_argument('--codigo', help='analisa o codigo passado na linha de comando')
    ap.add_argument('--tokens', action='store_true', help='lista os tokens reconhecidos')
    ap.add_argument('--sem-arvore', action='store_true', help='omite a arvore sintatica')
    ap.add_argument('--testes', action='store_true', help='executa a suite de testes')
    args = ap.parse_args()

    if args.testes:
        import testes
        sys.exit(testes.executar())

    analisador = Analisador()
    resultados = []
    if args.codigo is not None:
        resultados.append(relatar('<codigo>', args.codigo, analisador, args.tokens, not args.sem_arvore))
    for caminho in args.arquivos:
        with open(caminho, encoding='utf-8') as f:
            resultados.append(relatar(caminho, f.read(), analisador, args.tokens, not args.sem_arvore))
    if not resultados:
        ap.print_help()
        sys.exit(2)
    sys.exit(0 if all(r.aceito for r in resultados) else 1)


if __name__ == '__main__':
    main()
