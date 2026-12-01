"""Bounded Python source navigation. Proposed windows are not data-flow proofs."""

import ast

CONTRACT = "read-call-input-windows-v3"
_FUNCTION = (ast.FunctionDef, ast.AsyncFunctionDef)


def _body_nodes(function):
    stack = list(reversed(function.body))
    while stack:
        node = stack.pop()
        if isinstance(node, (*_FUNCTION, ast.ClassDef)):
            continue
        yield node
        stack.extend(reversed(list(ast.iter_child_nodes(node))))


def _names(expressions):
    return {
        node.id
        for expression in expressions
        for node in ast.walk(expression)
        if isinstance(node, ast.Name) and isinstance(node.ctx, ast.Load)
    }


def _assignments(nodes, before):
    return [
        node
        for node in nodes
        if isinstance(node, ast.Assign)
        and node.end_lineno < before
        and len(node.targets) == 1
        and isinstance(node.targets[0], ast.Name)
    ]


def call_input_windows(text, line, symbol):
    """Locate a local caller preparing an argument actually referenced at a selected sink."""
    if not symbol.isidentifier():
        return []
    try:
        module = ast.parse(text)
    except (SyntaxError, ValueError, RecursionError):
        return []
    functions = [node for node in module.body if isinstance(node, _FUNCTION)]
    wrapper = next((f for f in functions if f.lineno <= line <= f.end_lineno), None)
    if wrapper is None or sum(f.name == wrapper.name for f in functions) != 1:
        return []
    body = list(_body_nodes(wrapper))
    sinks = [
        n
        for n in body
        if isinstance(n, ast.Call)
        and n.lineno == line
        and (getattr(n.func, "attr", None) or getattr(n.func, "id", None)) == symbol
    ]
    if len(sinks) != 1:
        return []
    sink = sinks[0]
    used = _names([*sink.args, *(kw.value for kw in sink.keywords)])
    latest = {s.targets[0].id: s for s in _assignments(body, line)}
    conversions = [s for name, s in latest.items() if name in used]
    callers = [
        (f, n)
        for f in functions
        if f is not wrapper
        for n in _body_nodes(f)
        if isinstance(n, ast.Call) and isinstance(n.func, ast.Name) and n.func.id == wrapper.name
    ]
    if len(callers) != 1:
        return []
    caller, call = callers[0]
    if any(isinstance(arg, ast.Starred) for arg in call.args) or any(
        kw.arg is None for kw in call.keywords
    ):
        return []
    formals = [p.arg for p in (*wrapper.args.posonlyargs, *wrapper.args.args)]
    arguments = dict(zip(formals, call.args, strict=False))
    arguments.update((kw.arg, kw.value) for kw in call.keywords if kw.arg)
    # Keep the assignment and the actual argument visible together. Distant
    # writes, dynamic dispatch and ambiguous callers need separate investigation.
    assigned = {s.targets[0].id: s for s in _assignments(list(_body_nodes(caller)), call.lineno)}
    nearby = sorted(assigned.values(), key=lambda s: s.lineno, reverse=True)
    for assignment in nearby:
        name = assignment.targets[0].id
        producer = assignment.value
        if isinstance(producer, ast.Await):
            producer = producer.value
        if not isinstance(producer, ast.Call):
            continue
        for formal, arg in arguments.items():
            if (
                not isinstance(arg, ast.Name)
                or arg.id != name
                or arg.lineno - assignment.lineno > 24
            ):
                continue
            links = [s for s in conversions if formal in _names([s.value])]
            if (formal not in used or formal in latest) and not links:
                continue
            result = [(max(1, assignment.lineno - 8), min(caller.end_lineno, arg.end_lineno + 2))]
            if links:
                result.append((links[-1].lineno, min(links[-1].end_lineno, links[-1].lineno + 24)))
            helpers = [
                f
                for f in functions
                if isinstance(producer.func, ast.Name)
                and f.name == producer.func.id
                and f.end_lineno - f.lineno <= 32
            ]
            if len(helpers) == 1:
                result.append((helpers[0].lineno, helpers[0].end_lineno))
            return result
    return []
