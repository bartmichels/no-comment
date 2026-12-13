from __future__ import annotations

import tokenize
import io
import ast
from typing import NamedTuple, List


class PythonViolation(NamedTuple):
    line_number: int
    column_number: int
    violation_kind: str


def find_python_comment_violations(source_text: str) -> List[PythonViolation]:
    violations: List[PythonViolation] = []

    try:
        source_input = io.StringIO(source_text)
        tokens = tokenize.generate_tokens(source_input.readline)

        for token in tokens:
            if token.type == tokenize.COMMENT:
                token_string = token.string
                is_shebang_on_first_line = (
                    token.start[0] == 1 and token_string.startswith("#!")
                )

                if not is_shebang_on_first_line:
                    violations.append(
                        PythonViolation(
                            line_number=token.start[0],
                            column_number=token.start[1],
                            violation_kind="comment",
                        )
                    )

    except (tokenize.TokenError, IndentationError):
        return []

    return violations


def find_python_docstring_violations(source_text: str) -> List[PythonViolation]:
    violations: List[PythonViolation] = []

    try:
        tree = ast.parse(source_text)
    except SyntaxError:
        return []

    for node in ast.walk(tree):
        is_target_node = isinstance(
            node,
            (ast.Module, ast.ClassDef, ast.FunctionDef, ast.AsyncFunctionDef),
        )

        if not is_target_node:
            continue

        if not node.body:
            continue

        first_statement = node.body[0]

        is_docstring_candidate = isinstance(first_statement, ast.Expr)
        if not is_docstring_candidate:
            continue

        is_string_constant = (
            isinstance(first_statement.value, ast.Constant)
            and isinstance(first_statement.value.value, str)
        )

        if is_string_constant:
            violations.append(
                PythonViolation(
                    line_number=first_statement.lineno,
                    column_number=first_statement.col_offset,
                    violation_kind="docstring",
                )
            )

    return violations


def find_all_python_violations(source_text: str) -> List[PythonViolation]:
    comment_violations = find_python_comment_violations(source_text)
    docstring_violations = find_python_docstring_violations(source_text)
    all_violations = comment_violations + docstring_violations
    return sorted(all_violations, key=lambda v: (v.line_number, v.column_number))
