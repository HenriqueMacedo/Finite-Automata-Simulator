"""Simulador web de autômatos finitos com Flask."""

from __future__ import annotations

import os
from flask import Flask, render_template, request, session

app = Flask(__name__)
app.secret_key = os.environ.get("FLASK_SECRET_KEY", "simulador-afd-afn-chave-local")

EXAMPLES = {
    "AFD": {
        "alphabet": ["0", "1"],
        "states": ["q0", "q1", "q2"],
        "initial": "q0",
        "accepting": ["q2"],
        "transitions": {
            "q0": {"0": ["q1"], "1": ["q0"]},
            "q1": {"0": ["q1"], "1": ["q2"]},
            "q2": {"0": ["q1"], "1": ["q0"]},
        },
    },
    "AFN": {
        "alphabet": ["0", "1"],
        "states": ["q0", "q1", "q2"],
        "initial": "q0",
        "accepting": ["q2"],
        "transitions": {
            "q0": {"0": ["q0", "q1"], "1": ["q0"]},
            "q1": {"0": [], "1": ["q2"]},
            "q2": {"0": [], "1": []},
        },
    },
}


def split_csv(value: str) -> list[str]:
    return [part.strip() for part in value.split(",") if part.strip()]


def read_form(form) -> tuple[dict, list[list[str]], list[str]]:
    """Lê campos do formulário e monta uma matriz de destinos por índices."""
    model_type = form.get("model", "AFD")
    alphabet = split_csv(form.get("alphabet", "0, 1"))
    states = split_csv(form.get("states", "q0, q1, q2"))
    initial = form.get("initial", states[0] if states else "")
    accepting = form.getlist("accepting")
    errors = []

    if model_type not in {"AFD", "AFN"}:
        errors.append("Escolha AFD ou AFN.")
    if not alphabet:
        errors.append("Informe pelo menos um símbolo no alfabeto.")
    elif len(set(alphabet)) != len(alphabet):
        errors.append("Os símbolos do alfabeto devem ser únicos.")
    elif any(len(symbol) != 1 for symbol in alphabet):
        errors.append("Nesta versão, cada símbolo do alfabeto deve ter um caractere.")
    if not states:
        errors.append("Informe pelo menos um estado.")
    elif len(set(states)) != len(states):
        errors.append("Os nomes dos estados devem ser únicos.")
    if states and initial not in states:
        errors.append("Escolha um estado inicial que esteja na lista de estados.")
    if any(state not in states for state in accepting):
        errors.append("Todos os estados de aceitação precisam estar na lista de estados.")

    matrix = []
    for i, _state in enumerate(states):
        row = []
        for j, _symbol in enumerate(alphabet):
            row.append(split_csv(form.get(f"transition_{i}_{j}", "")))
        matrix.append(row)

    automaton = {
        "type": model_type,
        "alphabet": alphabet,
        "states": states,
        "initial": initial,
        "accepting": accepting,
        "transitions": {},
    }
    for i, state in enumerate(states):
        automaton["transitions"][state] = {
            symbol: matrix[i][j] for j, symbol in enumerate(alphabet)
        }
    return automaton, matrix, errors


def validate_transitions(automaton: dict) -> list[str]:
    errors = []
    states = automaton["states"]
    for state in states:
        for symbol in automaton["alphabet"]:
            destinations = automaton["transitions"][state][symbol]
            invalid = [destination for destination in destinations if destination not in states]
            if invalid:
                errors.append(
                    f"A transição de {state} com “{symbol}” aponta para estado(s) não cadastrado(s): "
                    + ", ".join(invalid)
                    + "."
                )
            if automaton["type"] == "AFD" and len(destinations) != 1:
                errors.append(
                    f"No AFD, {state} com “{symbol}” precisa ter exatamente um destino."
                )
    return errors


def advance(automaton: dict, active: list[str], symbol: str) -> list[str]:
    destinations = set()
    for state in active:
        destinations.update(automaton["transitions"][state][symbol])
    return [state for state in automaton["states"] if state in destinations]


def simulate(automaton: dict, word: str) -> tuple[list[str], list[dict]]:
    active = [automaton["initial"]]
    trace = []
    for symbol in word:
        before = list(active)
        active = advance(automaton, active, symbol)
        trace.append({"symbol": symbol, "before": before, "after": list(active)})
    return active, trace


