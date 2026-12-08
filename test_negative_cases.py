import subprocess
import sys
from pathlib import Path
from lexer import LexError
from parser import ParseError, Number
from symtable import SemanticError, Environment
from parameters import Closure, FunctionDecl
from dispatcher import ClassDecl, build_vtable, USIObject, dispatch
from run_event import run


def reject(label, error, action):
    try:
        action()
    except error as exc:
        print(f'PASS {label}: {type(exc).__name__}: {exc}')
    else:
        raise AssertionError(f'Expected {error.__name__}: {label}')


cases = [('bad_token', LexError), ('bad_syntax', ParseError),
         ('bad_name', SemanticError), ('zero_divide', ZeroDivisionError),
         ('bad_twice_empty', ParseError), ('bad_twice_paren', ParseError)]
for name, error in cases:
    path = Path('examples') / (name + '.txt')
    reject(name, error, lambda: run(path.read_text()))
    result = subprocess.run([sys.executable, 'run_event.py', str(path)], capture_output=True, text=True)
    assert result.returncode != 0 and error.__name__ in result.stderr
reject('duplicate declaration / names', SemanticError, lambda: run('let x = 1; let x = 2;'))
reject('extension undeclared name / names', SemanticError, lambda: run('let x = twice(y);'))
env = Environment()
closure = Closure(FunctionDecl(['x'], Number(1, 1)), env)
reject('wrong arity / calls', ValueError, lambda: closure.call([], env))
obj = USIObject(build_vtable(ClassDecl('Example', {})), {})
reject('undefined method / dispatch', AttributeError, lambda: dispatch(obj, 'missing', [], env))
for name, expected in [('event', 'attendees = 15'), ('event_five', 'attendees = 23'), ('twice', 'result = 14')]:
    result = subprocess.run([sys.executable, 'run_event.py', f'examples/{name}.txt'], capture_output=True, text=True)
    assert result.returncode == 0 and expected in result.stdout
    print('PASS CLI:', name, expected)
print('NEGATIVE_CASES_VERIFIED')
