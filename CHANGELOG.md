# Changelog

## 0.1.2

- Require an explicit reserve for each metric; preserve support for an explicit zero reserve.
- Reject empty, whitespace-only and non-string metric identifiers in the evaluator.
- Add eight targeted regression tests, including CLI fail-closed checks.

## 0.1.1

- Bound CLI JSON reads and integer conversion; reject non-standard numeric constants.
- Return HOLD on parser recursion errors.
- Add nine CLI regression tests.
- Preserve offline policy semantics.
- Prepare MIT licensing, contribution guidance, and automated test workflow.

## 0.1.0 — initial review candidate

- Add offline JSON policy evaluation and CLI.
- Add reserve and projected-usage checks, evidence freshness and period consistency validation.
- Add synthetic examples and regression tests.
