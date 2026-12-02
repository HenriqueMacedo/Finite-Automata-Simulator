# Manual de utilização

## 1. Preparar e abrir o simulador

Extraia o pacote ZIP. É necessário ter Python 3.9 ou superior.

1. Abra a pasta do projeto em um terminal.
2. Crie um ambiente virtual (recomendado): `python -m venv .venv`.
3. Ative-o: no Windows, `.venv\\Scripts\\activate`; no macOS/Linux, `source .venv/bin/activate`.
4. Instale o Flask: `python -m pip install -r requirements.txt`.
5. Inicie o servidor local: `python app.py`.
6. No navegador, acesse `http://127.0.0.1:5000`.

O terminal precisa permanecer aberto enquanto a aplicação estiver em uso. Para encerrá-la, pressione `Ctrl+C` no terminal.

## 2. Escolher e cadastrar o autômato

1. Em **Modelo**, selecione AFD ou AFN.
2. Informe o alfabeto e os estados, separando os itens por vírgula. Exemplo: alfabeto `0, 1`; estados `q0, q1, q2`.
3. Clique em **Atualizar tabela** para redesenhar a tabela com os estados e símbolos informados.
4. Selecione o estado inicial e marque os estados de aceitação.
5. Preencha cada célula da tabela com o(s) destino(s).

No AFD, cada célula deve conter exatamente um destino. No AFN, pode ficar vazia ou conter vários destinos separados por vírgula, como `q0, q1`. O simulador aponta destinos que não estejam cadastrados.

## 3. Executar uma palavra

Digite a entrada e selecione **Executar completa** para obter a decisão e o percurso. A tabela de percurso mostra para cada símbolo os estados ativos antes e depois da leitura.

Selecione **Iniciar passo a passo** e depois **Avançar símbolo** para acompanhar uma etapa por vez. **Reiniciar percurso** recomeça a palavra configurada. No AFN, o conjunto completo de estados ativos aparece em cada etapa.

Para testar a palavra vazia ε, deixe o campo em branco. Como este trabalho não usa transições ε, a entrada vazia é aceita se, e somente se, o estado inicial estiver marcado como estado de aceitação.

Se a palavra tiver um caractere fora do alfabeto, a aplicação identifica o primeiro símbolo inválido e não executa a palavra.

## 4. Experimento: palavras binárias terminadas em 01

Clique em **Carregar exemplo “termina em 01”**. O botão carrega o modelo escolhido no seletor.

### AFD

| Estado | 0 | 1 |
|---|---|---|
| q0 (inicial) | q1 | q0 |
| q1 | q1 | q2 |
| q2 (aceitação) | q1 | q0 |

### AFN

| Estado | 0 | 1 |
|---|---|---|
| q0 (inicial) | q0, q1 | q0 |
| q1 | — | q2 |
| q2 (aceitação) | — | — |

Execute `101` no modo passo a passo. Após ler o segundo símbolo (`0`), o AFN estará em `q0` e `q1`: em `q0`, segue procurando o início do sufixo; em `q1`, considera o zero atual como possível início do `01` final. Ao ler o último `1`, o caminho de `q1` chega a `q2`, então a entrada é aceita.

Execute `010`: ela termina em `q1`, sem alcançar `q2`, então é rejeitada. A palavra vazia também é rejeitada, pois `q0` não é estado de aceitação.

## 5. Alterar uma transição durante a apresentação

Antes de mudar uma célula, peça à turma que preveja o resultado. Por exemplo, no AFD, altere a transição de `q1` com `1` de `q2` para `q0` e execute `101`. A palavra deixa de ser aceita.

## 6. Estrutura do projeto

- `app.py`: regras do autômato e execução no servidor Flask.
- `templates/index.html`: elementos da página e formulário.
- `static/style.css`: estilos da interface.
- `requirements.txt`: dependência Flask.
- `modelos-exemplo.json`: modelos do experimento.
