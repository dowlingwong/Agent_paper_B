import json
import os
import sys

import torch

n = torch.cuda.device_count()
row = {
    "visible": os.environ.get("CUDA_VISIBLE_DEVICES"),
    "device_order": os.environ.get("CUDA_DEVICE_ORDER"),
    "count": n,
    "torch": torch.__version__,
    "cuda": torch.version.cuda,
}
if n:
    props = torch.cuda.get_device_properties(0)
    for attribute in ("name", "uuid", "pci_bus_id", "total_memory", "multi_processor_count"):
        row[attribute] = str(getattr(props, attribute, None))
print(json.dumps(row, sort_keys=True))
