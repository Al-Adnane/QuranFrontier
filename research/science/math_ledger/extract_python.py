"""AST-based formula extraction for Python files.

For a single ``.py`` file this recovers, without executing anything:

* every function/method: qualified name, parameters, return annotation,
  number of statements, and whether it is a "math function" (contains
  arithmetic, ``math``/``numpy`` calls, ``Fraction``, or ``random``);
* every math expression: a normalised source snippet classified by operator
  (arithmetic, comparison, bitwise, matrix ``@``) and by library call;
* formula lines recovered from docstrings/math blocks (regex over the raw
  text for patterns like ``X = ...`` and ``f(x) = ...``);
* module-level numeric constants;
* imports of scientific libraries.

The output :class:`PythonFormulaRecord` is JSON-serialisable and stable.
"""

from __future__ import annotations

import ast
import re
from dataclasses import dataclass, field, asdict
from typing import Any, Dict, List, Optional

MATH_LIBS = {
    "math", "cmath", "numpy", "scipy", "sympy", "fractions", "decimal",
    "random", "statistics", "itertools", "networkx", "torch", "sklearn",
    "pandas", "mpmath",
}

_MATH_CALL_NAMES = {
    "sqrt", "exp", "log", "log2", "log10", "sin", "cos", "tan", "asin",
    "acos", "atan", "atan2", "sinh", "cosh", "tanh", "pow", "abs", "hypot",
    "factorial", "gcd", "lcm", "ceil", "floor", "fsum", "prod", "sum",
    "mean", "std", "var", "median", "linspace", "arange", "dot", "matmul",
    "einsum", "det", "inv", "eig", "eigvals", "norm", "solve", "svd",
    "cumsum", "gradient", "histogram", "bincount", "clip", "interp",
}

_FORMULA_RE = re.compile(
    r"^\s*(?:[A-Za-z_][A-Za-z0-9_\[\]\(\),'\s]{0,40})?"
    r"(?:=|\u221d|\u2264|\u2265|\u2248|\u2192|->)\s*"
    r".*[+\-*/^=<>()\u03a3\u222b\u2202\u221a].*$"
)
# RHS must look like mathematics, not a plain literal assignment
_STRING_ASSIGN_RE = re.compile(
    r"""^\s*[A-Za-z_][\w\.\[\]]*\s*=\s*(".*?"|'.*?'|True|False|None)\s*$""")
_MATH_RHS_RE = re.compile(
    r"(?:[+\-*/^]\s*\S|\b\w+\s*\([^)]*\)|\d+\s*[/^*+-]\s*\d+"
    r"|[=<>]=|\bof\b|\bin\b|\bfor\b|\bif\b|\bwhere\b|\bmax\b|\bmin\b"
    r"|\bsum\b|\bprod\b|\bexp\b|\blog\b|\bsqrt\b|\babs\b)")
_UNICODE_MATH = set("\u03a3\u222b\u2202\u221a\u221d\u2264\u2265\u2248\u2192"
                    "\u03b1\u03b2\u03b3\u03bb\u03bc\u03c0\u03c3\u03b8")


@dataclass
class PythonFormulaRecord:
    """Mathematical record extracted from one Python file."""

    path: str
    bytes: int
    lines: int
    docstring_formulas: List[str] = field(default_factory=list)
    functions: List[Dict[str, Any]] = field(default_factory=list)
    classes: List[str] = field(default_factory=list)
    imports_math: List[str] = field(default_factory=list)
    numeric_constants: List[Dict[str, Any]] = field(default_factory=list)
    operator_histogram: Dict[str, int] = field(default_factory=dict)
    math_call_histogram: Dict[str, int] = field(default_factory=dict)
    n_math_functions: int = 0
    n_expressions: int = 0
    parse_error: Optional[str] = None

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)


def _call_name(node: ast.Call) -> Optional[str]:
    f = node.func
    if isinstance(f, ast.Name):
        return f.id
    if isinstance(f, ast.Attribute):
        return f.attr
    return None


def _is_math_expr(node: ast.AST) -> bool:
    """An expression is 'math' if it has arithmetic/compare or a math call."""
    for sub in ast.walk(node):
        if isinstance(sub, (ast.BinOp, ast.UnaryOp, ast.Compare, ast.AugAssign)):
            return True
        if isinstance(sub, ast.Call):
            name = _call_name(sub)
            if name and name in _MATH_CALL_NAMES:
                return True
    return False


def _operator_of(node: ast.AST) -> List[str]:
    ops: List[str] = []
    type_map = {
        ast.Add: "add", ast.Sub: "sub", ast.Mult: "mul", ast.Div: "div",
        ast.Pow: "pow", ast.Mod: "mod", ast.FloorDiv: "floordiv",
        ast.MatMult: "matmul", ast.LShift: "lshift", ast.RShift: "rshift",
        ast.BitAnd: "band", ast.BitOr: "bor", ast.BitXor: "bxor",
        ast.Eq: "eq", ast.NotEq: "neq", ast.Lt: "lt", ast.LtE: "lte",
        ast.Gt: "gt", ast.GtE: "gte", ast.USub: "neg", ast.UAdd: "pos",
        ast.Invert: "invert", ast.Not: "not",
    }
    for sub in ast.walk(node):
        if isinstance(sub, ast.BinOp):
            name = type_map.get(type(sub.op))
            if name:
                ops.append(name)
        elif isinstance(sub, ast.UnaryOp):
            name = type_map.get(type(sub.op))
            if name:
                ops.append(name)
        elif isinstance(sub, ast.Compare):
            for op in sub.ops:
                name = type_map.get(type(op))
                if name:
                    ops.append(name)
    return ops


