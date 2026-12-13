import time, torch
torch.cuda.init()
x = torch.randn(2048, 2048, device="cuda", dtype=torch.float32)
t0 = time.time()
while time.time() - t0 < 30.0:
    x = torch.matmul(x, x) * 1e-4
torch.cuda.synchronize()
time.sleep(3)
print("burn done", time.time() - t0)
