# For license and copyright information please see the LEGAL file in the code repository
import ast


def instrument_importance(source: str, class_name: str) -> str:
    """Add the Service importance contract to a Python realization."""
    tree = ast.parse(source)
    target = next(node for node in ast.walk(tree) if isinstance(node, ast.ClassDef) and node.name == class_name)
    methods = {node.name: node for node in target.body if isinstance(node, ast.FunctionDef)}
    invoke = methods.get("Invoke")
    if invoke is None:
        return source

    newline = "\r\n" if "\r\n" in source else "\n"
    lines = source.splitlines(keepends=True)
    indent = lines[invoke.lineno - 1][:len(lines[invoke.lineno - 1]) - len(lines[invoke.lineno - 1].lstrip(" \t"))]
    edits = []
    decorated = any(isinstance(d, ast.Name) and d.id == "service_invocation" for d in invoke.decorator_list)
    if not decorated:
        first_line = min([invoke.lineno, *(d.lineno for d in invoke.decorator_list)])
        edits.append((first_line - 1, indent + "@service_invocation" + newline))
    if "GetWeight" not in methods:
        body = newline + indent + "def GetWeight(self):" + newline + indent + "    return Weight_Normal" + newline
        edits.append((target.end_lineno, body))

    imports = {(node.module, alias.name) for node in tree.body if isinstance(node, ast.ImportFrom)
               for alias in node.names if alias.asname is None}
    needed = [
        ("modules.process.scheduler.primitive.invocation", "service_invocation"),
        ("modules.process.scheduler.primitive.weight", "Weight_Normal"),
    ]
    additions = [f"from {module} import {name}{newline}" for module, name in needed
                 if (module, name) not in imports and (name != "Weight_Normal" or "GetWeight" not in methods)]
    if additions:
        prefix = 0
        for node in tree.body:
            if isinstance(node, ast.Expr) and isinstance(node.value, ast.Constant) and isinstance(node.value.value, str):
                prefix = node.end_lineno
            elif isinstance(node, ast.ImportFrom) and node.module == "__future__":
                prefix = node.end_lineno
            else:
                break
        if not prefix and tree.body:
            first = tree.body[0]
            prefix = min([first.lineno, *(d.lineno for d in getattr(first, "decorator_list", []))]) - 1
        edits.append((prefix, "".join(additions) + newline))

    for position, content in sorted(edits, key=lambda item: item[0], reverse=True):
        if position and not lines[position - 1].endswith(("\n", "\r")):
            lines[position - 1] += newline
        lines.insert(position, content)
    result = "".join(lines)
    ast.parse(result)
    return result
