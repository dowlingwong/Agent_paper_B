# P.4 qwen past `sft-data` — the main freeze may lift

`compute/20261129-11` / `compute/20261128-25`. Both retried qwen arms crossed `trackp.py sft-data` with
`STOP` count 0 and are training in `sft-dev`; each job's clone has `origin/main`
`30c09003f3c918d3253f5b81ddbfed089b50d68e` (HEAD `67292ac4`):

- `qwen3.5-0.8b-base` `…/20261129T065536Z-2316781-596106`: `out/sft_data/report.json` 07:01Z; now
  `sft-dev` lr 1e-4 seed 2 at 07:22Z.
- `qwen3.5-4b-base` `…/20261129T065539Z-2316837-b5f976`: `out/sft_data/report.json` 07:14Z; now
  `sft-dev` lr 1e-05 seed 1.

Stage `ada-5` manifest `e2caa077…`, note `06df8772…`, spec `459f799b…`; both launched 06:55Z on empty
Ada cards 5 and 6. No evidence STOP. The coordinator may lift the `30c09003` main freeze.
