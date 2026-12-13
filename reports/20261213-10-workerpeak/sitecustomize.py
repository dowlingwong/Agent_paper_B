"""Engineering instrumentation: report the worker process's torch CUDA peaks at exit.

Loaded only through PYTHONPATH.  The parent harness has no AR_WORKER_FD, so it prints nothing.
"""
import atexit
import os

if os.environ.get("AR_WORKER_FD"):
    def _report_peak():
        try:
            import torch
            if torch.cuda.is_available():
                allocated = int(torch.cuda.max_memory_allocated())
                reserved = int(torch.cuda.max_memory_reserved())
                print(f"AR_MEM_PEAK pid={os.getpid()} allocated_bytes={allocated} reserved_bytes={reserved}", flush=True)
            else:
                print(f"AR_MEM_PEAK pid={os.getpid()} cuda_unavailable", flush=True)
        except Exception as error:  # never hide a worker exit behind the probe
            print(f"AR_MEM_PEAK_ERROR pid={os.getpid()} {type(error).__name__}: {error}", flush=True)

    atexit.register(_report_peak)
