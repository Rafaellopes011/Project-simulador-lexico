# Project-simulador-lexico

Simulador léxico com autômato de pilha (etapa 2) e analisador léxico, sintático e semântico da linguagem LKIT (etapa 3).

Autor: Rafael Carvalho Lopes — Matrícula 2417198

## Estrutura

```
.
├── simulador_lexico_pilha.py   # Etapa 2: léxico + autômato com pilha (SKUs e kits aninhados)
└── analisador_integrado/       # Etapa 3: analisador LKIT (léxico, sintático, semântico)
    ├── analisador.py           # ponto de entrada (CLI)
    ├── lkit_lexer.py           # analisador léxico
    ├── lkit_parser.py          # analisador sintático
    ├── lkit_semantico.py       # analisador semântico / tabela de símbolos
    ├── lkit_ast.py             # árvore sintática
    ├── lkit_erros.py           # relatório de erros
    ├── testes.py               # suíte de testes
    ├── requirements.txt
    └── exemplos/
        ├── validos/            # programas .lkit válidos
        └── invalidos/          # programas .lkit com erros léxicos, sintáticos e semânticos
```

## Requisitos

- Python 3.9 ou superior
- Etapa 2: apenas biblioteca padrão
- Etapa 3: biblioteca `ply` (versão 3.11)

## Etapa 2 — Simulador léxico com pilha

Execute a partir da raiz do repositório:

```bash
# executa os testes automatizados
python simulador_lexico_pilha.py --testes

# analisa uma única cadeia
python simulador_lexico_pilha.py --entrada "(CAM-0042-M+BER-1000)"

# mostra também as operações da pilha passo a passo
python simulador_lexico_pilha.py --entrada "(CAM-0042-M+BER-1000)" --passos
```

Um SKU tem o formato `AAA-0000` ou `AAA-0000-P|M|G` (três letras maiúsculas, hífen, ao menos quatro dígitos e, opcionalmente, o tamanho). Kits são agrupados com `(` `)` e combinados com `+`.

## Etapa 3 — Analisador integrado LKIT

```bash
cd analisador_integrado
pip install -r requirements.txt
```

```bash
# executa a suíte de testes
python analisador.py --testes

# analisa um ou mais arquivos .lkit
python analisador.py exemplos/validos/01_basico.lkit
python analisador.py exemplos/invalidos/sem_02_tipos.lkit

# analisa vários arquivos de uma vez
python analisador.py exemplos/validos/01_basico.lkit exemplos/validos/02_kits.lkit

# analisa código passado direto na linha de comando
python analisador.py --codigo "int x = 1; print(x);"

# lista os tokens reconhecidos / omite a árvore sintática
python analisador.py exemplos/validos/01_basico.lkit --tokens
python analisador.py exemplos/validos/01_basico.lkit --sem-arvore
```

Prefixos dos exemplos inválidos: `lex_` (erro léxico), `sint_` (erro sintático) e `sem_` (erro semântico).

### Exemplo de programa LKIT

```
int estoque = 10;
bool ativo = true;
sku item = CAM-0042-M;

while (estoque > 0) {
    estoque = estoque - 1;
    if (estoque < 5 && ativo) {
        print(estoque);
    } else {
        ativo = !ativo;
    }
}
print(item);
```
