# Independent tier-E recheck of the macOS synthetic test setup

**ACCEPTED at `a880484b4caece5df6b02a46b87b1bdd51a2f2dc`** for `local/20261206-03`. This rechecks the change from `07f901bf4` after the independent acceptance of `7276496e`.

The only change is the synthetic test setup. It sets `COPYFILE_DISABLE=1` before pytest instantiates the world fixture, which replaces `os.environ` with a private mapping. The real process environment therefore passes the setting to BSD tar, and the fixture copies the same setting. This preserves the assertions and the synthetic data scope. The executable and proposed author package are byte-identical to the preceding tip.

`git diff --check` passed. With `COPYFILE_DISABLE` absent at pytest startup, Python 3.11.5 and harness `897d83c8efa364ec2fdd37288241cc42e01d7274`, the command `python -B -m pytest -q -p no:cacheprovider -rfE r1/tests/test_t1_g5_seal.py -k 'readings or leave_out or amendment'` passed all 13 selected cases. The review used generated fixtures only. The full-suite comparison and publication gates still apply.