def result_for(automaton: dict, word: str, active: list[str]) -> dict:
    accepted_states = [state for state in active if state in automaton["accepting"]]
    return {
        "accepted": bool(accepted_states),
        "word": word,
        "active": active,
        "accepted_states": accepted_states,
        "type": automaton["type"],
    }


def page(automaton: dict, matrix: list[list[str]], word: str = "", *,
         message: str = "", message_type: str = "", result: dict | None = None,
         trace: list[dict] | None = None, step_state: dict | None = None):
    return render_template(
        "index.html",
        automaton=automaton,
        matrix=matrix,
        word=word,
        message=message,
        message_type=message_type,
        result=result,
        trace=trace or [],
        step_state=step_state,
    )


@app.route("/", methods=["GET", "POST"])
def index():
    if request.method == "GET":
        automaton = {
            "type": "AFD", "alphabet": ["0", "1"], "states": ["q0", "q1", "q2"],
            "initial": "q0", "accepting": [], "transitions": {},
        }
        automaton["transitions"] = {
            state: {symbol: [] for symbol in automaton["alphabet"]}
            for state in automaton["states"]
        }
        matrix = [[[] for _ in automaton["alphabet"]] for _ in automaton["states"]]
        return page(automaton, matrix)

    action = request.form.get("action", "table")
    if action == "example":
        model_type = request.form.get("model", "AFD")
        example = EXAMPLES.get(model_type, EXAMPLES["AFD"])
        automaton = {**example, "type": model_type}
        matrix = [
            [automaton["transitions"][state][symbol] for symbol in automaton["alphabet"]]
            for state in automaton["states"]
        ]
        session.pop("step_run", None)
        return page(automaton, matrix, "101", message="Exemplo carregado. No AFN, avance duas etapas para ver {q0, q1}.", message_type="success")

    automaton, matrix, errors = read_form(request.form)
    word = request.form.get("word", "")
    if errors:
        session.pop("step_run", None)
        return page(automaton, matrix, word, message=" ".join(errors), message_type="error")

    if action in {"run", "start_steps", "reset_steps"}:
        errors = validate_transitions(automaton)
        invalid_symbols = [symbol for symbol in word if symbol not in automaton["alphabet"]]
        if invalid_symbols:
            errors.append(
                "O símbolo “" + invalid_symbols[0] + "” não pertence ao alfabeto {"
                + ", ".join(automaton["alphabet"]) + "}."
            )
        if errors:
            session.pop("step_run", None)
            return page(automaton, matrix, word, message=" ".join(errors), message_type="error")

    if action == "run":
        active, trace = simulate(automaton, word)
        return page(automaton, matrix, word, result=result_for(automaton, word, active), trace=trace)

    if action in {"start_steps", "reset_steps"}:
        step_state = {"automaton": automaton, "word": word, "active": [automaton["initial"]], "index": 0, "trace": []}
        session["step_run"] = step_state
        if not word:
            return page(automaton, matrix, word, result=result_for(automaton, word, step_state["active"]), trace=[], step_state=step_state)
        return page(automaton, matrix, word, message=f"Início do percurso. Estados ativos: {{{automaton['initial']}}}.", message_type="success", step_state=step_state)

    if action == "next_step":
        step_state = session.get("step_run")
        if not step_state:
            return page(automaton, matrix, word, message="Inicie uma execução passo a passo antes de avançar.", message_type="error")
        step_automaton = step_state["automaton"]
        step_word = step_state["word"]
        index = step_state["index"]
        if index < len(step_word):
            symbol = step_word[index]
            before = list(step_state["active"])
            step_state["active"] = advance(step_automaton, before, symbol)
            step_state["trace"].append({"symbol": symbol, "before": before, "after": list(step_state["active"])} )
            step_state["index"] += 1
            session["step_run"] = step_state
        if step_state["index"] == len(step_word):
            return page(step_automaton, matrix, step_word,
                        result=result_for(step_automaton, step_word, step_state["active"]),
                        trace=step_state["trace"], step_state=step_state)
        message = f"Leitura parcial: {step_state['index']} de {len(step_word)} símbolo(s). Estados ativos: {{{', '.join(step_state['active']) or '∅'}}}."
        return page(step_automaton, matrix, step_word, message=message, message_type="success", trace=step_state["trace"], step_state=step_state)

    session.pop("step_run", None)
    return page(automaton, matrix, word, message="Tabela atualizada. Complete as transições para executar.", message_type="success")


if __name__ == "__main__":
    app.run(debug=True)
