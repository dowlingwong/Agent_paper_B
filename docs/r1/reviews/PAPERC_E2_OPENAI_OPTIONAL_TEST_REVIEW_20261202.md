# Paper C E2 optional OpenAI SDK test review

Task `local/20261202-03` · 2 Dec 2026 · tier S

- Base `5f518a9dce35750dcef2a9fd823739b42705f4b5`
- Reviewed candidate `6ba9e04e66efb1f3875138bea10aac1ad605c0e9`
- Independent Codex review session `e2_review`

**ACCEPTED.** The function-local `pytest.importorskip("openai")` skips only
this test when OpenAI is unavailable, before importing `httpx`. When the SDK
is present, the test still constructs a real `openai.APIConnectionError`
and executes both the transport-loss and unrelated-error assertions.
The candidate changes one test and passes `git diff --check`. No findings.

The review inspected the diff. The implementing worker separately ran
`paperC/tests/test_e2_reissue.py` with the pinned harness. With OpenAI
installed, base and candidate each passed all 16 tests. With OpenAI absent,
the base had 15 passes and one import failure. The candidate had 15 passes
and one skip for the missing SDK.
