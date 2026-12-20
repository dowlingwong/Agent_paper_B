"""CPU-only STUB of the few torch calls made by b4f_proof_hold.cuda_hold (compute/20261219-75 add. 110).

Used only for the scratch-root Ada CPU run proof-cpu-01-t95-injob. It imports no CUDA library, opens no
GPU context and touches no device: every "device" fact is synthesised. The bound UUID comes from
CUDA_VISIBLE_DEVICES, which the lane service sets to the card the binder bound in the scratch journal.
A hold record made with this stub says device_name "STUB-NO-CUDA" and torch "0+stub.no.cuda".
"""
import os

STUB = True
__version__ = "0+stub.no.cuda"
float32 = "float32"


class _Version:
    cuda = None


version = _Version()


class device:  # noqa: N801 - mirrors torch.device
    def __init__(self, kind, index=0):
        self.type, self.index = kind, index


class _Bool:
    def __init__(self, v):
        self.v = bool(v)

    def item(self):
        return self.v


class _Scalar:
    def __init__(self, v):
        self.v = v

    def __eq__(self, other):
        return _Bool(self.v == other)


class _Tensor:
    def __init__(self, n):
        self.n = n
        self.zeroed = False

    def sum(self):
        return _Scalar(0.0 if self.zeroed else float(self.n * (self.n - 1) // 2))

    def zero_(self):
        self.zeroed = True
        return self


def arange(n, dtype=None, device=None):  # noqa: A002 - mirrors torch.arange
    return _Tensor(int(n))


class _Props:
    def __init__(self):
        cvd = os.environ.get("CUDA_VISIBLE_DEVICES", "")
        self.name = "STUB-NO-CUDA"
        self.uuid = cvd[4:] if cvd.lower().startswith("gpu-") else cvd
        self.total_memory = 0


class cuda:  # noqa: N801 - mirrors the torch.cuda namespace
    @staticmethod
    def is_available():
        return bool(os.environ.get("CUDA_VISIBLE_DEVICES"))

    @staticmethod
    def device_count():
        v = os.environ.get("CUDA_VISIBLE_DEVICES", "")
        return len([x for x in v.split(",") if x])

    @staticmethod
    def init():
        return None

    @staticmethod
    def get_device_properties(dev):
        return _Props()

    @staticmethod
    def synchronize(dev=None):
        return None

    @staticmethod
    def empty_cache():
        return None

    @staticmethod
    def get_device_capability(dev=None):
        return (0, 0)

    @staticmethod
    def memory_allocated(dev=None):
        return 0

    @staticmethod
    def memory_reserved(dev=None):
        return 0
