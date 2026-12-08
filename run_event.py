import sys
from pathlib import Path
from lexer import tokenize, LexError
from parser import parse, Declaration, ParseError
from symtable import Environment, check_program, SemanticError
from parameters import Cell, evaluate, assign_through


def execute(ast):
    # Runtime cells are separate from declaration metadata.
    env = Environment()
    for statement in ast.statements:
        value = evaluate(statement.expr, env)
        if isinstance(statement, Declaration):
            env.define(statement.name, Cell(value))
        else:
            assign_through(env, statement.name, value)
    return {name: cell.value for name, cell in env._names.items()}


def run(source):
    ast = parse(tokenize(source))
    check_program(ast)
    return execute(ast)


def main():
    if len(sys.argv) != 2:
        print('Usage: python run_event.py FILE', file=sys.stderr)
        return 2
    try:
        result = run(Path(sys.argv[1]).read_text(encoding='utf-8'))
        for name, value in result.items():
            print(f'{name} = {value}')
        return 0
    except (LexError, ParseError, SemanticError, ZeroDivisionError, OSError, ValueError) as error:
        print(f'{type(error).__name__}: {error}', file=sys.stderr)
        return 1


if __name__ == '__main__':
    sys.exit(main())
