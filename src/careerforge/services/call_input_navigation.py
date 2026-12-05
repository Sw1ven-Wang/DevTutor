"""Bounded Python source navigation. Proposed windows are not data-flow proofs."""

import ast
from pathlib import PurePosixPath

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


def loop_input_windows(files, path, prepared):
    """Locate loop-carried arguments of a directly imported Python function."""
    module = ast.parse(files[path])
    func = next(
        (
            f
            for f in module.body
            if isinstance(f, _FUNCTION) and f.lineno <= prepared[0] <= prepared[1] <= f.end_lineno
        ),
        None,
    )
    if func is None:
        return []
    params = [p.arg for p in (*func.args.posonlyargs, *func.args.args)]
    used = _names(
        [
            n
            for n in _body_nodes(func)
            if isinstance(n, ast.Name) and prepared[0] <= n.lineno <= prepared[1]
        ]
    )
    leads = []
    for other, source in sorted(files.items()):
        if not other.endswith(".py") or other == path or func.name not in source:
            continue
        try:
            tree = ast.parse(source)
        except (SyntaxError, ValueError, RecursionError):
            continue
        aliases = set()
        for imp in tree.body:
            if not isinstance(imp, ast.ImportFrom) or not imp.module:
                continue
            suffix = imp.module.replace(".", "/") + ".py"
            if imp.level:
                parents = PurePosixPath(other).parents
                matches = imp.level <= len(parents) and str(parents[imp.level - 1] / suffix) == path
            else:
                matches = [p for p in files if p == suffix or p.endswith("/" + suffix)] == [path]
            if not matches:
                continue
            aliases.update(a.asname or a.name for a in imp.names if a.name == func.name)
        if not aliases:
            continue
        for loop in ast.walk(tree):
            if not isinstance(loop, (ast.For, ast.While, ast.AsyncFor)):
                continue
            # Keep each assignment in its own loop and lexical scope.
            stack = list(reversed(loop.body))
            assignments = []
            while stack:
                node = stack.pop()
                if isinstance(node, (*_FUNCTION, ast.ClassDef, ast.For, ast.While, ast.AsyncFor)):
                    continue
                if (
                    isinstance(node, ast.Assign)
                    and len(node.targets) == 1
                    and isinstance(node.targets[0], ast.Name)
                ):
                    assignments.append(node)
                stack.extend(reversed(list(ast.iter_child_nodes(node))))
            for take in assignments:
                call = take.value.value if isinstance(take.value, ast.Await) else take.value
                if (
                    not isinstance(call, ast.Call)
                    or not isinstance(call.func, ast.Name)
                    or call.func.id not in aliases
                ):
                    continue
                arguments = dict(zip(params, call.args, strict=False))
                arguments.update((kw.arg, kw.value) for kw in call.keywords if kw.arg)
                prior = {a.targets[0].id: a for a in assignments if a.end_lineno < call.lineno}
                for formal, arg in arguments.items():
                    if formal not in used or not isinstance(arg, ast.Name):
                        continue
                    alias = prior.get(arg.id)
                    # Only simple forwarding or a conditional choice preserves
                    # a recognizable input. Other transformations need review.
                    forwarded = {arg.id}
                    if alias and isinstance(alias.value, (ast.Name, ast.IfExp)):
                        forwarded |= _names(
                            [alias.value.body, alias.value.orelse]
                            if isinstance(alias.value, ast.IfExp)
                            else [alias.value]
                        )
                    for update in assignments:
                        if (
                            update.lineno <= take.end_lineno
                            or update.targets[0].id not in forwarded
                        ):
                            continue
                        refs = [
                            n
                            for n in ast.walk(update.value)
                            if isinstance(n, ast.Attribute)
                            and isinstance(n.value, ast.Name)
                            and n.value.id == take.targets[0].id
                        ]
                        if not refs:
                            continue
                        spans = [
                            (other, call.lineno, min(arg.end_lineno + 2, call.end_lineno)),
                            (
                                other,
                                max(take.end_lineno, update.lineno - 3),
                                min(loop.end_lineno, update.end_lineno + 1),
                            ),
                        ]
                        if spans[0][2] - spans[0][1] > 24:
                            continue
                        if update.targets[0].id != arg.id and alias:
                            spans.insert(0, (other, alias.lineno, alias.end_lineno))
                        leads.append((len({n.attr for n in refs}), spans))
    return max(leads, key=lambda item: item[0])[1] if leads else []


