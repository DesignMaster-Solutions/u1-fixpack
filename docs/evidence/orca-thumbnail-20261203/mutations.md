# Mutation campaign

Compiler: Apple clang 21.0.0, C++17, `-O0`. Generator: universalmutator 1.14.1.
The final script run generated **191** variants in the declared scope:

| Outcome | Count | Interpretation |
| --- | ---: | --- |
| Does not compile | 115 | Invalid; excluded from behavioral results |
| Compiles, test exits 1 | 67 | Detected behavioral change |
| Compiles, test exits 0 | 9 | Reviewed below; equivalent changes |
| Timeout or other runtime error | 0 | No inconclusive executions |

The nine [surviving diffs](survivors.md) were read individually:

- 117 and 148 remove an `else` after a branch that already returns. Control flow
  and results are unchanged for every input.
- 141, 142, 90 and 91 only change whitespace in initializer lists.
- 82, 83 and 84 replace one white channel's literal `1` by `(1+1)`. The **actual**
  `ColorRGBA(float, float, float, float)` constructor clamps each channel to [0, 1],
  so both inputs construct the same white channel. No stub is involved.

Thus 67 non-equivalent compilable variants were detected, and nine equivalent
variants survived. This is a scoped result, not a whole-renderer mutation score.
The original extracted subject was restored byte-for-byte, rerun successfully,
and compared with a fresh extraction from the downloaded files. The executed
test file also matches the final repository file.

The comparator rejects non-finite actual channels explicitly; NaN cannot pass by
making a floating-point difference comparison false.
