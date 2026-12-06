# Sandbox defect at the pinned Exp 3 harness base

**Harness:** `cbf7a0030d73fbc73e2735a6b0e33f25ddf04a98`
**File:** `src/autoresearch/trackg/node_lib/ar_isolated.py`
**SHA-256:** `37d99ab092c73d885b95daa443d0b145148f0b02a6ff464e055704c39e48b610`
**Function:** `_sandbox_preexec` → `setup()`, final “read-only root” remount

## The call

```python
# lines 334–338 of ar_isolated.py at cbf7a003
_check(libc.mount(None, b"/", None,
                  ctypes.c_ulong(_bind_remount_flags(_source_mount_flags("/"), True))),
       "read-only root")
```

This passes **four** arguments. The C declaration is five arguments:

```c
int mount(const char *source, const char *target, const char *filesystemtype,
          unsigned long mountflags, const void *data);
```

Every other `libc.mount(...)` call in the same function passes five
(`..., ctypes.c_ulong(flags), None)`), including the root tmpfs mount, the `ro`/`rw` binds, the
`/proc` and `/dev` binds. The final remount is the only four-argument call. Without an explicit
`argtypes` table (`_libc()` returns `ctypes.CDLL(None, use_errno=True)` with none), the missing fifth
argument is whatever is in the fifth argument register/stack slot. On Ada that value is not a valid
pointer, so the kernel returns `EFAULT` (`Bad address`) from the remount.

`_check` reports it as:

```
OSError(14, "read-only root: Bad address")
```

and the runner wraps it as:

```
this host refuses the worker sandbox (AR_ERROR isolation: worker sandbox setup failed at pivot_root:
OSError(14, 'read-only root: Bad address')); give the no_worker_sandbox waiver ...
```

The reported step is `pivot_root` because `step` is not advanced until after the remount; the failing
system call itself is the read-only remount.

## Why the preflight cannot catch it

`preflight.py` checks the harness pin, patch files, data bytes, GPU isolation, lock and delegated
cgroup. It does not start `ar_isolated`; the sandbox is created only when the first worker run starts.
The first worker run is the campaign baseline, so the defect appears only after the campaign attempt
directory exists.

## Why Compute did not repair it in place

`ar_isolated.py` is part of the signed harness base bound by the spec's `harness_base` and
`validation_kit_frozen_sha256`. Adding `None` is a one-line fix, but it changes a signed input and
would make the run unauthorised even if the three reviewed patch files still matched. The protocol
also requires the worker sandbox; a `no_worker_sandbox` waiver is not a permitted workaround.

## Options for the coordinator

1. **Recommended — reviewed harness fix and re-pin.** Add the missing `None` data argument to the
   final remount, review it as a harness change, re-issue the spec pin (`harness_base` and the
   frozen-kit digest), then rerun preflight, both endpoint smokes and the campaign. Verify with a
   minimal reproducer in a user namespace that four arguments fail and five pass on Ada.
2. **Re-authorise on another host where the unset register happens to be zero.** Not recommended:
   the call is still undefined behaviour, the spec binds the same harness, and the failure could
   recur under a different compiler/loader state.
3. **Grant `no_worker_sandbox`.** This removes the isolation property the Exp 3 protocol requires
   (“validation-only scoring still uses the frozen parent and required isolation checks”). It would
   need an explicit author-level scope change, not a Compute decision.

## Reproduction evidence

- `pilot.log` — driver log with the full Python traceback and the runner's refusal message.
- `attempt.json` — `search.calls=0`, `stop_kind: review`, `stop` string as above,
  `seconds=2.409879251383245`, worker GPU 7 occupancy clean at start/end.
- `SANDBOX_EVIDENCE.txt` — the exact source lines, file SHA-256 and harness commit.
