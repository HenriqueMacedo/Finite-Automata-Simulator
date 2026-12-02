# Simulador de Autômatos Finitos

Aplicação web para configurar e simular autômatos finitos determinísticos (AFD) e não determinísticos (AFN). A lógica de cadastro, validação e simulação está em Python; as páginas são escritas em HTML e o estilo em CSS. Flask conecta essas partes e mantém o estado da execução passo a passo.

## Integrantes
- João Henrique Macêdo Sobreira da Silva
- Pedro Burity Silva
- Kauã Gouveia

## Objetivo

Desenvolver uma aplicação web didática para construir e simular autômatos finitos determinísticos e não determinísticos, permitindo observar como cada símbolo altera o conjunto de estados ativos.

## Funcionalidades

- Cadastro do alfabeto, estados, estado inicial e estados de aceitação.
- Edição da tabela de transições pela interface.
- Simulação completa ou passo a passo.
- Validação das regras de AFD e AFN.
- Exemplo de autômatos que reconhecem palavras binárias terminadas em `01`.

## Tecnologias

- Python e Flask
- HTML
- CSS

## Requisitos

- Python 3.9 ou superior.
- Flask, instalado pelo arquivo `requirements.txt`.
- Um navegador atualizado.

## Como executar

1. Extraia o ZIP e abra a pasta `simulador-afn-afd` em um terminal.
2. (Recomendado) Crie um ambiente virtual: `python -m venv .venv`.
3. Ative o ambiente virtual. No Windows: `.venv\\Scripts\\activate`. No macOS/Linux: `source .venv/bin/activate`.
4. Instale a dependência: `python -m pip install -r requirements.txt`.
5. Inicie a aplicação: `python app.py`.
6. Abra no navegador o endereço `http://127.0.0.1:5000`.

Para encerrar, volte ao terminal e pressione `Ctrl+C`.

## Como funciona

- `app.py`: lógica de AFD/AFN, validação dos dados, aceitação/rejeição e execução passo a passo.
- `templates/index.html`: formulários, tabela de transições, mensagens e resultados.
- `static/style.css`: aparência e adaptação para telas menores.
- `requirements.txt`: dependências Python.
- `modelos-exemplo.json`: descrição dos dois modelos usados na apresentação.
- `MANUAL.md`: instruções de utilização.

## Convenções

- Separe símbolos e nomes de estados por vírgula.
- Cada símbolo do alfabeto deve ter um caractere.
- No AFD, cada célula da tabela deve conter exatamente um estado destino.
- No AFN, cada célula pode ficar vazia ou conter vários destinos separados por vírgula.
- Para testar a palavra vazia ε, deixe o campo de entrada em branco. Sem transições ε, ela será aceita quando o estado inicial também for estado de aceitação.
- Um símbolo fora do alfabeto é apontado como erro antes da simulação.

## Exemplo principal

Use o botão “Carregar exemplo termina em 01”. Execute `101` nos dois modelos, `010` e a palavra vazia. No AFN, a execução passo a passo permite pausar depois do segundo símbolo e observar `{q0, q1}`.

## Limites

O simulador considera símbolos de um caractere e transições que consomem um símbolo da entrada. Não implementa transições ε entre estados, persistência de autômatos ou diagrama de nós e setas. Os autômatos podem ser configurados na interface sem alterar o código-fonte.
