"""
PA 4: The USILang Symbol Table -- starter.

Complete Environment and check_program below. See
PA_04_The_USILang_Symbol_Table.md, Part B, for the full requirements.
"""

from typing import Optional

from parser import Assignment, BinOp, Declaration, Number, Program, Variable, Twice


class SemanticError(Exception):
    pass


class Environment:
    def __init__(self, parent: Optional["Environment"] = None) -> None:
        self.parent = parent
        self._names: dict = {}

    def define(self, name: str, line: int) -> None:
        if name in self._names:
            old_line = self._names[name]
            raise SemanticError(
                f"Duplicate declaration of '{name}' "
                f"(line {line}; originally declared line {old_line})."
            )

        self._names[name] = line

    def resolve(self, name: str) -> int:
        if name in self._names:
            return self._names[name]

        if self.parent is not None:
            return self.parent.resolve(name)

        raise SemanticError(f"Use of undeclared variable '{name}'.")


def check_program(ast: Program) -> Environment:
    env = Environment()

    def check_expr(expr):
        if isinstance(expr, Variable):
            try:
                env.resolve(expr.name)
            except SemanticError:
                raise SemanticError(
                    f"Use of undeclared variable '{expr.name}' "
                    f"(line {expr.line})."
                )

        elif isinstance(expr, BinOp):
            check_expr(expr.left)
            if expr.op != "neg":
                check_expr(expr.right)

        elif isinstance(expr, Twice):
            check_expr(expr.expr)

        elif isinstance(expr, Number):
            pass

    for statement in ast.statements:

        if isinstance(statement, Declaration):
            check_expr(statement.expr)
            env.define(statement.name, statement.line)

        elif isinstance(statement, Assignment):
            try:
                env.resolve(statement.name)
            except SemanticError:
                raise SemanticError(
                    f"Use of undeclared variable '{statement.name}' "
                    f"(line {statement.line})."
                )

            check_expr(statement.expr)

    return env