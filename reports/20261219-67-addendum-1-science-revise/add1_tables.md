## Loss accounting (per-decision averages and weighted mass)

### full

| Group | G | B | H | M | G_full | G_full-G | H+M | G=B-H residual | G_full-G=H+M residual |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| all | 0.00147344 | 0.00147344 | 0 | 0 | 0.00147344 | 0 | 0 | 0 | 0 |
| single | 0.00225099 | 0.00225099 | 0 | 0 | 0.00225099 | 0 | 0 | 0 | 0 |
| opposing | 0.00114606 | 0.00114606 | 0 | 0 | 0.00114606 | 0 | 0 | 0 | 0 |
| null | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |

| Group | B cnt | B mass | H cnt | H mass | M cnt | M mass | neutral cnt | neutral mass | other agree cnt | other agree mass |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| all | 40750 | 0.129571 | 0 | 0 | 0 | 0 | 3250 | 0.0103339 | 270500 | 0.860095 |
| single | 17750 | 0.0564388 | 0 | 0 | 0 | 0 | 1500 | 0.00476948 | 82750 | 0.263116 |
| opposing | 23000 | 0.073132 | 0 | 0 | 0 | 0 | 1750 | 0.00556439 | 179250 | 0.569952 |
| null | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 8500 | 0.027027 |

### observable

| Group | G | B | H | M | G_full | G_full-G | H+M | G=B-H residual | G_full-G=H+M residual |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| all | 0.000226053 | 0.000471937 | 0.000245883 | 0.0010015 | 0.00147344 | 0.00124739 | 0.00124739 | 0 | 0 |
| single | 0.000441373 | 0.00070266 | 0.000261287 | 0.00154833 | 0.00225099 | 0.00180961 | 0.00180961 | 0 | 0 |
| opposing | 0.000135333 | 0.000376239 | 0.000240906 | 0.000769821 | 0.00114606 | 0.00101073 | 0.00101073 | 0 | 0 |
| null | -0.000180488 | 0 | 0.000180488 | 0 | 0 | 0.000180488 | 0.000180488 | 0 | 0 |

| Group | B cnt | B mass | H cnt | H mass | M cnt | M mass | neutral cnt | neutral mass | other agree cnt | other agree mass |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| all | 7470 | 0.0294597 | 13044 | 0.0202644 | 33280 | 0.100111 | 2500 | 0.00715781 | 258206 | 0.843007 |
| single | 3018 | 0.0126171 | 4002 | 0.00550078 | 14732 | 0.0438217 | 444 | 0.00120568 | 79804 | 0.261179 |
| opposing | 4452 | 0.0168426 | 8652 | 0.0139792 | 18548 | 0.0562894 | 1824 | 0.00527832 | 170524 | 0.556259 |
| null | 0 | 0 | 390 | 0.000784433 | 0 | 0 | 232 | 0.000673813 | 7878 | 0.0255688 |

### fitted

| Group | G | B | H | M | G_full | G_full-G | H+M | G=B-H residual | G_full-G=H+M residual |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| all | 0.00012752 | 0.00061426 | 0.00048674 | 0.00085918 | 0.00147344 | 0.00134592 | 0.00134592 | 0 | 0 |
| single | 0.000442088 | 0.000941477 | 0.000499389 | 0.00130951 | 0.00225099 | 0.0018089 | 0.0018089 | 0 | 0 |
| opposing | -5.13721e-06 | 0.000476246 | 0.000481383 | 0.000669815 | 0.00114606 | 0.0011512 | 0.0011512 | 0 | 0 |
| null | -0.000463515 | 0 | 0.000463515 | 0 | 0 | 0.000463515 | 0.000463515 | 0 | 0 |

| Group | B cnt | B mass | H cnt | H mass | M cnt | M mass | neutral cnt | neutral mass | other agree cnt | other agree mass |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| all | 10757.6 | 0.0414016 | 23894.8 | 0.0366723 | 29992.4 | 0.0881692 | 3131.56 | 0.00923249 | 246724 | 0.824524 |
| single | 4369.19 | 0.0180504 | 7237.5 | 0.0100291 | 13380.8 | 0.0383884 | 647.562 | 0.00188166 | 76364.9 | 0.255975 |
| opposing | 6388.38 | 0.0233512 | 15884.1 | 0.0251004 | 16611.6 | 0.0497808 | 2236 | 0.00659784 | 162880 | 0.543818 |
| null | 0 | 0 | 773.188 | 0.00154277 | 0 | 0 | 248 | 0.000752993 | 7478.81 | 0.0247313 |

## Cancellation (C=0) worlds

- full: switch_mass=0, B_mass=0, H_mass=0, neutral_mass=0, M_mass=0, G=0, H=0
- observable: switch_mass=0.014553, B_mass=0, H_mass=0.007885, neutral_mass=0.00666799, M_mass=0, G=-4.81453e-05, H=4.81453e-05
- fitted: switch_mass=0.0229404, B_mass=0, H_mass=0.0152541, neutral_mass=0.00768626, M_mass=0, G=-0.000122218, H=0.000122218

## Ties

- full: all: immediate_mass=0.0588235 raw_count=18500, terminal_mass=0.036566 raw_count=11500; single: immediate_mass=0.0190779 raw_count=6000, terminal_mass=0.0111288 raw_count=3500; opposing: immediate_mass=0.0381558 raw_count=12000, terminal_mass=0.0238474 raw_count=7500; null: immediate_mass=0.00158983 raw_count=500, terminal_mass=0.00158983 raw_count=500
- observable: all: immediate_mass=0.0588235 raw_count=18500, terminal_mass=0.036566 raw_count=11500; single: immediate_mass=0.0190779 raw_count=6000, terminal_mass=0.0111288 raw_count=3500; opposing: immediate_mass=0.0381558 raw_count=12000, terminal_mass=0.0238474 raw_count=7500; null: immediate_mass=0.00158983 raw_count=500, terminal_mass=0.00158983 raw_count=500
- fitted: all: immediate_mass=0.0588235 raw_count=18500, terminal_mass=0.036566 raw_count=11500; single: immediate_mass=0.0190779 raw_count=6000, terminal_mass=0.0111288 raw_count=3500; opposing: immediate_mass=0.0381558 raw_count=12000, terminal_mass=0.0238474 raw_count=7500; null: immediate_mass=0.00158983 raw_count=500, terminal_mass=0.00158983 raw_count=500

## Ratios (mixture only per clarified §4I)

- G_obs/G_full = 540300397683105/3521735743766528 (15.3419%)
- G_fit/G_full = 19506672255855885/225391087601057792 (8.6546%)
- G_fit/G_obs = 1300444817057059/2305281696781248 (56.4115%)