def collection_input_windows(files, loop_windows):
    """Find candidate writes that assemble a named result field from a call's outputs."""
    fields = set()
    windows_by_path = {}
    for path, start, end in loop_windows:
        windows_by_path.setdefault(path, []).append((start, end))
    for path, windows in windows_by_path.items():
        tree = ast.parse(files[path])
        for assign in ast.walk(tree):
            if (
                isinstance(assign, ast.Assign)
                and isinstance(assign.value, ast.BinOp)
                and any(
                    start <= assign.lineno <= assign.end_lineno <= end for start, end in windows
                )
            ):
                fields.update(
                    n.attr for n in ast.walk(assign.value) if isinstance(n, ast.Attribute)
                )
    if not fields:
        return []
    choices = []
    for path, source in sorted(files.items()):
        if not path.endswith(".py") or not any(field in source for field in fields):
            continue
        try:
            tree = ast.parse(source)
        except (SyntaxError, ValueError, RecursionError):
            continue
        for fn in (n for n in ast.walk(tree) if isinstance(n, _FUNCTION)):
            nodes = list(_body_nodes(fn))
            exported = {
                kw.arg
                for n in nodes
                if isinstance(n, ast.Call)
                for kw in n.keywords
                if isinstance(kw.value, ast.Name) and kw.arg == kw.value.id
            }
            for n in nodes:
                if not (
                    isinstance(n, ast.Call)
                    and isinstance(n.func, ast.Attribute)
                    and isinstance(n.func.value, ast.Name)
                    and n.func.value.id in fields & exported
                    and n.func.attr in {"append", "extend"}
                    and len(n.args) == 1
                    and isinstance(n.args[0], ast.Call)
                ):
                    continue
                inputs = _names([*n.args[0].args, *(kw.value for kw in n.args[0].keywords)])
                for a in nodes:
                    if not isinstance(a, ast.Assign) or not 0 < n.lineno - a.end_lineno <= 32:
                        continue
                    producer = a.value.value if isinstance(a.value, ast.Await) else a.value
                    names = {
                        v.id
                        for target in a.targets
                        for v in ast.walk(target)
                        if isinstance(v, ast.Name) and isinstance(v.ctx, ast.Store)
                    }
                    if isinstance(producer, ast.Call) and names & inputs:
                        choices.append(
                            (
                                len(names & inputs),
                                [
                                    (path, a.lineno, min(a.end_lineno, a.lineno + 30)),
                                    (path, n.lineno, min(n.end_lineno, n.lineno + 30)),
                                ],
                            )
                        )
    return max(choices, key=lambda c: c[0])[1] if choices else []


def optional_transform_windows(files, reads):
    """Find both return paths of a directly imported, optional callback on a read call site."""
    spans = {}
    for read in reads:
        if read["path"].endswith(".py"):
            spans.setdefault(read["path"], []).append((read["start_line"], read["end_line"]))
    modules = {}

    def module(path):
        if path not in modules:
            try:
                modules[path] = ast.parse(files[path])
            except (SyntaxError, ValueError, RecursionError):
                modules[path] = ast.Module(body=[], type_ignores=[])
        return modules[path]

    for path, ranges in spans.items():
        tree = module(path)
        calls = {
            call.func.id
            for call in ast.walk(tree)
            if isinstance(call, ast.Call)
            and isinstance(call.func, ast.Name)
            and any(lo <= call.lineno <= hi for lo, hi in ranges)
        }
        for imp in tree.body:
            if not isinstance(imp, ast.ImportFrom) or not imp.level or not imp.module:
                continue
            parent = PurePosixPath(path).parents
            if imp.level > len(parent):
                continue
            target = str(parent[imp.level - 1] / (imp.module.replace(".", "/") + ".py"))
            if target not in files:
                continue
            names = {a.name for a in imp.names if (a.asname or a.name) in calls}
            if not names:
                continue
            for fn in module(target).body:
                if not isinstance(fn, _FUNCTION) or fn.name not in names:
                    continue
                nodes = list(_body_nodes(fn))
                inputs = {a.arg for a in (*fn.args.posonlyargs, *fn.args.args, *fn.args.kwonlyargs)}
                for guard in fn.body:
                    if (
                        isinstance(guard, ast.AnnAssign)
                        and isinstance(guard.target, ast.Name)
                        and isinstance(guard.value, ast.Name)
                        and guard.value.id in inputs
                    ):
                        inputs.add(guard.target.id)
                    elif (
                        isinstance(guard, ast.Assign)
                        and isinstance(guard.value, ast.Name)
                        and guard.value.id in inputs
                    ):
                        inputs.update(t.id for t in guard.targets if isinstance(t, ast.Name))
                    if not (
                        isinstance(guard, ast.If)
                        and isinstance(guard.test, ast.Compare)
                        and len(guard.test.ops) == 1
                        and isinstance(guard.test.ops[0], ast.Is)
                        and isinstance(guard.test.comparators[0], ast.Constant)
                        and guard.test.comparators[0].value is None
                        and len(guard.body) == 1
                        and isinstance(guard.body[0], ast.Return)
                        and guard.body[0].value is not None
                        and inputs.intersection(_names([guard.body[0].value]))
                    ):
                        continue
                    callback = next(
                        (
                            n
                            for n in nodes
                            if isinstance(n, ast.Call)
                            and n.lineno > guard.end_lineno
                            and ast.dump(n.func) == ast.dump(guard.test.left)
                        ),
                        None,
                    )
                    if callback is None:
                        continue
                    ret = next(
                        (
                            n
                            for n in nodes
                            if isinstance(n, ast.Return)
                            and callback.lineno <= n.lineno <= callback.lineno + 16
                        ),
                        None,
                    )
                    if ret:
                        return [
                            (target, max(fn.lineno, guard.lineno - 8), guard.body[0].end_lineno),
                            (
                                target,
                                max(guard.end_lineno + 1, callback.lineno - 8),
                                ret.end_lineno,
                            ),
                        ]
    return []


