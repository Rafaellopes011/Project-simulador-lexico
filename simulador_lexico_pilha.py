"""Simulador lexico e automato com pilha para SKUs e kits aninhados.
Rafael Carvalho Lopes | Matricula 2417198
Python 3.9+ | Apenas biblioteca padrao.
"""
import re
import argparse
from dataclasses import dataclass

PADRAO_SKU = re.compile(r"[A-Z]{3}-[0-9]{4,}(?:-[PMG])?")
DELIMITADORES = set("()+")

@dataclass(frozen=True)
class Token:
    tipo: str
    lexema: str
    posicao: int

def analisar_lexico(entrada):
    """Tokeniza sem ignorar caracteres: espacos e simbolos estranhos sao erros."""
    saida = []
    i = 0
    simbolos = {'(': 'ABRE', ')': 'FECHA', '+': 'MAIS'}
    while i < len(entrada):
        if entrada[i] in simbolos:
            saida.append(Token(simbolos[entrada[i]], entrada[i], i))
            i += 1
            continue
        m = PADRAO_SKU.match(entrada, i)
        if m and (m.end() == len(entrada) or entrada[m.end()] in DELIMITADORES):
            saida.append(Token('SKU', m.group(), i))
            i = m.end()
            continue
        trecho = entrada[i: i + 20]
        raise ValueError(f"Erro lexico na posicao {i}: {trecho!r}")
    return saida

# Pilha: ultimo elemento da lista representa o topo.
# K: kit/sku; R: fechamento ou continuidade; FECHA: terminal esperado.
def reconhecer(entrada, detalhar=False):
    try:
        tokens = analisar_lexico(entrada)
    except ValueError as erro:
        return False, [], str(erro), []
    pilha = ['$','K']
    trilha = []
    def registrar(acao, tok):
        if detalhar:
            trilha.append((tok.lexema if tok else 'FIM', acao, ' '.join(pilha)))
    for tok in tokens + [Token('FIM', '', len(entrada))]:
        topo = pilha[-1] if pilha else None
        if tok.tipo == 'SKU' and topo == 'K':
            pilha.pop()
            registrar('POP K; consumir SKU', tok)
        elif tok.tipo == 'ABRE' and topo == 'K':
            pilha.pop()
            pilha.extend(['R', 'K'])
            registrar('POP K; PUSH R,K; consumir (', tok)
        elif tok.tipo == 'FECHA' and topo == 'R':
            pilha.pop()
            registrar('POP R; consumir )', tok)
        elif tok.tipo == 'MAIS' and topo == 'R':
            pilha.pop()
            pilha.extend(['FECHA', 'K'])
            registrar('POP R; PUSH FECHA,K; consumir +', tok)
        elif tok.tipo == 'FECHA' and topo == 'FECHA':
            pilha.pop()
            registrar('POP FECHA; consumir )', tok)
        elif tok.tipo == 'FIM' and pilha == ['$']:
            pilha.pop()
            registrar('POP $; aceitar', tok)
            return True, tokens, 'Entrada aceita pelo automato com pilha.', trilha
        else:
            registrar('ERRO', tok)
            return False, tokens, f"Erro sintatico na posicao {tok.posicao}: token {tok.tipo}, topo {topo}.", trilha
    return False, tokens, 'Entrada incompleta.', trilha

VALIDAS = [
    'CAM-0042', 'CAM-0042-M', 'TEN-123456-G',
    '(CAM-0042)', '(CAM-0042+BON-0001)',
    '((CAM-0042+BON-0001)+TEN-1999-G)',
    '(CAM-0042+(BON-0001+TEN-1999-G))',
    '(((CAM-0042)))'
]
INVALIDAS = [
    '', 'CAM-042', 'cam-0042', 'CAM-0042-X',
    '(CAM-0042', 'CAM-0042)', '()',
    '(CAM-0042+)', '(+CAM-0042)',
    '(CAM-0042+BON-0001', '(CAM-0042 BON-0001)',
    'CAM-0042+BON-0001', '(CAM-0042+BON-0001))',
    '(CAM-0042+BON-0001+TEN-1999-G)',
    'CAM-0042 ', 'CAM-0042-MM'
]

def testes():
    total = 0
    for esperado, entradas in [(True, VALIDAS), (False, INVALIDAS)]:
        for entrada in entradas:
            obtido, _, _, _ = reconhecer(entrada)
            assert obtido == esperado, f"Falha: {entrada!r} => {obtido}"
            total += 1
    print(f"Todos os {total} testes passaram ({len(VALIDAS)} validos e {len(INVALIDAS)} invalidos).")

def mostrar(entrada, detalhar=False):
    ok, tokens, motivo, trilha = reconhecer(entrada, detalhar)
    print(f"Entrada: {entrada!r}\nResultado: {'ACEITA' if ok else 'REJEITADA'}")
    print('Tokens:', ', '.join(f'{t.tipo}={t.lexema}' for t in tokens) or '(nenhum)')
    print('Detalhe:', motivo)
    if detalhar:
        print('Token        | Operacao                                | Pilha ($ = base)')
        for token, acao, pilha in trilha:
            print(f'{token[:12]:12} | {acao:39} | {pilha}')

def main():
    ap = argparse.ArgumentParser(description='Simulador lexico e automato com pilha LKIT')
    ap.add_argument('--testes', action='store_true', help='executa os testes automatizados')
    ap.add_argument('--entrada', help='analisa uma unica cadeia')
    ap.add_argument('--passos', action='store_true', help='mostra operacoes da pilha')
    args = ap.parse_args()
    if args.testes:
        testes()
    if args.entrada is not None:
        mostrar(args.entrada, args.passos)
        return
    if args.testes:
        return
    print('SIMULADOR LEXICO LKIT | Digite sair para encerrar')
    while True:
        try:
            entrada = input('\nCodigo ou kit: ')
        except (EOFError, KeyboardInterrupt):
            print('\nEncerrado.')
            break
        if entrada.lower() == 'sair':
            break
        mostrar(entrada, detalhar=True)

if __name__ == '__main__':
    main()
