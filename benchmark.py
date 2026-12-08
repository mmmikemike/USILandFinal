import sys
from time import perf_counter
from lexer import tokenize
from parser import parse
from symtable import check_program
from run_event import execute
from gc_heap import GCHeap
from channels import Channel, producer_consumer_driver

n = 10000
source = 'let total = 0;\n' + 'total = total + twice(2 + 3);\n' * n
print('Python:', sys.version.split()[0])
print('Input: one declaration and', n, 'assignments: total = total + twice(2 + 3);')
start = perf_counter(); tokens = tokenize(source); lex = perf_counter() - start
start = perf_counter(); ast = parse(tokens); parser = perf_counter() - start
start = perf_counter(); check_program(ast); names = perf_counter() - start
start = perf_counter(); result = execute(ast); evaluation = perf_counter() - start
assert result['total'] == n * 10
stages = {'Lexer': lex, 'Parser': parser, 'Name checks': names, 'Evaluation': evaluation}
for stage, elapsed in stages.items():
    print(f'{stage}: {elapsed * 1000:.3f} ms')
print('Largest timed stage:', max(stages, key=stages.get))
heap = GCHeap()
handles = [heap.allocate(i) for i in range(n)]
print('Heap peak live count:', heap.live_count())
for handle in handles:
    heap.decref(handle)
print('Heap after release:', heap.live_count())
assert heap.live_count() == 0
capacity = 32
channel = Channel(capacity, heap)
start = perf_counter(); delivered = producer_consumer_driver(heap, list(range(n)), channel); elapsed = perf_counter() - start
assert sorted(v for _, v in delivered) == list(range(n)) and heap.live_count() == 0
print(f'Channel capacity: {capacity}; messages: {n}; elapsed: {elapsed:.6f} s; throughput: {n / elapsed:.2f} messages/s')
