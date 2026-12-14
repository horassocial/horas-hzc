# Contributing to HZC

HZC is a small, offline quota policy evaluator. Changes should preserve deterministic results, the standard-library-only runtime, and fail-closed behavior for invalid evidence.

1. Describe the problem and expected behavior in an issue (once the repository is available).
2. Work on a separate branch. Keep changes focused and include regression tests.
3. Run `python -B -m unittest discover -s tests -v` from the repository root (Windows: `py -3 -B -m unittest discover -s tests -v`).
4. Explain behavior changes, compatibility risks, and any limitations in the proposed pull request.

Examples must be synthetic. Do not include real accounts, tokens, billing exports, private source code, or user data. Do not add dependencies, network calls, or enforcement features without discussing scope first. By submitting a contribution, you agree to license it under this project's MIT license and confirm that you have the right to contribute it.

The maintainer is Els Siagian. Reviews are best-effort; no response-time or acceptance guarantee is made.
