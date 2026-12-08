# USILang Final Project — CS379

## Setup
Use Python 3.10 or newer. No external packages are required. Open a terminal in this folder.

```sh
python run_event.py examples/event.txt
python run_event.py examples/event_five.txt
python run_event.py examples/twice.txt
```
Expected attendees: 15 and 23; extension result: 14. Other declared variables are also printed. Invalid programs return nonzero exit status.

## Architecture and extension
See [architecture.md](architecture.md). Source flows through lexer, parser, name checks and PA7 evaluation. Separate environments hold declaration metadata and runtime Cells; assignment updates an existing Cell. PA5–PA10 APIs are tested separately.

`twice(expr)` evaluates its argument once and doubles it. `let x = twice(3 + 4);` produces `x = 14`. Changes: `usilang.bnf` adds a factor, `lexer.py` recognizes TWICE, `parser.py` creates a Twice node, `symtable.py` checks its child, and `parameters.py` evaluates it. Unary minus was connected to match the existing grammar. PA5's missing resolver was implemented.

## Checks
Run from this folder. Enter your own USI username when prompted.

```sh
python validate_bnf.py usilang.bnf
python test_lexer.py
python test_parser.py
python test_symtable.py
python test_scope_resolver.py
python test_frames.py
python test_parameters.py
python test_dispatcher.py
python test_gc.py
python test_channels.py
python test_extended_parser.py
python test_negative_cases.py
```
Original assertions are unchanged. See `evidence/tests.txt` for local results (temporary username localcheck, not a student submission token). Extension tests check three AST shapes and results and two malformed programs. Negative tests check lexer, parser, names, evaluation, calls and dispatch, plus CLI exit statuses.

## Measurements
Run `python benchmark.py`. Uses perf_counter, with stage times in milliseconds and channel throughput in messages/second. Input is one declaration and 10,000 repeated assignments. Heap workload allocates 10,000 independent objects then releases all references. Pure reference counting cannot collect cycles; the original GC test demonstrates this limitation. Channel workload sends 10,000 values through a capacity-32 channel. Actual local results:

Python: 3.13.5
Input: one declaration and 10000 assignments: total = total + twice(2 + 3);
Lexer: 198.244 ms
Parser: 66.975 ms
Name checks: 8.269 ms
Evaluation: 8.777 ms
Largest timed stage: Lexer
Heap peak live count: 10000
Heap after release: 0
Channel capacity: 32; messages: 10000; elapsed: 0.053604 s; throughput: 186552.29 messages/s

The lexer was the largest measured source stage because it scans the entire source and allocates tokens for each recognized item. This is a single local run; timing varies by machine.

## AI 
codex/chatgpt was used to assist this project