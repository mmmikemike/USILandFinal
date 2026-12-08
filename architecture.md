# Architecture

```mermaid
flowchart TD
 A[Saved source file] --> B[PA2 Lexer: TWICE token]
 G[PA1 BNF: twice factor] -.-> C
 B --> C[PA3 Parser: Twice AST]
 C --> D[PA4 Name checks: Twice child]
 D --> E[PA7 Evaluation: double expression]
 E --> F[Output]
 E --> H[Runtime Environment and Cells]
 I[PA5 Scope resolver] --> H
 J[PA6 Frames] --> H
 K[PA7 Parameters and closures] --> H
 L[PA8 Dispatcher] --> K
 M[PA10 Channels] --> N[PA9 GCHeap]
```
PA5–PA10 APIs are verified separately by the original checks; the arithmetic source runner does not invoke dispatch or channels unnecessarily. The extension changes grammar, lexer, parser, name checks and evaluation.