def _strip_comment(line: str) -> str:
    """Remove a trailing ``# ...`` comment (naive but adequate for formula lines)."""
    idx = line.find("#")
    if idx == -1:
        return line
    head = line[:idx].rstrip()
    # keep if the '#' is inside a string (e.g. a color or dict key)
    if head.count('"') % 2 == 1 or head.count("'") % 2 == 1:
        return line
    return head


def _looks_like_formula(line: str) -> bool:
    """Heuristic: the line is an equation, not prose or a literal assignment."""
    line = _strip_comment(line)
    if _STRING_ASSIGN_RE.match(line):
        return False
    if line.lstrip().startswith((">>>", "/*", "*", "-", "#")):
        # comment/doc bullets: only accept if strong math symbols present
        return any(ch in _UNICODE_MATH for ch in line)
    if any(ch in _UNICODE_MATH for ch in line):
        return True
    return bool(_MATH_RHS_RE.search(line)) and ("=" in line or "->" in line
                                               or "\u2192" in line)


def _docstring_formulas(source: str) -> List[str]:
    found: List[str] = []
    for raw in source.splitlines():
        line = raw.strip()
        if not line or len(line) > 200:
            continue
        has_unicode_math = any(ch in _UNICODE_MATH for ch in line)
        looks_like = ("=" in line or "->" in line or "\u2192" in line
                      or "\u221d" in line or "\u2248" in line)
        candidate = (has_unicode_math and any(c in line for c in "+-*/^(")) or \
                    (looks_like and _FORMULA_RE.match(line))
        if candidate and _looks_like_formula(line):
            cleaned = _strip_comment(line).strip("#* \t").strip()
            if 1 < len(cleaned) <= 160:
                found.append(cleaned)
    seen = set()
    out = []
    for f in found:
        if f not in seen:
            seen.add(f)
            out.append(f)
    return out[:40]


def extract_python_file(path: str, source: str, size: int) -> PythonFormulaRecord:
    """Extract a :class:`PythonFormulaRecord` from Python source text."""
    rec = PythonFormulaRecord(path=path, bytes=size,
                              lines=source.count("\n") + 1)
    rec.docstring_formulas = _docstring_formulas(source)
    try:
        tree = ast.parse(source)
    except SyntaxError as exc:
        rec.parse_error = f"SyntaxError: {exc}"
        return rec

    imports: set = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            for a in node.names:
                if a.name.split(".")[0] in MATH_LIBS:
                    imports.add(a.name)
        elif isinstance(node, ast.ImportFrom) and node.module:
            if node.module.split(".")[0] in MATH_LIBS:
                imports.add(node.module)
    rec.imports_math = sorted(imports)

    for node in ast.walk(tree):
        if isinstance(node, ast.ClassDef):
            rec.classes.append(node.name)

    for node in ast.walk(tree):
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            n_ops = _operator_of(node)
            math_calls = [c for c in (
                _call_name(n) for n in ast.walk(node) if isinstance(n, ast.Call)
            ) if c in _MATH_CALL_NAMES]
            is_math = bool(n_ops or math_calls)
            rec.functions.append({
                "name": node.name,
                "args": [a.arg for a in node.args.args],
                "lineno": node.lineno,
                "n_statements": sum(1 for s in ast.walk(node)
                                    if isinstance(s, ast.stmt)),
                "is_math": is_math,
                "operators": sorted(set(n_ops)),
                "math_calls": sorted(set(math_calls)),
            })
            if is_math:
                rec.n_math_functions += 1

    for node in ast.walk(tree):
        if isinstance(node, (ast.BinOp, ast.Compare)):
            for op in _operator_of(node):
                rec.operator_histogram[op] = \
                    rec.operator_histogram.get(op, 0) + 1
            if _is_math_expr(node):
                rec.n_expressions += 1
        if isinstance(node, ast.Call):
            name = _call_name(node)
            if name in _MATH_CALL_NAMES:
                rec.math_call_histogram[name] = \
                    rec.math_call_histogram.get(name, 0) + 1

    for node in tree.body:
        if isinstance(node, ast.Assign):
            if isinstance(node.value, ast.Constant) and \
               isinstance(node.value.value, (int, float)) and \
               not isinstance(node.value.value, bool):
                for t in node.targets:
                    if isinstance(t, ast.Name):
                        rec.numeric_constants.append(
                            {"name": t.id, "value": node.value.value,
                             "lineno": node.lineno})

    return rec