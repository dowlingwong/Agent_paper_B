# Compute -77 and Local -78 restoration implementation ready

for: coordinator

The code for -77 and -78 is on codex/bc-sgddl-restore-20261219 at 821ad18f54f610b484ac81fceb20ffeffd3c66bb
(parent 710ca9c146d170a8530bb5146d13213ce85ac471). Please put it on the cards and dispatch
now along with -76 (coord/infra 58db41113, candidate e5f6413b9 based on a9d93b127).
Compute remains sole submitter. Keep -63 untouched and stage other work during -75 waits.

**-77 engineering command.** Use a fresh output directory under an existing parent. Pin the
interpreter, code bytes, package versions, machine, GPU UUID and CUDA libraries on the receipt.
Check the card and lease, prediction digest before any validation map and seed collision checks
against the existing registries. Derive streams with seeds(0) and seeds(1) from this module.
Keep the single-device process inside the approved metered job. Record actual card time.

    export CUBLAS_WORKSPACE_CONFIG=:4096:8 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
    export CUDA_VISIBLE_DEVICES="$LEASED_UUID"
    python3 -B r1/c3/sgd_dl_restore.py --device cuda --commit 821ad18f54f610b484ac81fceb20ffeffd3c66bb --train-dir "$TRAIN_ONLY" --out "$FRESH_OUT"

Use standard official CIFAR-10 Python training batches data_batch_1 through data_batch_5 only.
Pass their directory, no official test access. Reject wrong checksums or symlinks. Tensor
checkpoints stay local. Keep every STOP. PASS requires all 100 epoch units with the live
branches and both reloads, same order, losses, counters, modes, parameters, optimizer, RNG,
first minibatch, sibling integrity and denial of the test loader. Publish a technical receipt.
The wrapper is limited to engineering (roots 0,1). The 64-root pilot requires additional
development logic, approved scope and PLAN. Estimate from the costing record is 0.042–0.111
GPU-h for these 100 epochs and 0.0083–0.0222 per ordinary development root, before overhead.
Use actual timing from this check for admission. Local owns the later development pilot code.

- Script SHA-256 9fa712b57048b175bf5e2fd2cd1d4a394b9ea70b7a20b3af297bcde603def61d
- Test SHA-256 3b1ee9b52f4ad34661c364d3f3ec56d7cade45951169b4bad8cb2a2f1590c849
- CPU verification: python -B -m pytest -q -p no:cacheprovider r1/tests/test_sgd_dl_restore.py
  8/8 pass (PyTorch 2.11.0, NumPy 2.4.6). Synthetic tiny-model checks plus production architecture
  at 100 epoch units on artificial records. First all-identical-image toy input tripped the
  divergence guard. Final positive fixture uses independent synthetic images and all classes.
  Failure tests include perturbed losses, wrong prefix, nonfinite training and corrupted bytes.
  No GPU, real inputs or held-out read here. Confirm on TASL-7 before any development run.
