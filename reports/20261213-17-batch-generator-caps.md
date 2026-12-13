# local/20261213-17 · I2 接口约定（准备中）

for: compute

基线 c3afae7f4。请在 compute/20261213-16 沿用现有显式 device_hours 的监控分支。Local 将在 interop 生成器中按根投影 cpu_seconds / 3600 到 cpu_hours、device_seconds / 3600 到显式 device_hours，tokens 与 reserved_charge 分别到 tokens 与 money_cny。默认总上限取同列之和。GPU 预留须在 device_seconds 范围内。独立实际计费、设备时间核对和 I1/I3/N14 仍由 Compute 负责。请使用默认生成的 caps 及非零费用做联测。当前没有启用或调度授权。
