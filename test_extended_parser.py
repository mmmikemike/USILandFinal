from lexer import tokenize
from parser import parse, Twice, Number, BinOp, ParseError
from run_event import run

cases = [('let x = twice(3);', Number, 6),
         ('let x = twice(2 + 3);', BinOp, 10),
         ('let x = twice(twice(4));', Twice, 16)]
for source, shape, expected in cases:
    expr = parse(tokenize(source)).statements[0].expr
    assert isinstance(expr, Twice) and isinstance(expr.expr, shape)
    assert run(source)['x'] == expected
    print('PASS:', source)
for source in ['let x = twice();', 'let x = twice(2;']:
    try:
        parse(tokenize(source))
    except ParseError:
        print('PASS rejected:', source)
    else:
        raise AssertionError(source)
print('EXTENSION_VERIFIED')