def unpacking_leads(files, citations):
    """Locate tuple-producing calls whose unpacked names occur in a cited call.

    These are search leads, including alternative branches, not reaching-definition
    proofs. Only explicit tool reads may supply source evidence to the reviewer.
    """
    by_path = {}
    for cite in citations:
        path = cite["path"]
        if path in files and path.endswith(".py"):
            by_path.setdefault(path, []).append((cite["start_line"], cite["end_line"]))
    leads = []
    for path, spans in by_path.items():
        try:
            tree = ast.parse(files[path])
        except (SyntaxError, ValueError, RecursionError):
            continue
        for function in ast.walk(tree):
            if not isinstance(function, _FUNCTION) or not any(
                function.lineno <= end and start <= function.end_lineno for start, end in spans
            ):
                continue
            nodes = list(_body_nodes(function))
            calls = [
                node
                for node in nodes
                if isinstance(node, ast.Call)
                and any(start <= node.lineno <= end for start, end in spans)
            ]
            for node in nodes:
                if not isinstance(node, ast.Assign) or len(node.targets) != 1:
                    continue
                target = node.targets[0]
                value = node.value.value if isinstance(node.value, ast.Await) else node.value
                if not isinstance(target, (ast.Tuple, ast.List)) or not isinstance(value, ast.Call):
                    continue
                names = {item.id for item in target.elts if isinstance(item, ast.Name)}
                for call in calls:
                    if not node.end_lineno < call.lineno:
                        continue
                    used = _names([*call.args, *(kw.value for kw in call.keywords)])
                    matches = len(names & used)
                    if matches:
                        start = max(function.lineno, node.lineno - 2)
                        # For a nearby consumer, inspect intervening guards and possible
                        # overwrites too. The original citation covers the call itself.
                        end = (
                            min(call.end_lineno, start + 34)
                            if call.lineno - node.end_lineno <= 34
                            else node.end_lineno
                        )
                        leads.append(
                            (
                                -matches,
                                call.lineno - node.end_lineno,
                                path,
                                start,
                                end,
                            )
                        )
    result = []
    for _, _, path, start, end in sorted(leads):
        overlap = next(
            (
                r
                for r in result
                if r["path"] == path
                and r["start_line"] <= end
                and start <= r["end_line"]
                and (
                    max(end, r["end_line"]) - min(start, r["start_line"]) < 35
                    or (abs(start - r["start_line"]) <= 2 and abs(end - r["end_line"]) <= 2)
                )
            ),
            None,
        )
        if overlap:
            overlap["start_line"] = min(start, overlap["start_line"])
            overlap["end_line"] = min(overlap["start_line"] + 34, max(end, overlap["end_line"]))
        else:
            result.append({"path": path, "start_line": start, "end_line": end})
    return result
