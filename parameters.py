from parser import BinOp, Number, Variable, Twice
from symtable import Environment


class Cell:
    def __init__(self, value):
        self.value = value


class FunctionDecl:
    def __init__(self, params, body):
        self.params = params
        self.body = body


def evaluate(node, env):
    if isinstance(node, Twice):
        return 2 * evaluate(node.expr, env)

    if isinstance(node, Number):
        return node.value

    if isinstance(node, Variable):
        value = env.resolve(node.name)
        return value.value if isinstance(value, Cell) else value

    if isinstance(node, BinOp):
        if node.op == "neg":
            return -evaluate(node.left, env)

        a = evaluate(node.left, env)
        b = evaluate(node.right, env)

        if node.op == "+":
            return a + b
        if node.op == "-":
            return a - b
        if node.op == "*":
            return a * b
        if node.op == "/":
            return a / b

    raise ValueError("Invalid expression")


def assign_through(env, name, value):
    cell = env.resolve(name)
    if not isinstance(cell, Cell):
        raise TypeError("Not a Cell")
    cell.value = value


def bind_parameters(param_specs, arg_nodes, caller_env, callee_record):
    env = callee_record.locals_env
    callee_record.pending_writeback = []

    if len(param_specs) != len(arg_nodes):
        raise ValueError("Wrong number of arguments")

    for (name, mode), arg in zip(param_specs, arg_nodes):

        if mode == "value":
            env.define(name, Cell(evaluate(arg, caller_env)))

        elif mode == "reference":
            if not isinstance(arg, Variable):
                raise TypeError("Must be a variable")

            cell = caller_env.resolve(arg.name)
            if not isinstance(cell, Cell):
                raise TypeError("Must be a Cell")

            env.define(name, cell)

        elif mode == "value-result":
            if not isinstance(arg, Variable):
                raise TypeError("Must be a variable")

            cell = caller_env.resolve(arg.name)
            if not isinstance(cell, Cell):
                raise TypeError("Must be a Cell")

            env.define(name, Cell(cell.value))
            callee_record.pending_writeback.append((name, cell))

        else:
            raise ValueError("Unknown mode")


def commit_value_result(callee_record, caller_env):
    for name, cell in callee_record.pending_writeback:
        value = callee_record.locals_env.resolve(name)
        cell.value = value.value

    callee_record.pending_writeback = []


class Closure:
    def __init__(self, declaration, defining_env):
        self.declaration = declaration
        self.defining_env = defining_env

    def call(self, args, caller_env):
        if len(args) != len(self.declaration.params):
            raise ValueError("Wrong number of arguments")

        env = Environment(parent=self.defining_env)

        for name, value in zip(self.declaration.params, args):
            env.define(name, Cell(value))

        return evaluate(self.declaration.body, env)