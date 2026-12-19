# C3 arms-frozen record (sweep-2 analysis preregistration §4 step 4)

Written by `r1/c3/arms_freeze.py` (AI-assisted, Claude). Nothing in it changes after it is committed; the test release row cites its sha256. The JSON block below is the record; `python -m r1.c3.arms_freeze check --record <this file>` checks it.

```json
{
 "a3_settings": {
  "calibration": "temperature",
  "twin_weight": "mode_group"
 },
 "amendments": [
  {
   "path": "docs/r1/authorizations/C3_SWEEP2_PREREG_AMENDMENT_POSTFREEZE_20261123.md",
   "plan_row": "R1-POSTFREEZE-READS",
   "sha256": "ef35a3499c18cc9dcac73fc1fe96e068b6c270687ba25b22031f5d45ca958a51"
  }
 ],
 "arms": {
  "A3": {
   "arm": "A3",
   "calibration": {
    "path": "arms_t1_20261206/a3/A3/calibration.json",
    "sha256": "dcc60720dcbdb2371a8a13061357c715d3f2c98ac0f4dcede21aa5a4eedb78d8"
   },
   "calibration_mode": "temperature",
   "checkpoint": {
    "path": "arms_t1_20261206/a3/A3/model.txt",
    "sha256": "0f54e1ae3bba649a1bf8beb07a26b5b64fb0a2e87eb1eef3952b4865152a5bf3"
   },
   "code_commit": "282b85745cf33c79e43d7fd505de0ec7ae799535",
   "family": "A3 LightGBM (arms.LGBMPrior defaults)",
   "inputs": {
    "g5": {
     "receipt_sha256": "aa65bceb822a45c077493220223dd352a08828911710d462b1ca85768ff08604",
     "table_proposals_sha256": "e00dcaaa8590fad716cee165f1cd579dd9efb7f33219e253e705794f4f334e88",
     "traindev_partition_sha256": "08db6e051f3f9ee624207052b01219cc56a1d2f95d7e179b45bb5d1c67ab99f2"
    },
    "sweep1": {
     "receipt_sha256": "f06e37a95266aa3267f978dd1d471722f418c1b6b34f6212df6dfd2b7eb665c1",
     "table_proposals_sha256": "d0048567a4bedb8618bc174b0103ba07e71194de853c883d16699dab9afcd1d5",
     "traindev_partition_sha256": "6a6327a3731dc2d874822e009f3b2d84fbf1a6cbabfef505c657f90b14fd7b2a"
    },
    "sweep2": {
     "receipt_sha256": "de95b218486e39369f5143637de904d1f73ae18c13d31a9a1aebaa4072ed2d9c",
     "table_proposals_sha256": "379b17ca0783571f87724fc1687d02dfb4084d7ebcec69ab296e855de02197d9",
     "traindev_partition_sha256": "7487b627e40edae37022f4467a60867b09bdbd395e61caa20302c090d8e5fe82"
    }
   },
   "n_predictions": 6658,
   "params": {
    "columns": [
     "node_code",
     "key_code",
     "model_type_code",
     "new_cat_code",
     "rows_log",
     "n_features",
     "n_classes",
     "minority",
     "old_num",
     "new_num",
     "log_ratio",
     "direction",
     "structural",
     "active_key",
     "cfg_equals_incumbent",
     "active_equals_incumbent",
     "active_seen_before",
     "full_seen_before",
     "key_edit_count",
     "last_key_delta_z",
     "last_key_kept",
     "keeps_so_far",
     "trials_since_keep",
     "recorded_gain_z",
     "budget_frac_left",
     "budget_index",
     "memory_on",
     "invalid_so_far",
     "same_edit_count",
     "reverse_of_last_key_edit"
    ],
    "lgbm": {
     "bagging_fraction": 1.0,
     "deterministic": true,
     "feature_fraction": 0.9,
     "lambda_l2": 1.0,
     "learning_rate": 0.05,
     "min_data_in_leaf": 5,
     "min_sum_hessian_in_leaf": 0.001,
     "num_class": 12,
     "num_leaves": 4,
     "num_threads": 1,
     "objective": "multiclass",
     "seed": 0,
     "verbose": -1
    },
    "rounds": 80
   },
   "predictions": {
    "path": "arms_t1_20261206/a3/A3/predictions.json",
    "sha256": "ba72b524af72835f7c1014b35c8ab0101959717ae59d24c2a1857b000258e14b"
   },
   "preselect": {
    "choice": "sweep2_only",
    "dev_values": {
     "pooled": 0.13284983841805587,
     "sweep2_only": 0.14136170059290457
    }
   },
   "role": "primary",
   "selection": {
    "path": "arms_t1_20261206/a3/A3/selection.json",
    "sha256": "9e98825eb0cb96497e0b5111ad18f348e4a926a0184e32217dbea0185d9655bc"
   },
   "toolchain": {
    "lightgbm": "4.7.0",
    "numpy": "2.4.4",
    "python": "3.13.15"
   },
   "twin_weight": "mode_group"
  },
  "A3@lono:digits_mlp": {
   "arm": "A3@lono:digits_mlp",
   "calibration": {
    "path": "arms_t1_20261206/a3/A3__lono__digits_mlp/calibration.json",
    "sha256": "8e6c6eb1f12ed27f9a6f27b70495fd2e2048c6a3abb13964a3b506338a141079"
   },
   "calibration_mode": "temperature",
   "checkpoint": {
    "path": "arms_t1_20261206/a3/A3__lono__digits_mlp/model.txt",
    "sha256": "be9a8022eb5fe641e122879d3af5721819aba12508044bb6b405cce94919805f"
   },
   "code_commit": "282b85745cf33c79e43d7fd505de0ec7ae799535",
   "family": "A3 LightGBM (arms.LGBMPrior defaults)",
   "inputs": {
    "g5": {
     "receipt_sha256": "aa65bceb822a45c077493220223dd352a08828911710d462b1ca85768ff08604",
     "table_proposals_sha256": "e00dcaaa8590fad716cee165f1cd579dd9efb7f33219e253e705794f4f334e88",
     "traindev_partition_sha256": "08db6e051f3f9ee624207052b01219cc56a1d2f95d7e179b45bb5d1c67ab99f2"
    },
    "sweep1": {
     "receipt_sha256": "f06e37a95266aa3267f978dd1d471722f418c1b6b34f6212df6dfd2b7eb665c1",
     "table_proposals_sha256": "d0048567a4bedb8618bc174b0103ba07e71194de853c883d16699dab9afcd1d5",
     "traindev_partition_sha256": "6a6327a3731dc2d874822e009f3b2d84fbf1a6cbabfef505c657f90b14fd7b2a"
    },
    "sweep2": {
     "receipt_sha256": "de95b218486e39369f5143637de904d1f73ae18c13d31a9a1aebaa4072ed2d9c",
     "table_proposals_sha256": "379b17ca0783571f87724fc1687d02dfb4084d7ebcec69ab296e855de02197d9",
     "traindev_partition_sha256": "7487b627e40edae37022f4467a60867b09bdbd395e61caa20302c090d8e5fe82"
    }
   },
   "n_predictions": 684,
   "params": {
    "columns": [
     "node_code",
     "key_code",
     "model_type_code",
     "new_cat_code",
     "rows_log",
     "n_features",
     "n_classes",
     "minority",
     "old_num",
     "new_num",
     "log_ratio",
     "direction",
     "structural",
     "active_key",
     "cfg_equals_incumbent",
     "active_equals_incumbent",
     "active_seen_before",
     "full_seen_before",
     "key_edit_count",
     "last_key_delta_z",
     "last_key_kept",
     "keeps_so_far",
     "trials_since_keep",
     "recorded_gain_z",
     "budget_frac_left",
     "budget_index",
     "memory_on",
     "invalid_so_far",
     "same_edit_count",
     "reverse_of_last_key_edit"
    ],
    "lgbm": {
     "bagging_fraction": 1.0,
     "deterministic": true,
     "feature_fraction": 0.9,
     "lambda_l2": 1.0,
     "learning_rate": 0.05,
     "min_data_in_leaf": 5,
     "min_sum_hessian_in_leaf": 0.001,
     "num_class": 12,
     "num_leaves": 4,
     "num_threads": 1,
     "objective": "multiclass",
     "seed": 0,
     "verbose": -1
    },
    "rounds": 80
   },
   "predictions": {
    "path": "arms_t1_20261206/a3/A3__lono__digits_mlp/predictions.json",
    "sha256": "ca4e046b747c236fe8bdf2be7699c47c57e07e12ebb77bdf29dc44e768633386"
   },
   "preselect": {
    "choice": "sweep2_only",
    "dev_values": {
     "pooled": 0.12341246383467906,
     "sweep2_only": 0.13938408222561136
    }
   },
   "role": "fold",
   "selection": {
    "path": "arms_t1_20261206/a3/A3__lono__digits_mlp/selection.json",
    "sha256": "f84fc952ef69f016438c447b1c17bd73e40d3e96cd9aa7901434b38363bf7fa5"
   },
   "toolchain": {
    "lightgbm": "4.7.0",
    "numpy": "2.4.4",
    "python": "3.13.15"
   },
   "twin_weight": "mode_group"
  },
  "A3@lono:openml_breast_w": {
   "arm": "A3@lono:openml_breast_w",
   "calibration": {
    "path": "arms_t1_20261206/a3/A3__lono__openml_breast_w/calibration.json",
    "sha256": "ba0a650b2862b1d655d385dc742b4e5d4ff989db25b235f3e29e274c3f7ec9b6"
   },
   "calibration_mode": "temperature",
   "checkpoint": {
    "path": "arms_t1_20261206/a3/A3__lono__openml_breast_w/model.txt",
    "sha256": "8b36cabf32ba2af9f29040a72e568205170669f15ba1745595df1d7307f8e7ba"
   },
   "code_commit": "282b85745cf33c79e43d7fd505de0ec7ae799535",
   "family": "A3 LightGBM (arms.LGBMPrior defaults)",
   "inputs": {
    "g5": {
     "receipt_sha256": "aa65bceb822a45c077493220223dd352a08828911710d462b1ca85768ff08604",
     "table_proposals_sha256": "e00dcaaa8590fad716cee165f1cd579dd9efb7f33219e253e705794f4f334e88",
     "traindev_partition_sha256": "08db6e051f3f9ee624207052b01219cc56a1d2f95d7e179b45bb5d1c67ab99f2"
    },
    "sweep1": {
     "receipt_sha256": "f06e37a95266aa3267f978dd1d471722f418c1b6b34f6212df6dfd2b7eb665c1",
     "table_proposals_sha256": "d0048567a4bedb8618bc174b0103ba07e71194de853c883d16699dab9afcd1d5",
     "traindev_partition_sha256": "6a6327a3731dc2d874822e009f3b2d84fbf1a6cbabfef505c657f90b14fd7b2a"
    },
    "sweep2": {
     "receipt_sha256": "de95b218486e39369f5143637de904d1f73ae18c13d31a9a1aebaa4072ed2d9c",
     "table_proposals_sha256": "379b17ca0783571f87724fc1687d02dfb4084d7ebcec69ab296e855de02197d9",
     "traindev_partition_sha256": "7487b627e40edae37022f4467a60867b09bdbd395e61caa20302c090d8e5fe82"
    }
   },
   "n_predictions": 596,
   "params": {
    "columns": [
     "node_code",
     "key_code",
     "model_type_code",
     "new_cat_code",
     "rows_log",
     "n_features",
     "n_classes",
     "minority",
     "old_num",
     "new_num",
     "log_ratio",
     "direction",
     "structural",
     "active_key",
     "cfg_equals_incumbent",
     "active_equals_incumbent",
     "active_seen_before",
     "full_seen_before",
     "key_edit_count",
     "last_key_delta_z",
     "last_key_kept",
     "keeps_so_far",
     "trials_since_keep",
     "recorded_gain_z",
     "budget_frac_left",
     "budget_index",
     "memory_on",
     "invalid_so_far",
     "same_edit_count",
     "reverse_of_last_key_edit"
    ],
    "lgbm": {
     "bagging_fraction": 1.0,
     "deterministic": true,
     "feature_fraction": 0.9,
     "lambda_l2": 1.0,
     "learning_rate": 0.05,
     "min_data_in_leaf": 5,
     "min_sum_hessian_in_leaf": 0.001,
     "num_class": 12,
     "num_leaves": 4,
     "num_threads": 1,
     "objective": "multiclass",
     "seed": 0,
     "verbose": -1
    },
    "rounds": 80
   },
   "predictions": {
    "path": "arms_t1_20261206/a3/A3__lono__openml_breast_w/predictions.json",
    "sha256": "8659900aabe0ce1c0f9d623c79ffe65d5aca0bc97bd21451ce173e3804fdb6a2"
   },
   "preselect": {
    "choice": "sweep2_only",
    "dev_values": {
     "pooled": 0.13951379653424584,
     "sweep2_only": 0.1585898184104507
    }
   },
   "role": "fold",
   "selection": {
    "path": "arms_t1_20261206/a3/A3__lono__openml_breast_w/selection.json",
    "sha256": "247b9a18e5b6d2eb7247d4c4410fced4e89d029f0e3f672a1343ad2304e614c8"
   },
   "toolchain": {
    "lightgbm": "4.7.0",
    "numpy": "2.4.4",
    "python": "3.13.15"
   },
   "twin_weight": "mode_group"
  },
  "A3@lono:openml_climate": {
   "arm": "A3@lono:openml_climate",
   "calibration": {
    "path": "arms_t1_20261206/a3/A3__lono__openml_climate/calibration.json",
    "sha256": "69d26578178fd16afd86fbcfd41e2e0eeb70ebbe4f8b6e7f9ff26bd832c52350"
   },
   "calibration_mode": "temperature",
   "checkpoint": {
    "path": "arms_t1_20261206/a3/A3__lono__openml_climate/model.txt",
    "sha256": "4f4f2ef8ee64da5d70efb86cceb0b45a9311174a3d87f6f14df149a43d17b009"
   },
   "code_commit": "282b85745cf33c79e43d7fd505de0ec7ae799535",
   "family": "A3 LightGBM (arms.LGBMPrior defaults)",
   "inputs": {
    "g5": {
     "receipt_sha256": "aa65bceb822a45c077493220223dd352a08828911710d462b1ca85768ff08604",
     "table_proposals_sha256": "e00dcaaa8590fad716cee165f1cd579dd9efb7f33219e253e705794f4f334e88",
     "traindev_partition_sha256": "08db6e051f3f9ee624207052b01219cc56a1d2f95d7e179b45bb5d1c67ab99f2"
    },
    "sweep1": {
     "receipt_sha256": "f06e37a95266aa3267f978dd1d471722f418c1b6b34f6212df6dfd2b7eb665c1",
     "table_proposals_sha256": "d0048567a4bedb8618bc174b0103ba07e71194de853c883d16699dab9afcd1d5",
     "traindev_partition_sha256": "6a6327a3731dc2d874822e009f3b2d84fbf1a6cbabfef505c657f90b14fd7b2a"
    },
    "sweep2": {
     "receipt_sha256": "de95b218486e39369f5143637de904d1f73ae18c13d31a9a1aebaa4072ed2d9c",
     "table_proposals_sha256": "379b17ca0783571f87724fc1687d02dfb4084d7ebcec69ab296e855de02197d9",
     "traindev_partition_sha256": "7487b627e40edae37022f4467a60867b09bdbd395e61caa20302c090d8e5fe82"
    }
   },
   "n_predictions": 600,
   "params": {
    "columns": [
     "node_code",
     "key_code",
     "model_type_code",
     "new_cat_code",
     "rows_log",
     "n_features",
     "n_classes",
     "minority",
     "old_num",
     "new_num",
     "log_ratio",
     "direction",
     "structural",
     "active_key",
     "cfg_equals_incumbent",
     "active_equals_incumbent",
     "active_seen_before",
     "full_seen_before",
     "key_edit_count",
     "last_key_delta_z",
     "last_key_kept",
     "keeps_so_far",
     "trials_since_keep",
     "recorded_gain_z",
     "budget_frac_left",
     "budget_index",
     "memory_on",
     "invalid_so_far",
     "same_edit_count",
     "reverse_of_last_key_edit"
    ],
    "lgbm": {
     "bagging_fraction": 1.0,
     "deterministic": true,
     "feature_fraction": 0.9,
     "lambda_l2": 1.0,
     "learning_rate": 0.05,
     "min_data_in_leaf": 5,
     "min_sum_hessian_in_leaf": 0.001,
     "num_class": 12,
     "num_leaves": 4,
     "num_threads": 1,
     "objective": "multiclass",
     "seed": 0,
     "verbose": -1
    },
    "rounds": 80
   },
   "predictions": {
    "path": "arms_t1_20261206/a3/A3__lono__openml_climate/predictions.json",
    "sha256": "fa342378ee47e0087218ae87a655b84c2b41d574b24451a9b931ef8e68fc90e2"
   },
   "preselect": {
    "choice": "sweep2_only",
    "dev_values": {
     "pooled": 0.14061129603363323,
     "sweep2_only": 0.16360508797330814
    }
   },
   "role": "fold",
   "selection": {
    "path": "arms_t1_20261206/a3/A3__lono__openml_climate/selection.json",
    "sha256": "c0a9dea9fc04061ad1f7d011a82ff01c483f693458bdc8b1eb0a4221cd04c7d9"
   },
   "toolchain": {
    "lightgbm": "4.7.0",
    "numpy": "2.4.4",
    "python": "3.13.15"
   },
   "twin_weight": "mode_group"
  },
  "A3@lono:openml_credit_approval": {
   "arm": "A3@lono:openml_credit_approval",
   "calibration": {
    "path": "arms_t1_20261206/a3/A3__lono__openml_credit_approval/calibration.json",
    "sha256": "495cc201c74b3eb9c85c0e83fd813f2c229ed8b29b54226bfa66bcc10aa6a8bf"
   },
   "calibration_mode": "temperature",
   "checkpoint": {
    "path": "arms_t1_20261206/a3/A3__lono__openml_credit_approval/model.txt",
    "sha256": "acdede833cc6a2b53a5165dbdb77e875932415e5c9e248cde4140c7ede0e2d37"
   },
   "code_commit": "282b85745cf33c79e43d7fd505de0ec7ae799535",
   "family": "A3 LightGBM (arms.LGBMPrior defaults)",
   "inputs": {
    "g5": {
     "receipt_sha256": "aa65bceb822a45c077493220223dd352a08828911710d462b1ca85768ff08604",
     "table_proposals_sha256": "e00dcaaa8590fad716cee165f1cd579dd9efb7f33219e253e705794f4f334e88",
     "traindev_partition_sha256": "08db6e051f3f9ee624207052b01219cc56a1d2f95d7e179b45bb5d1c67ab99f2"
    },
    "sweep1": {
     "receipt_sha256": "f06e37a95266aa3267f978dd1d471722f418c1b6b34f6212df6dfd2b7eb665c1",
     "table_proposals_sha256": "d0048567a4bedb8618bc174b0103ba07e71194de853c883d16699dab9afcd1d5",
     "traindev_partition_sha256": "6a6327a3731dc2d874822e009f3b2d84fbf1a6cbabfef505c657f90b14fd7b2a"
    },
    "sweep2": {
     "receipt_sha256": "de95b218486e39369f5143637de904d1f73ae18c13d31a9a1aebaa4072ed2d9c",
     "table_proposals_sha256": "379b17ca0783571f87724fc1687d02dfb4084d7ebcec69ab296e855de02197d9",
     "traindev_partition_sha256": "7487b627e40edae37022f4467a60867b09bdbd395e61caa20302c090d8e5fe82"
    }
   },
   "n_predictions": 585,
   "params": {
    "columns": [
     "node_code",
     "key_code",
     "model_type_code",
     "new_cat_code",
     "rows_log",
     "n_features",
     "n_classes",
     "minority",
     "old_num",
     "new_num",
     "log_ratio",
     "direction",
     "structural",
     "active_key",
     "cfg_equals_incumbent",
     "active_equals_incumbent",
     "active_seen_before",
     "full_seen_before",
     "key_edit_count",
     "last_key_delta_z",
     "last_key_kept",
     "keeps_so_far",
     "trials_since_keep",
     "recorded_gain_z",
     "budget_frac_left",
     "budget_index",
     "memory_on",
     "invalid_so_far",
     "same_edit_count",
     "reverse_of_last_key_edit"
    ],
    "lgbm": {
     "bagging_fraction": 1.0,
     "deterministic": true,
     "feature_fraction": 0.9,
     "lambda_l2": 1.0,
     "learning_rate": 0.05,
     "min_data_in_leaf": 5,
     "min_sum_hessian_in_leaf": 0.001,
     "num_class": 12,
     "num_leaves": 4,
     "num_threads": 1,
     "objective": "multiclass",
     "seed": 0,
     "verbose": -1
    },
    "rounds": 80
   },
   "predictions": {
    "path": "arms_t1_20261206/a3/A3__lono__openml_credit_approval/predictions.json",
    "sha256": "472685cdd2e8c1dc1d099cbc20fdbff7e2301e1f0eac4aa01d9dc7aba20604df"
   },
   "preselect": {
    "choice": "sweep2_only",
    "dev_values": {
     "pooled": 0.10705555609563516,
     "sweep2_only": 0.12263721599762366
    }
   },
   "role": "fold",
   "selection": {
    "path": "arms_t1_20261206/a3/A3__lono__openml_credit_approval/selection.json",
    "sha256": "f7377c0843b744f016f1f73576ba726411ac55f33a59e04640c66d9d748f1305"
   },
   "toolchain": {
    "lightgbm": "4.7.0",
    "numpy": "2.4.4",
    "python": "3.13.15"
   },
   "twin_weight": "mode_group"
  },
  "A3@lono:openml_ionosphere": {
   "arm": "A3@lono:openml_ionosphere",
   "calibration": {
    "path": "arms_t1_20261206/a3/A3__lono__openml_ionosphere/calibration.json",
    "sha256": "b806f5d9606de16507a45d368cd01d19561600198c1404654f01b8c1b85b666f"
   },
   "calibration_mode": "temperature",
   "checkpoint": {
    "path": "arms_t1_20261206/a3/A3__lono__openml_ionosphere/model.txt",
    "sha256": "e548cf9aa14de4456f86b199bacec540dc5530ee403a6b4f76120066aa6ccc00"
   },
   "code_commit": "282b85745cf33c79e43d7fd505de0ec7ae799535",
   "family": "A3 LightGBM (arms.LGBMPrior defaults)",
   "inputs": {
    "g5": {
     "receipt_sha256": "aa65bceb822a45c077493220223dd352a08828911710d462b1ca85768ff08604",
     "table_proposals_sha256": "e00dcaaa8590fad716cee165f1cd579dd9efb7f33219e253e705794f4f334e88",
     "traindev_partition_sha256": "08db6e051f3f9ee624207052b01219cc56a1d2f95d7e179b45bb5d1c67ab99f2"
    },
    "sweep1": {
     "receipt_sha256": "f06e37a95266aa3267f978dd1d471722f418c1b6b34f6212df6dfd2b7eb665c1",
     "table_proposals_sha256": "d0048567a4bedb8618bc174b0103ba07e71194de853c883d16699dab9afcd1d5",
     "traindev_partition_sha256": "6a6327a3731dc2d874822e009f3b2d84fbf1a6cbabfef505c657f90b14fd7b2a"
    },
    "sweep2": {
     "receipt_sha256": "de95b218486e39369f5143637de904d1f73ae18c13d31a9a1aebaa4072ed2d9c",
     "table_proposals_sha256": "379b17ca0783571f87724fc1687d02dfb4084d7ebcec69ab296e855de02197d9",
     "traindev_partition_sha256": "7487b627e40edae37022f4467a60867b09bdbd395e61caa20302c090d8e5fe82"
    }
   },
   "n_predictions": 610,
   "params": {
    "columns": [
     "node_code",
     "key_code",
     "model_type_code",
     "new_cat_code",
     "rows_log",
     "n_features",
     "n_classes",
     "minority",
     "old_num",
     "new_num",
     "log_ratio",
     "direction",
     "structural",
     "active_key",
     "cfg_equals_incumbent",
     "active_equals_incumbent",
     "active_seen_before",
     "full_seen_before",
     "key_edit_count",
     "last_key_delta_z",
     "last_key_kept",
     "keeps_so_far",
     "trials_since_keep",
     "recorded_gain_z",
     "budget_frac_left",
     "budget_index",
     "memory_on",
     "invalid_so_far",
     "same_edit_count",
     "reverse_of_last_key_edit"
    ],
    "lgbm": {
     "bagging_fraction": 1.0,
     "deterministic": true,
     "feature_fraction": 0.9,
     "lambda_l2": 1.0,
     "learning_rate": 0.05,
     "min_data_in_leaf": 5,
     "min_sum_hessian_in_leaf": 0.001,
     "num_class": 12,
     "num_leaves": 4,
     "num_threads": 1,
     "objective": "multiclass",
     "seed": 0,
     "verbose": -1
    },
    "rounds": 80
   },
   "predictions": {
    "path": "arms_t1_20261206/a3/A3__lono__openml_ionosphere/predictions.json",
    "sha256": "4ba9bb499c4f8a4551f79c1d4f4b4a980257f4074e2a0895b528da58ca539ae9"
   },
   "preselect": {
    "choice": "sweep2_only",
    "dev_values": {
     "pooled": 0.13230013813876187,
     "sweep2_only": 0.15374809847478688
    }
   },
   "role": "fold",
   "selection": {
    "path": "arms_t1_20261206/a3/A3__lono__openml_ionosphere/selection.json",
    "sha256": "913b716ef7fdbd98242de499048e15503f85d1d9555c800430bcded7e752133a"
   },
   "toolchain": {
    "lightgbm": "4.7.0",
    "numpy": "2.4.4",
    "python": "3.13.15"
   },
   "twin_weight": "mode_group"
  },
  "A3@lono:openml_sonar": {
   "arm": "A3@lono:openml_sonar",
   "calibration": {
    "path": "arms_t1_20261206/a3/A3__lono__openml_sonar/calibration.json",
    "sha256": "e9bef08e274df723dcdce18d2cdde3511da8a34688a38455d5c2c0abac3c6687"
   },
   "calibration_mode": "temperature",
   "checkpoint": {
    "path": "arms_t1_20261206/a3/A3__lono__openml_sonar/model.txt",
    "sha256": "36bb86bee8bc836d7baf898015e910645e3b1b8d2e65791eb25a41823c373dfa"
   },
   "code_commit": "282b85745cf33c79e43d7fd505de0ec7ae799535",
   "family": "A3 LightGBM (arms.LGBMPrior defaults)",
   "inputs": {
    "g5": {
     "receipt_sha256": "aa65bceb822a45c077493220223dd352a08828911710d462b1ca85768ff08604",
     "table_proposals_sha256": "e00dcaaa8590fad716cee165f1cd579dd9efb7f33219e253e705794f4f334e88",
     "traindev_partition_sha256": "08db6e051f3f9ee624207052b01219cc56a1d2f95d7e179b45bb5d1c67ab99f2"
    },
    "sweep1": {
     "receipt_sha256": "f06e37a95266aa3267f978dd1d471722f418c1b6b34f6212df6dfd2b7eb665c1",
     "table_proposals_sha256": "d0048567a4bedb8618bc174b0103ba07e71194de853c883d16699dab9afcd1d5",
     "traindev_partition_sha256": "6a6327a3731dc2d874822e009f3b2d84fbf1a6cbabfef505c657f90b14fd7b2a"
    },
    "sweep2": {
     "receipt_sha256": "de95b218486e39369f5143637de904d1f73ae18c13d31a9a1aebaa4072ed2d9c",
     "table_proposals_sha256": "379b17ca0783571f87724fc1687d02dfb4084d7ebcec69ab296e855de02197d9",
     "traindev_partition_sha256": "7487b627e40edae37022f4467a60867b09bdbd395e61caa20302c090d8e5fe82"
    }
   },
   "n_predictions": 637,
   "params": {
    "columns": [
     "node_code",
     "key_code",
     "model_type_code",
     "new_cat_code",
     "rows_log",
     "n_features",
     "n_classes",
     "minority",
     "old_num",
     "new_num",
     "log_ratio",
     "direction",
     "structural",
     "active_key",
     "cfg_equals_incumbent",
     "active_equals_incumbent",
     "active_seen_before",
     "full_seen_before",
     "key_edit_count",
     "last_key_delta_z",
     "last_key_kept",
     "keeps_so_far",
     "trials_since_keep",
     "recorded_gain_z",
     "budget_frac_left",
     "budget_index",
     "memory_on",
     "invalid_so_far",
     "same_edit_count",
     "reverse_of_last_key_edit"
    ],
    "lgbm": {
     "bagging_fraction": 1.0,
     "deterministic": true,
     "feature_fraction": 0.9,
     "lambda_l2": 1.0,
     "learning_rate": 0.05,
     "min_data_in_leaf": 5,
     "min_sum_hessian_in_leaf": 0.001,
     "num_class": 12,
     "num_leaves": 4,
     "num_threads": 1,
     "objective": "multiclass",
     "seed": 0,
     "verbose": -1
    },
    "rounds": 80
   },
   "predictions": {
    "path": "arms_t1_20261206/a3/A3__lono__openml_sonar/predictions.json",
    "sha256": "b2ea7acda52d1506dfb746b0f29f5e69bf0b08280a26abbd3af94152113b34b4"
   },
   "preselect": {
    "choice": "sweep2_only",
    "dev_values": {
     "pooled": 0.1480523141524411,
     "sweep2_only": 0.152571047341401
    }
   },
   "role": "fold",
   "selection": {
    "path": "arms_t1_20261206/a3/A3__lono__openml_sonar/selection.json",
    "sha256": "976547db248b5357ef1ee693849b0d5d0dadeb1f8f7fb09693581d7d4a1600d8"
   },
   "toolchain": {
    "lightgbm": "4.7.0",
    "numpy": "2.4.4",
    "python": "3.13.15"
   },
   "twin_weight": "mode_group"
  },
  "A3@lono:tabular_mlp": {
   "arm": "A3@lono:tabular_mlp",
   "calibration": {
    "path": "arms_t1_20261206/a3/A3__lono__tabular_mlp/calibration.json",
    "sha256": "e5d676c472ac9ad0ca973452207b80b6281d19d5756031e15770b4aee073d3d9"
   },
   "calibration_mode": "temperature",
   "checkpoint": {
    "path": "arms_t1_20261206/a3/A3__lono__tabular_mlp/model.txt",
    "sha256": "ce7a4e199acb1c9fa3403847a7edce177eac3d33bd451c02e4d644dbaa3338b5"
   },
   "code_commit": "282b85745cf33c79e43d7fd505de0ec7ae799535",
   "family": "A3 LightGBM (arms.LGBMPrior defaults)",
   "inputs": {
    "g5": {
     "receipt_sha256": "aa65bceb822a45c077493220223dd352a08828911710d462b1ca85768ff08604",
     "table_proposals_sha256": "e00dcaaa8590fad716cee165f1cd579dd9efb7f33219e253e705794f4f334e88",
     "traindev_partition_sha256": "08db6e051f3f9ee624207052b01219cc56a1d2f95d7e179b45bb5d1c67ab99f2"
    },
    "sweep1": {
     "receipt_sha256": "f06e37a95266aa3267f978dd1d471722f418c1b6b34f6212df6dfd2b7eb665c1",
     "table_proposals_sha256": "d0048567a4bedb8618bc174b0103ba07e71194de853c883d16699dab9afcd1d5",
     "traindev_partition_sha256": "6a6327a3731dc2d874822e009f3b2d84fbf1a6cbabfef505c657f90b14fd7b2a"
    },
    "sweep2": {
     "receipt_sha256": "de95b218486e39369f5143637de904d1f73ae18c13d31a9a1aebaa4072ed2d9c",
     "table_proposals_sha256": "379b17ca0783571f87724fc1687d02dfb4084d7ebcec69ab296e855de02197d9",
     "traindev_partition_sha256": "7487b627e40edae37022f4467a60867b09bdbd395e61caa20302c090d8e5fe82"
    }
   },
   "n_predictions": 684,
   "params": {
    "columns": [
     "node_code",
     "key_code",
     "model_type_code",
     "new_cat_code",
     "rows_log",
     "n_features",
     "n_classes",
     "minority",
     "old_num",
     "new_num",
     "log_ratio",
     "direction",
     "structural",
     "active_key",
     "cfg_equals_incumbent",
     "active_equals_incumbent",
     "active_seen_before",
     "full_seen_before",
     "key_edit_count",
     "last_key_delta_z",
     "last_key_kept",
     "keeps_so_far",
     "trials_since_keep",
     "recorded_gain_z",
     "budget_frac_left",
     "budget_index",
     "memory_on",
     "invalid_so_far",
     "same_edit_count",
     "reverse_of_last_key_edit"
    ],
    "lgbm": {
     "bagging_fraction": 1.0,
     "deterministic": true,
     "feature_fraction": 0.9,
     "lambda_l2": 1.0,
     "learning_rate": 0.05,
     "min_data_in_leaf": 5,
     "min_sum_hessian_in_leaf": 0.001,
     "num_class": 12,
     "num_leaves": 4,
     "num_threads": 1,
     "objective": "multiclass",
     "seed": 0,
     "verbose": -1
    },
    "rounds": 80
   },
   "predictions": {
    "path": "arms_t1_20261206/a3/A3__lono__tabular_mlp/predictions.json",
    "sha256": "4b8ffaf701bff51e6c97ee54bac1cde2532988268144a969ab29cd7b113683e1"
   },
   "preselect": {
    "choice": "sweep2_only",
    "dev_values": {
     "pooled": 0.1258461235871201,
     "sweep2_only": 0.16473322035604537
    }
   },
   "role": "fold",
   "selection": {
    "path": "arms_t1_20261206/a3/A3__lono__tabular_mlp/selection.json",
    "sha256": "fbd79e8925106dd99b65f8afbcac2450c54e84fb0a564066d930e6b5687d1b39"
   },
   "toolchain": {
    "lightgbm": "4.7.0",
    "numpy": "2.4.4",
    "python": "3.13.15"
   },
   "twin_weight": "mode_group"
  },
  "A3@loso:MLAgentBench": {
   "arm": "A3@loso:MLAgentBench",
   "calibration": {
    "path": "arms_t1_20261206/a3/A3__loso__MLAgentBench/calibration.json",
    "sha256": "d410dbbc99b262553ce8d5fec8707e6056f89d06dc776f57b19cacbe1d710ca9"
   },
   "calibration_mode": "temperature",
   "checkpoint": {
    "path": "arms_t1_20261206/a3/A3__loso__MLAgentBench/model.txt",
    "sha256": "932b1633a76b13bc8d9c5016115387626f558c4012def890b72928589b9a33c2"
   },
   "code_commit": "282b85745cf33c79e43d7fd505de0ec7ae799535",
   "family": "A3 LightGBM (arms.LGBMPrior defaults)",
   "inputs": {
    "g5": {
     "receipt_sha256": "aa65bceb822a45c077493220223dd352a08828911710d462b1ca85768ff08604",
     "table_proposals_sha256": "e00dcaaa8590fad716cee165f1cd579dd9efb7f33219e253e705794f4f334e88",
     "traindev_partition_sha256": "08db6e051f3f9ee624207052b01219cc56a1d2f95d7e179b45bb5d1c67ab99f2"
    },
    "sweep1": {
     "receipt_sha256": "f06e37a95266aa3267f978dd1d471722f418c1b6b34f6212df6dfd2b7eb665c1",
     "table_proposals_sha256": "d0048567a4bedb8618bc174b0103ba07e71194de853c883d16699dab9afcd1d5",
     "traindev_partition_sha256": "6a6327a3731dc2d874822e009f3b2d84fbf1a6cbabfef505c657f90b14fd7b2a"
    },
    "sweep2": {
     "receipt_sha256": "de95b218486e39369f5143637de904d1f73ae18c13d31a9a1aebaa4072ed2d9c",
     "table_proposals_sha256": "379b17ca0783571f87724fc1687d02dfb4084d7ebcec69ab296e855de02197d9",
     "traindev_partition_sha256": "7487b627e40edae37022f4467a60867b09bdbd395e61caa20302c090d8e5fe82"
    }
   },
   "n_predictions": 541,
   "params": {
    "columns": [
     "node_code",
     "key_code",
     "model_type_code",
     "new_cat_code",
     "rows_log",
     "n_features",
     "n_classes",
     "minority",
     "old_num",
     "new_num",
     "log_ratio",
     "direction",
     "structural",
     "active_key",
     "cfg_equals_incumbent",
     "active_equals_incumbent",
     "active_seen_before",
     "full_seen_before",
     "key_edit_count",
     "last_key_delta_z",
     "last_key_kept",
     "keeps_so_far",
     "trials_since_keep",
     "recorded_gain_z",
     "budget_frac_left",
     "budget_index",
     "memory_on",
     "invalid_so_far",
     "same_edit_count",
     "reverse_of_last_key_edit"
    ],
    "lgbm": {
     "bagging_fraction": 1.0,
     "deterministic": true,
     "feature_fraction": 0.9,
     "lambda_l2": 1.0,
     "learning_rate": 0.05,
     "min_data_in_leaf": 5,
     "min_sum_hessian_in_leaf": 0.001,
     "num_class": 12,
     "num_leaves": 4,
     "num_threads": 1,
     "objective": "multiclass",
     "seed": 0,
     "verbose": -1
    },
    "rounds": 80
   },
   "predictions": {
    "path": "arms_t1_20261206/a3/A3__loso__MLAgentBench/predictions.json",
    "sha256": "bfb83c499b5e636f9199a204e30d45a84e7745b754427a561e91c487f111193b"
   },
   "preselect": {
    "choice": "pooled",
    "dev_values": {
     "pooled": 0.1295857586038173,
     "sweep2_only": 0.1267606036684459
    }
   },
   "role": "fold",
   "selection": {
    "path": "arms_t1_20261206/a3/A3__loso__MLAgentBench/selection.json",
    "sha256": "c442af0597b96d435756c7d955b842c4e3505e151bcaedfab318d255f5723740"
   },
   "toolchain": {
    "lightgbm": "4.7.0",
    "numpy": "2.4.4",
    "python": "3.13.15"
   },
   "twin_weight": "mode_group"
  },
  "A3@loso:MLGym": {
   "arm": "A3@loso:MLGym",
   "calibration": {
    "path": "arms_t1_20261206/a3/A3__loso__MLGym/calibration.json",
    "sha256": "9b6d897e7b2983e2f6f29a5a19a0240ab31c66051c8b1b0a6beb18175869c980"
   },
   "calibration_mode": "temperature",
   "checkpoint": {
    "path": "arms_t1_20261206/a3/A3__loso__MLGym/model.txt",
    "sha256": "5da7249f1b4e5fe4af972a1c027d36597fae6d558aaf9665ff0f9edfc7abc8d9"
   },
   "code_commit": "282b85745cf33c79e43d7fd505de0ec7ae799535",
   "family": "A3 LightGBM (arms.LGBMPrior defaults)",
   "inputs": {
    "g5": {
     "receipt_sha256": "aa65bceb822a45c077493220223dd352a08828911710d462b1ca85768ff08604",
     "table_proposals_sha256": "e00dcaaa8590fad716cee165f1cd579dd9efb7f33219e253e705794f4f334e88",
     "traindev_partition_sha256": "08db6e051f3f9ee624207052b01219cc56a1d2f95d7e179b45bb5d1c67ab99f2"
    },
    "sweep1": {
     "receipt_sha256": "f06e37a95266aa3267f978dd1d471722f418c1b6b34f6212df6dfd2b7eb665c1",
     "table_proposals_sha256": "d0048567a4bedb8618bc174b0103ba07e71194de853c883d16699dab9afcd1d5",
     "traindev_partition_sha256": "6a6327a3731dc2d874822e009f3b2d84fbf1a6cbabfef505c657f90b14fd7b2a"
    },
    "sweep2": {
     "receipt_sha256": "de95b218486e39369f5143637de904d1f73ae18c13d31a9a1aebaa4072ed2d9c",
     "table_proposals_sha256": "379b17ca0783571f87724fc1687d02dfb4084d7ebcec69ab296e855de02197d9",
     "traindev_partition_sha256": "7487b627e40edae37022f4467a60867b09bdbd395e61caa20302c090d8e5fe82"
    }
   },
   "n_predictions": 1105,
   "params": {
    "columns": [
     "node_code",
     "key_code",
     "model_type_code",
     "new_cat_code",
     "rows_log",
     "n_features",
     "n_classes",
     "minority",
     "old_num",
     "new_num",
     "log_ratio",
     "direction",
     "structural",
     "active_key",
     "cfg_equals_incumbent",
     "active_equals_incumbent",
     "active_seen_before",
     "full_seen_before",
     "key_edit_count",
     "last_key_delta_z",
     "last_key_kept",
     "keeps_so_far",
     "trials_since_keep",
     "recorded_gain_z",
     "budget_frac_left",
     "budget_index",
     "memory_on",
     "invalid_so_far",
     "same_edit_count",
     "reverse_of_last_key_edit"
    ],
    "lgbm": {
     "bagging_fraction": 1.0,
     "deterministic": true,
     "feature_fraction": 0.9,
     "lambda_l2": 1.0,
     "learning_rate": 0.05,
     "min_data_in_leaf": 5,
     "min_sum_hessian_in_leaf": 0.001,
     "num_class": 12,
     "num_leaves": 4,
     "num_threads": 1,
     "objective": "multiclass",
     "seed": 0,
     "verbose": -1
    },
    "rounds": 80
   },
   "predictions": {
    "path": "arms_t1_20261206/a3/A3__loso__MLGym/predictions.json",
    "sha256": "bfa58b22bd82e269dccd2c385281d367da2d04c666c22e7f2ffd89d0032e15b7"
   },
   "preselect": {
    "choice": "sweep2_only",
    "dev_values": {
     "pooled": 0.18177011180163705,
     "sweep2_only": 0.20958464483647213
    }
   },
   "role": "fold",
   "selection": {
    "path": "arms_t1_20261206/a3/A3__loso__MLGym/selection.json",
    "sha256": "1591fab3dc47921ece8efebaa7e570434215917704421421184a9d6e6aa0366f"
   },
   "toolchain": {
    "lightgbm": "4.7.0",
    "numpy": "2.4.4",
    "python": "3.13.15"
   },
   "twin_weight": "mode_group"
  },
  "A5": {
   "calibration": {
    "path": "out/trackp-p4-p2-a5-20261206-a/full/pooled/kev-4b-lr0.0001-s0/attempt-02/calibrated/temperature.json",
    "sha256": "51dc1879d0458af75c8c0e8e9aa58d4c1e31a33342fc9e68c2f2b5bbeb57f551"
   },
   "checkpoint": {
    "path": "out/trackp-p4-p2-a5-20261206-a/full/pooled/kev-4b-lr0.0001-s0/attempt-02/stage_s/best",
    "sha256": "868413fab4b89da4670ec7f8fd34905324cb811997cf983cb94f58cb4564a4ed"
   },
   "code_commit": "eba246c2a8788a862f0577f4c9b5ad0622fac1a3",
   "p4_arm_pin": {
    "path": "docs/r1/reports/trackp_p4_arm_pins_20261207/full/kev-4b.json",
    "sha256": "5b2f9da7cafd6d1a2d84185f558d4daef81a72d91d01e28aca05c45aba93a5ee"
   },
   "predictions": {
    "path": "a5-predict-only/A5/predictions.json",
    "sha256": "662991fa1ee027a20b268f5e0527b510e957417ab22d033645f268caa6bad701"
   },
   "preselect": {
    "choice": "kev-4b/pooled",
    "dev_values": {
     "kev-0.8b/pooled": 0.09587947817120143,
     "kev-0.8b/sweep2_only": 0.0559498115475883,
     "kev-4b/pooled": 0.147167206143551,
     "kev-4b/sweep2_only": 0.07481877920562784,
     "qwen3.5-0.8b-base/pooled": -0.014301532215475895,
     "qwen3.5-0.8b-base/sweep2_only": -0.012001226596360404,
     "qwen3.5-4b-base/pooled": 0.11840287266412727,
     "qwen3.5-4b-base/sweep2_only": 0.008527351249674318
    }
   },
   "role": "primary"
  },
  "A5-kev-0.8b": {
   "calibration": {
    "path": "out/trackp-p4-p2-a5-20261206-a/full/pooled/kev-0.8b-lr1e-05-s0/attempt-01/calibrated/temperature.json",
    "sha256": "783b4ccd26d286c5f5310462dda90efe8efdd4f5795841480b187104f98ace25"
   },
   "checkpoint": {
    "path": "out/trackp-p4-p2-a5-20261206-a/full/pooled/kev-0.8b-lr1e-05-s0/attempt-01/stage_s/best",
    "sha256": "c5d50921907f4c1b684397abe6edefeaeae8a491cecb1f1b9683a628bd61caa3"
   },
   "code_commit": "eba246c2a8788a862f0577f4c9b5ad0622fac1a3",
   "p4_arm_pin": {
    "path": "docs/r1/reports/trackp_p4_arm_pins_20261207/full/kev-0.8b.json",
    "sha256": "e0cabb1314222b0fb12e600b7b6daad9e12d6ce5e82462f9ee695dcf8ab53624"
   },
   "predictions": {
    "path": "a5-predict-only/A5-kev-0.8b/predictions.json",
    "sha256": "8e3b4987a07b5a5aa730c25c85b84d5c803af82bb11bfe76e686688eb7be078f"
   },
   "preselect": {
    "choice": "kev-0.8b/pooled",
    "dev_values": {
     "kev-0.8b/pooled": 0.09587947817120143,
     "kev-0.8b/sweep2_only": 0.0559498115475883,
     "kev-4b/pooled": 0.147167206143551,
     "kev-4b/sweep2_only": 0.07481877920562784,
     "qwen3.5-0.8b-base/pooled": -0.014301532215475895,
     "qwen3.5-0.8b-base/sweep2_only": -0.012001226596360404,
     "qwen3.5-4b-base/pooled": 0.11840287266412727,
     "qwen3.5-4b-base/sweep2_only": 0.008527351249674318
    }
   },
   "role": "secondary"
  },
  "A5-qwen3.5-0.8b-base": {
   "calibration": {
    "path": "out/trackp-p4-p2-a5-20261206-a/full/sweep2_only/qwen3.5-0.8b-base-lr0.0001-s0/attempt-01/calibrated/temperature.json",
    "sha256": "947d8b4d6dd8a6da2016448f249f329fe15e0e3861d1be3015c739447918d6de"
   },
   "checkpoint": {
    "path": "out/trackp-p4-p2-a5-20261206-a/full/sweep2_only/qwen3.5-0.8b-base-lr0.0001-s0/attempt-01/stage_s/best",
    "sha256": "2cbe6c0079e85dc7a670aaa2ac76f42987fbf3ba4dfb6f9757fb4686a4b15204"
   },
   "code_commit": "eba246c2a8788a862f0577f4c9b5ad0622fac1a3",
   "p4_arm_pin": {
    "path": "docs/r1/reports/trackp_p4_arm_pins_20261207/full/qwen3.5-0.8b-base.json",
    "sha256": "d9308b86e33ef8a6adbd92040d468c5945cb38c08749d4a3647d5c4529dd434e"
   },
   "predictions": {
    "path": "a5-predict-only/A5-qwen3.5-0.8b-base/predictions.json",
    "sha256": "e4e745ae0c41cfd052fd00bdae02997377b0e3c01ceb0519d14ab6d1ac997598"
   },
   "preselect": {
    "choice": "qwen3.5-0.8b-base/sweep2_only",
    "dev_values": {
     "kev-0.8b/pooled": 0.09587947817120143,
     "kev-0.8b/sweep2_only": 0.0559498115475883,
     "kev-4b/pooled": 0.147167206143551,
     "kev-4b/sweep2_only": 0.07481877920562784,
     "qwen3.5-0.8b-base/pooled": -0.014301532215475895,
     "qwen3.5-0.8b-base/sweep2_only": -0.012001226596360404,
     "qwen3.5-4b-base/pooled": 0.11840287266412727,
     "qwen3.5-4b-base/sweep2_only": 0.008527351249674318
    }
   },
   "role": "secondary"
  },
  "A5-qwen3.5-4b-base": {
   "calibration": {
    "path": "out/trackp-p4-p2-a5-20261206-a/full/pooled/qwen3.5-4b-base-lr0.0001-s0/attempt-01/calibrated/temperature.json",
    "sha256": "00288f86d6a29f99732a00ecdd33d2af2e08f2ced980cda789a617d6858704a5"
   },
   "checkpoint": {
    "path": "out/trackp-p4-p2-a5-20261206-a/full/pooled/qwen3.5-4b-base-lr0.0001-s0/attempt-01/stage_s/best",
    "sha256": "12342953e48ced112d770300fc6d44262ba98cfe51bda691f72b31a938c4e377"
   },
   "code_commit": "eba246c2a8788a862f0577f4c9b5ad0622fac1a3",
   "p4_arm_pin": {
    "path": "docs/r1/reports/trackp_p4_arm_pins_20261207/full/qwen3.5-4b-base.json",
    "sha256": "a90eb2e01fbfcf160bec1b5c6622738f58abf201703eb489953b9ac2f9e7ba3e"
   },
   "predictions": {
    "path": "a5-predict-only/A5-qwen3.5-4b-base/predictions.json",
    "sha256": "0e3dc66c5a626647ca176d8f7a9121af2df5acdf470c4af7aadc450fe8ad1442"
   },
   "preselect": {
    "choice": "qwen3.5-4b-base/pooled",
    "dev_values": {
     "kev-0.8b/pooled": 0.09587947817120143,
     "kev-0.8b/sweep2_only": 0.0559498115475883,
     "kev-4b/pooled": 0.147167206143551,
     "kev-4b/sweep2_only": 0.07481877920562784,
     "qwen3.5-0.8b-base/pooled": -0.014301532215475895,
     "qwen3.5-0.8b-base/sweep2_only": -0.012001226596360404,
     "qwen3.5-4b-base/pooled": 0.11840287266412727,
     "qwen3.5-4b-base/sweep2_only": 0.008527351249674318
    }
   },
   "role": "secondary"
  },
  "A5@lono:digits_mlp": {
   "calibration": {
    "path": "out/trackp-p4-p2-a5-20261206-a/node-digits_mlp/sweep2_only/kev-4b-lr3e-05-s0/attempt-01/calibrated/temperature.json",
    "sha256": "ba3f9a25d44fcde52b672fd7e1e1d98125aec512a092c281a6a338821cad6933"
   },
   "checkpoint": {
    "path": "out/trackp-p4-p2-a5-20261206-a/node-digits_mlp/sweep2_only/kev-4b-lr3e-05-s0/attempt-01/stage_s/best",
    "sha256": "a12a823f0307693255e8bf3f59a52f76751336f27e9702e04eb5058e1118c032"
   },
   "code_commit": "eba246c2a8788a862f0577f4c9b5ad0622fac1a3",
   "p4_arm_pin": {
    "path": "docs/r1/reports/trackp_p4_arm_pins_20261207/node-digits_mlp/kev-4b.json",
    "sha256": "8548624d6f600aef96effefb25340f9842ae6aa12868d866798c22a44ce20463"
   },
   "predictions": {
    "path": "a5-predict-only/A5@lono:digits_mlp/predictions.json",
    "sha256": "a33e0c5cb5a6e0a9b40bf17d0071ce071f3f80179cc0e89c992e4921d1e3da97"
   },
   "preselect": {
    "choice": "kev-4b/sweep2_only",
    "dev_values": {
     "kev-0.8b/pooled": 0.11632495477569006,
     "kev-0.8b/sweep2_only": 0.12969503237073238,
     "kev-4b/pooled": 0.12974785610200276,
     "kev-4b/sweep2_only": 0.13787624923365716
    }
   },
   "role": "fold"
  },
  "A5@lono:openml_breast_w": {
   "calibration": {
    "path": "out/trackp-p4-p2-a5-20261206-a/node-openml_breast_w/sweep2_only/kev-0.8b-lr3e-05-s0/attempt-01/calibrated/temperature.json",
    "sha256": "43892b5022bac2625d595b5a9669d291343cd73ba4f8925f5b9b43340278b40c"
   },
   "checkpoint": {
    "path": "out/trackp-p4-p2-a5-20261206-a/node-openml_breast_w/sweep2_only/kev-0.8b-lr3e-05-s0/attempt-01/stage_s/best",
    "sha256": "ef2b677caa3905864006e1fd8c1261f33a46031f86147c309eedf3d6fac230f0"
   },
   "code_commit": "eba246c2a8788a862f0577f4c9b5ad0622fac1a3",
   "p4_arm_pin": {
    "path": "docs/r1/reports/trackp_p4_arm_pins_20261207/node-openml_breast_w/kev-0.8b.json",
    "sha256": "16da9664222faefff5d0baba14c77ecd2fc9e4dc12a1a9b5b88f55530f1fb260"
   },
   "predictions": {
    "path": "a5-predict-only/A5@lono:openml_breast_w/predictions.json",
    "sha256": "316eca9a7ba98bd2fdea5c00d2a36ddc7d6955ff3398fe9f13acd60b328a448d"
   },
   "preselect": {
    "choice": "kev-0.8b/sweep2_only",
    "dev_values": {
     "kev-0.8b/pooled": 0.08652365774172713,
     "kev-0.8b/sweep2_only": 0.2114524139917057,
     "kev-4b/pooled": 0.19446871615908878,
     "kev-4b/sweep2_only": 0.17486996075859146
    }
   },
   "role": "fold"
  },
  "A5@lono:openml_climate": {
   "calibration": {
    "path": "out/trackp-p4-p2-a5-20261206-a/node-openml_climate/pooled/kev-4b-lr3e-05-s0/attempt-01/calibrated/temperature.json",
    "sha256": "2311caf7b648fc65a65ed2db4e2d5e69acd143cafb6b4f7c80410fb8b9a42e33"
   },
   "checkpoint": {
    "path": "out/trackp-p4-p2-a5-20261206-a/node-openml_climate/pooled/kev-4b-lr3e-05-s0/attempt-01/stage_s/best",
    "sha256": "7033fe6e3425ff48ded65d38ce407ed42aa9fa452f19c95425dd9fa305004397"
   },
   "code_commit": "eba246c2a8788a862f0577f4c9b5ad0622fac1a3",
   "p4_arm_pin": {
    "path": "docs/r1/reports/trackp_p4_arm_pins_20261207/node-openml_climate/kev-4b.json",
    "sha256": "381dda64472c97c2ad5ea9e4414338ae5e5c119563656f5dc29975b1591c6cfe"
   },
   "predictions": {
    "path": "a5-predict-only/A5@lono:openml_climate/predictions.json",
    "sha256": "f4279061a3d9f37861730000ee054c636bdcf4ff0b306a26e30ca5ccedc2d829"
   },
   "preselect": {
    "choice": "kev-4b/pooled",
    "dev_values": {
     "kev-0.8b/pooled": 0.12350013713253827,
     "kev-0.8b/sweep2_only": 0.06197468045778525,
     "kev-4b/pooled": 0.17323543746938422,
     "kev-4b/sweep2_only": 0.14340234770352067
    }
   },
   "role": "fold"
  },
  "A5@lono:openml_credit_approval": {
   "calibration": {
    "path": "out/trackp-p4-p2-a5-20261206-a/node-openml_credit_approval/sweep2_only/kev-4b-lr0.0001-s0/attempt-01/calibrated/temperature.json",
    "sha256": "a09a04909cb597d8f9291d578a1ee3cfeaa4084d895176e991cd9566f43c329c"
   },
   "checkpoint": {
    "path": "out/trackp-p4-p2-a5-20261206-a/node-openml_credit_approval/sweep2_only/kev-4b-lr0.0001-s0/attempt-01/stage_s/best",
    "sha256": "38eb5576e0d4bf62887d977288cc82bcfcef13787ad0f7409873cae1d0dbd112"
   },
   "code_commit": "eba246c2a8788a862f0577f4c9b5ad0622fac1a3",
   "p4_arm_pin": {
    "path": "docs/r1/reports/trackp_p4_arm_pins_20261207/node-openml_credit_approval/kev-4b.json",
    "sha256": "78bd1397dad81b4c59ab6249f3b8c80a8a57abf1e46ff6238e37bebecb5c3710"
   },
   "predictions": {
    "path": "a5-predict-only/A5@lono:openml_credit_approval/predictions.json",
    "sha256": "78430bd4b74c395eda3ed570ade94304db674d79e3447bd7500a2cb766fe7ab0"
   },
   "preselect": {
    "choice": "kev-4b/sweep2_only",
    "dev_values": {
     "kev-0.8b/pooled": 0.08449403668268989,
     "kev-0.8b/sweep2_only": 0.1625447781930155,
     "kev-4b/pooled": 0.15478427079442864,
     "kev-4b/sweep2_only": 0.1797683146771658
    }
   },
   "role": "fold"
  },
  "A5@lono:openml_ionosphere": {
   "calibration": {
    "path": "out/trackp-p4-p2-a5-20261206-a/node-openml_ionosphere/sweep2_only/kev-4b-lr0.0001-s0/attempt-01/calibrated/temperature.json",
    "sha256": "58c706bafcd462064ebd6d3c62886c520b4e5db18df8e224eae007d34a77e8de"
   },
   "checkpoint": {
    "path": "out/trackp-p4-p2-a5-20261206-a/node-openml_ionosphere/sweep2_only/kev-4b-lr0.0001-s0/attempt-01/stage_s/best",
    "sha256": "aae2c4ccc3d41ef4c2aff5b2f776633c97b2dc83e30894f5e8ad2c960f34382a"
   },
   "code_commit": "eba246c2a8788a862f0577f4c9b5ad0622fac1a3",
   "p4_arm_pin": {
    "path": "docs/r1/reports/trackp_p4_arm_pins_20261207/node-openml_ionosphere/kev-4b.json",
    "sha256": "dd6c84f484c64f23b3864c1a322cf54f3ee1d215dbc270408603fbe538c15ee1"
   },
   "predictions": {
    "path": "a5-predict-only/A5@lono:openml_ionosphere/predictions.json",
    "sha256": "cba93aa4068246f6bb2af509a665197431ef76849a88d31eb27c1b91804902fe"
   },
   "preselect": {
    "choice": "kev-4b/sweep2_only",
    "dev_values": {
     "kev-0.8b/pooled": 0.1517372509763952,
     "kev-0.8b/sweep2_only": 0.14691204857758938,
     "kev-4b/pooled": 0.18146284145571007,
     "kev-4b/sweep2_only": 0.2195513937913363
    }
   },
   "role": "fold"
  },
  "A5@lono:openml_sonar": {
   "calibration": {
    "path": "out/trackp-p4-p2-a5-20261206-a/node-openml_sonar/pooled/kev-0.8b-lr0.0001-s0/attempt-01/calibrated/temperature.json",
    "sha256": "44fd978091b7316c9f1ad49ede006e3567bd141ab988676b7194c2dbe6c20e4e"
   },
   "checkpoint": {
    "path": "out/trackp-p4-p2-a5-20261206-a/node-openml_sonar/pooled/kev-0.8b-lr0.0001-s0/attempt-01/stage_s/best",
    "sha256": "535baa8f074022916df522729137099660bd735a0ff995c9e77df95b803cc95b"
   },
   "code_commit": "eba246c2a8788a862f0577f4c9b5ad0622fac1a3",
   "p4_arm_pin": {
    "path": "docs/r1/reports/trackp_p4_arm_pins_20261207/node-openml_sonar/kev-0.8b.json",
    "sha256": "a802e5e79742a5398f9c15f67c25b5ff8cb78843664bb448b89bd88e0695f654"
   },
   "predictions": {
    "path": "a5-predict-only/A5@lono:openml_sonar/predictions.json",
    "sha256": "59f22f839e3ce770b22020cd4733afee711e0599a2a049ddc186b4340df961aa"
   },
   "preselect": {
    "choice": "kev-0.8b/pooled",
    "dev_values": {
     "kev-0.8b/pooled": 0.15614359602367933,
     "kev-0.8b/sweep2_only": 0.15517909845653038,
     "kev-4b/pooled": 0.12930371069532678,
     "kev-4b/sweep2_only": 0.13519950172356332
    }
   },
   "role": "fold"
  },
  "A5@lono:tabular_mlp": {
   "calibration": {
    "path": "out/trackp-p4-p2-a5-20261206-a/node-tabular_mlp/pooled/kev-4b-lr3e-05-s0/attempt-01/calibrated/temperature.json",
    "sha256": "40d4d53db43ebef96d83ee9fb20754962d32c28da93a9b0a0f51a989a3fe56b1"
   },
   "checkpoint": {
    "path": "out/trackp-p4-p2-a5-20261206-a/node-tabular_mlp/pooled/kev-4b-lr3e-05-s0/attempt-01/stage_s/best",
    "sha256": "ec591231bd93d874f4ba6edc003b2f0c1f9aa42b1291e10ec1ffff1f22cd5aae"
   },
   "code_commit": "eba246c2a8788a862f0577f4c9b5ad0622fac1a3",
   "p4_arm_pin": {
    "path": "docs/r1/reports/trackp_p4_arm_pins_20261207/node-tabular_mlp/kev-4b.json",
    "sha256": "346e4633efa58bdfa6b8aca13f10f65b958bba97f6a32ce20fd72d1ef5879f3b"
   },
   "predictions": {
    "path": "a5-predict-only/A5@lono:tabular_mlp/predictions.json",
    "sha256": "38951474e063727e86beba4db6d6e2f66cb680b66d20efeaec5c963bb7728e17"
   },
   "preselect": {
    "choice": "kev-4b/pooled",
    "dev_values": {
     "kev-0.8b/pooled": 0.1254071867128975,
     "kev-0.8b/sweep2_only": 0.11437234033468113,
     "kev-4b/pooled": 0.18516614877622384,
     "kev-4b/sweep2_only": 0.13053652738600838
    }
   },
   "role": "fold"
  },
  "A5@loso:MLAgentBench": {
   "calibration": {
    "path": "out/trackp-p4-p2-a5-20261206-a/suite-MLAgentBench/pooled/kev-4b-lr3e-05-s0/attempt-01/calibrated/temperature.json",
    "sha256": "8e85d0e10249405987055a13e8067d4c0048b99dc3ee43c64ff6a1c8dfbdd503"
   },
   "checkpoint": {
    "path": "out/trackp-p4-p2-a5-20261206-a/suite-MLAgentBench/pooled/kev-4b-lr3e-05-s0/attempt-01/stage_s/best",
    "sha256": "8675c68f8f5e6b57e2df14ed55445bef2dbbe15bbc6e10b83dc7e8b9b7640e5d"
   },
   "code_commit": "eba246c2a8788a862f0577f4c9b5ad0622fac1a3",
   "p4_arm_pin": {
    "path": "docs/r1/reports/trackp_p4_arm_pins_20261207/suite-MLAgentBench/kev-4b.json",
    "sha256": "e6ae79664c7dd4363714459305e0c772f84d955e66e8a9152b5175233869cf40"
   },
   "predictions": {
    "path": "a5-predict-only/A5@loso:MLAgentBench/predictions.json",
    "sha256": "de1041acd865d6b2309d107d6b63cdf78d1c761f607005236368ae5e9b136d40"
   },
   "preselect": {
    "choice": "kev-4b/pooled",
    "dev_values": {
     "kev-0.8b/pooled": 0.07840232690313408,
     "kev-0.8b/sweep2_only": 0.05486823709751907,
     "kev-4b/pooled": 0.13296389626350966,
     "kev-4b/sweep2_only": 0.1057192009772087
    }
   },
   "role": "fold"
  },
  "A5@loso:MLGym": {
   "calibration": {
    "path": "out/trackp-p4-p2-a5-20261206-a/suite-MLGym/pooled/kev-4b-lr0.0001-s0/attempt-01/calibrated/temperature.json",
    "sha256": "5958bba52d0b7a39898d946b601a55a00cf211da526d0577a958a3a147070a63"
   },
   "checkpoint": {
    "path": "out/trackp-p4-p2-a5-20261206-a/suite-MLGym/pooled/kev-4b-lr0.0001-s0/attempt-01/stage_s/best",
    "sha256": "10ddeefcfc0ad6c1af9adc2a6c71f5c2fcdb605759651165aea8513bb8350102"
   },
   "code_commit": "eba246c2a8788a862f0577f4c9b5ad0622fac1a3",
   "p4_arm_pin": {
    "path": "docs/r1/reports/trackp_p4_arm_pins_20261207/suite-MLGym/kev-4b.json",
    "sha256": "c0b730d52e5cebb5952de88a60bbb5bfe355ec32a8f05587483cbf9d10f0ce7e"
   },
   "predictions": {
    "path": "a5-predict-only/A5@loso:MLGym/predictions.json",
    "sha256": "8a86ef90558ef0ceb711ff4ae964631d81061aae22f111d98abd0c883151927c"
   },
   "preselect": {
    "choice": "kev-4b/pooled",
    "dev_values": {
     "kev-0.8b/pooled": 0.16602380508814216,
     "kev-0.8b/sweep2_only": 0.12593605726614437,
     "kev-4b/pooled": 0.26647791704262164,
     "kev-4b/sweep2_only": 0.16734525507406034
    }
   },
   "role": "fold"
  }
 },
 "decisions": {
  "ARMS-A5CKPT": "R1-ARMS-DECISIONS",
  "ARMS-A5FOLD": "R1-ARMS-DECISIONS",
  "ARMS-CAL": "R1-ARMS-DECISIONS",
  "ARMS-HP": "R1-ARMS-DECISIONS",
  "ARMS-LEFTOUT": "R1-ARMS-DECISIONS",
  "ARMS-SECONDARY": "R1-A4-STAGED-FREEZE",
  "ARMS-T1FEAT": "R1-T1-A5-DECISIONS",
  "ARMS-TWIN": "R1-ARMS-DECISIONS",
  "ARMS-WDBC": "R1-ARMS-DECISIONS",
  "FEAT-ONE": "R1-ARMS-DECISIONS"
 },
 "disclosures": {
  "exam_set": "R1-P3B-EXAM-DECISIONS prescribes the P.3b exam from the released sweep-2 P3 train label block. See docs/r1/reports/trackp_p3_20261121/TRACKP_P3_20261121.md under The P.3b exam set inside P3 train.",
  "trackp_sft_v1": "Earlier Track P engineering SFT used sweep-1 labels including P3 test instances. See docs/r1/reports/trackp_p3_20261121/TRACKP_P3_20261121.md and R1-P3B-EXAM-DECISIONS."
 },
 "feature_tables": {
  "featurizer": "c3_features/v3",
  "g5": {
   "proposals_sha256": "e00dcaaa8590fad716cee165f1cd579dd9efb7f33219e253e705794f4f334e88"
  },
  "sweep1": {
   "arms_proposals_sha256": "d0048567a4bedb8618bc174b0103ba07e71194de853c883d16699dab9afcd1d5",
   "identity_check": {
    "arms_proposals_sha256": "d0048567a4bedb8618bc174b0103ba07e71194de853c883d16699dab9afcd1d5",
    "configs_equal": true,
    "configs_sha256": {
     "arms": "b585b72758668a17c65b842c204e3c08253ee6c7af92c34c9a8bc8b4a53882df",
     "sealed": "b585b72758668a17c65b842c204e3c08253ee6c7af92c34c9a8bc8b4a53882df"
    },
    "featurizer": "c3_features/v3",
    "first_budget_frac_left_ids": [
     "c3_20261028T033315Z_append_only_summary:digits_mlp__s114:t020",
     "c3_20261028T033315Z_append_only_summary:digits_mlp__s114:t021",
     "c3_20261028T033315Z_append_only_summary:digits_mlp__s114:t024",
     "c3_20261028T033315Z_append_only_summary:digits_mlp__s114:t025",
     "c3_20261028T033315Z_append_only_summary:digits_mlp__s114:t026"
    ],
    "keys_equal": true,
    "keys_only_arms": 0,
    "keys_only_sealed": 0,
    "n_arms": 4999,
    "n_budget_frac_left_differ": 116,
    "n_other_differences": 0,
    "n_sealed": 4999,
    "other_differences": [],
    "pass": true,
    "rule": "FEAT-ONE: same (node, proposal_id) keys, byte-identical configs.json, only features.budget_frac_left may differ (NaN-aware)",
    "schema": "r1_c3_feat_one_identity/v1",
    "sealed_proposals_sha256": "b713c42338c42cea6991ee8ac8e598183fc79c22aeef6a2e8539c7f971dd57c4"
   },
   "sealed_proposals_sha256": "b713c42338c42cea6991ee8ac8e598183fc79c22aeef6a2e8539c7f971dd57c4"
  },
  "sweep2": {
   "proposals_sha256": "379b17ca0783571f87724fc1687d02dfb4084d7ebcec69ab296e855de02197d9"
  }
 },
 "fold_arms": {
  "A3": "built",
  "A5": "built"
 },
 "g1b_summaries": {
  "mlab_cifar10": {
   "path": "docs/r1/reports/g5_rel_t1_g1b_20261126/seven/summary.json",
   "sha256": "945abc0a7ced28a7ffa27905c3282b7ad4b25ed6f9c49de01ca7c595491e7a67"
  },
  "mlab_imdb": {
   "path": "docs/r1/reports/g5_rel_t1_g1b_20261126/seven/summary.json",
   "sha256": "945abc0a7ced28a7ffa27905c3282b7ad4b25ed6f9c49de01ca7c595491e7a67"
  },
  "mlab_ogbn_arxiv": {
   "path": "docs/r1/reports/g5_rel_t1_g1b_20261126/seven/summary.json",
   "sha256": "945abc0a7ced28a7ffa27905c3282b7ad4b25ed6f9c49de01ca7c595491e7a67"
  },
  "mlgym_breakout_minatar": {
   "path": "docs/r1/reports/g5_rel_t1_g1b_20261126/seven/summary.json",
   "sha256": "945abc0a7ced28a7ffa27905c3282b7ad4b25ed6f9c49de01ca7c595491e7a67"
  },
  "mlgym_cifar10": {
   "path": "docs/r1/reports/g5_rel_t1_g1b_20261126/seven/summary.json",
   "sha256": "945abc0a7ced28a7ffa27905c3282b7ad4b25ed6f9c49de01ca7c595491e7a67"
  },
  "mlgym_fmnist": {
   "path": "docs/r1/reports/g5_rel_t1_g1b_20261126/seven/summary.json",
   "sha256": "945abc0a7ced28a7ffa27905c3282b7ad4b25ed6f9c49de01ca7c595491e7a67"
  },
  "mlgym_houseprice": {
   "path": "docs/r1/reports/g5_rel_t1_g1b_20261126/seven/summary.json",
   "sha256": "945abc0a7ced28a7ffa27905c3282b7ad4b25ed6f9c49de01ca7c595491e7a67"
  },
  "mlgym_titanic": {
   "path": "docs/r1/reports/g5_rel_t1_g1b_20261128/x/summary.json",
   "sha256": "67355b668aad1d930814b51e91ccd76620bdad349516d7d630a467d884feaa10"
  }
 },
 "g5_split_amendment": {
  "path": "docs/r1/authorizations/C3_SWEEP2_PREREG_AMENDMENT_SPLIT_V2_20261127.md",
  "sha256": "970d3e45b5177f0d9f6668e9495905e1878a4ffa8eab3d73c4df6b9292a3bea7"
 },
 "g5_tail_amendment": {
  "path": "docs/r1/authorizations/C3_SWEEP2_G5_TAILS_AMENDMENT_20261127.md",
  "sha256": "edcd696a2f170f8859b62b89e492a527bda2520824bd4e071587056dfb57fd1d"
 },
 "gate": {
  "path": "r1/c3/gate.py",
  "sha256": "a3f7d002b54829c1fa40b7b18a1e2f4c5327749f20ae3ab7e0751b68c009cf23"
 },
 "gate_input_builder": {
  "path": "r1/c3/gate_input_builder.py",
  "sha256": "0feed789e5e98b005995b4e0e933f3ef33ef1efcede02591e4f2df29bbf62c6e"
 },
 "label_tables": {
  "g5": {
   "label_block_sha256": "1e7b7b714e907a97e361b647934ec39b46647afb32c5476eb45d28195c6736b8",
   "proposals_sha256": "e00dcaaa8590fad716cee165f1cd579dd9efb7f33219e253e705794f4f334e88",
   "receipt_sha256": "aa65bceb822a45c077493220223dd352a08828911710d462b1ca85768ff08604",
   "traindev_partition_sha256": "08db6e051f3f9ee624207052b01219cc56a1d2f95d7e179b45bb5d1c67ab99f2"
  },
  "sweep1": {
   "label_block_sha256": "cdae9c3f16d08d7db6309590384db9c390598947a58fea80f5c5c2e250cf9aca",
   "proposals_sha256": "b713c42338c42cea6991ee8ac8e598183fc79c22aeef6a2e8539c7f971dd57c4",
   "receipt_sha256": "f06e37a95266aa3267f978dd1d471722f418c1b6b34f6212df6dfd2b7eb665c1",
   "traindev_partition_sha256": "6a6327a3731dc2d874822e009f3b2d84fbf1a6cbabfef505c657f90b14fd7b2a"
  },
  "sweep2": {
   "label_block_sha256": "9ab3cb26aaa83ec7ed2acb9f6993e5735aad7da7cee75fe1b709ab22e782529e",
   "proposals_sha256": "379b17ca0783571f87724fc1687d02dfb4084d7ebcec69ab296e855de02197d9",
   "receipt_sha256": "de95b218486e39369f5143637de904d1f73ae18c13d31a9a1aebaa4072ed2d9c",
   "traindev_partition_sha256": "7487b627e40edae37022f4467a60867b09bdbd395e61caa20302c090d8e5fe82"
  }
 },
 "noise_source": {
  "path": "results/r1/noise/D28_REPAIR_20261027/summary.json",
  "sha256": "3d12ce058c584d862b683bf9e0c79b8c1f7609343c7b62b839c00c4a83c34310"
 },
 "p4_predict_only": {
  "arms": {
   "A5": {
    "completion_receipt": {
     "path": "a5-predict-only/A5/complete.json",
     "sha256": "70ca23895782f5a21e91f96fd032e3e3ad77f277b2a3745f4544d993875fae1f"
    },
    "n_predictions": 6658,
    "preselect": {
     "path": "docs/r1/proposals/trackp_p4_predict_only_20261208/preselect/A5.json",
     "sha256": "70093416be8d93f6580c4fa18f15e01ede852a9ca721645b3153c8e1c1210285"
    }
   },
   "A5-kev-0.8b": {
    "completion_receipt": {
     "path": "a5-predict-only/A5-kev-0.8b/complete.json",
     "sha256": "00b7ce0061b35c805df3906e1b313de3fc8cb2b6e7505bfa48a7c18828a60b93"
    },
    "n_predictions": 6658,
    "preselect": {
     "path": "docs/r1/proposals/trackp_p4_predict_only_20261208/preselect/A5-kev-0.8b.json",
     "sha256": "124eb9b6553803c089b3acf07e077f347dcfdf5b42c51370650bed2310745c71"
    }
   },
   "A5-qwen3.5-0.8b-base": {
    "bin_logits": {
     "path": "a5-predict-only/A5-qwen3.5-0.8b-base/qwen-bin-logits.json",
     "sha256": "741928d10f256e12b0c74631d5e660fe6727736262cb894d0e2d44ef1705ac5f"
    },
    "completion_receipt": {
     "path": "a5-predict-only/A5-qwen3.5-0.8b-base/complete.json",
     "sha256": "7329a039af6f5287446d0077183b8b56bb15c80668d0e5e5776634fee02c43d9"
    },
    "n_predictions": 6658,
    "preselect": {
     "path": "docs/r1/proposals/trackp_p4_predict_only_20261208/preselect/A5-qwen3.5-0.8b-base.json",
     "sha256": "5156c60190788c66ce6783edae99a54312878631ce1470cf299806d9149f367d"
    }
   },
   "A5-qwen3.5-4b-base": {
    "bin_logits": {
     "path": "a5-predict-only/A5-qwen3.5-4b-base/qwen-bin-logits.json",
     "sha256": "4216c9da0d7bb6196d9165dd29e75545c033e6b0ced69654538662972c02983b"
    },
    "completion_receipt": {
     "path": "a5-predict-only/A5-qwen3.5-4b-base/complete.json",
     "sha256": "9759a26f04f2e540d5bb5785629cd7c0e20b669034e148df3f77561a28628f1c"
    },
    "n_predictions": 6658,
    "preselect": {
     "path": "docs/r1/proposals/trackp_p4_predict_only_20261208/preselect/A5-qwen3.5-4b-base.json",
     "sha256": "b4a2fb90fdea18d3c4f3cfdef15557a72d7ed63e31e6303c22d9d444ebbbfa37"
    }
   },
   "A5@lono:digits_mlp": {
    "completion_receipt": {
     "path": "a5-predict-only/A5@lono:digits_mlp/complete.json",
     "sha256": "75354f86c812aeac8df950a2a067b3e10c129af0f4f0507a3b6c6f124540aecf"
    },
    "n_predictions": 684,
    "preselect": {
     "path": "docs/r1/proposals/trackp_p4_predict_only_20261208/preselect/A5@lono-digits_mlp.json",
     "sha256": "5a90d0f3d9472284392b2cf2fb74cbf53e9c82136e7257fd972af29a7c41721d"
    }
   },
   "A5@lono:openml_breast_w": {
    "completion_receipt": {
     "path": "a5-predict-only/A5@lono:openml_breast_w/complete.json",
     "sha256": "f91cc31ff8e169c4001e4cf4065a6bd143ea40391ce2d7bc8ed1295b49a470c9"
    },
    "n_predictions": 596,
    "preselect": {
     "path": "docs/r1/proposals/trackp_p4_predict_only_20261208/preselect/A5@lono-openml_breast_w.json",
     "sha256": "96b4ea29254939fb728d4440167660e3a037538fb59bbc4959ccfdbdf52e0132"
    }
   },
   "A5@lono:openml_climate": {
    "completion_receipt": {
     "path": "a5-predict-only/A5@lono:openml_climate/complete.json",
     "sha256": "bf3b45f6b505f8cf69f7ba69fa63be19e5a723de89ffefa8522f70625122120a"
    },
    "n_predictions": 600,
    "preselect": {
     "path": "docs/r1/proposals/trackp_p4_predict_only_20261208/preselect/A5@lono-openml_climate.json",
     "sha256": "6baa8c9cfab7805169c50337e102d9314e070deaed465912262ec3fa1800d1b6"
    }
   },
   "A5@lono:openml_credit_approval": {
    "completion_receipt": {
     "path": "a5-predict-only/A5@lono:openml_credit_approval/complete.json",
     "sha256": "b7ff385cbff8f7356026c535c20b48f630eed8458787c00fd08fd3765cf0ecac"
    },
    "n_predictions": 585,
    "preselect": {
     "path": "docs/r1/proposals/trackp_p4_predict_only_20261208/preselect/A5@lono-openml_credit_approval.json",
     "sha256": "10afc4c300ac0e56b53fde5e69256a533baf167ecfeebc65b475108a75904ecb"
    }
   },
   "A5@lono:openml_ionosphere": {
    "completion_receipt": {
     "path": "a5-predict-only/A5@lono:openml_ionosphere/complete.json",
     "sha256": "9f9a6f8abdfd39c4359dc4d4c89cb97969373abd90aed38ad882958750da42fc"
    },
    "n_predictions": 610,
    "preselect": {
     "path": "docs/r1/proposals/trackp_p4_predict_only_20261208/preselect/A5@lono-openml_ionosphere.json",
     "sha256": "8dee40ad9b670146f230f07d63dcf5ae8cff359d343a35966e7b806494e1d867"
    }
   },
   "A5@lono:openml_sonar": {
    "completion_receipt": {
     "path": "a5-predict-only/A5@lono:openml_sonar/complete.json",
     "sha256": "a1791f7981c552799e1f917a3ed6d424330c694cb6450b35fe5fbad79bb9cee2"
    },
    "n_predictions": 637,
    "preselect": {
     "path": "docs/r1/proposals/trackp_p4_predict_only_20261208/preselect/A5@lono-openml_sonar.json",
     "sha256": "517ed0b3aa5289c50233ea0b675ccc995a2abaed64ced5735ef09e0d9f662e07"
    }
   },
   "A5@lono:tabular_mlp": {
    "completion_receipt": {
     "path": "a5-predict-only/A5@lono:tabular_mlp/complete.json",
     "sha256": "c3c83c8aa01e497cc1ae9b69377a83026b99ff10166d4a5afb3968149203840c"
    },
    "n_predictions": 684,
    "preselect": {
     "path": "docs/r1/proposals/trackp_p4_predict_only_20261208/preselect/A5@lono-tabular_mlp.json",
     "sha256": "7d61bdb4a0b590f34709cf08c6ee6756c3251ad00932cf6f5be6d6c71bdcc20d"
    }
   },
   "A5@loso:MLAgentBench": {
    "completion_receipt": {
     "path": "a5-predict-only/A5@loso:MLAgentBench/complete.json",
     "sha256": "017e1d1d5ce9499990f8e2ea4ac4a808bce0d8b3aa8e3f7c852ca9071de7d307"
    },
    "n_predictions": 541,
    "preselect": {
     "path": "docs/r1/proposals/trackp_p4_predict_only_20261208/preselect/A5@loso-MLAgentBench.json",
     "sha256": "f9f8929413ff71ce6694a9ea22e7a4164ec37fa5929ede0f299ef57108ee2e00"
    }
   },
   "A5@loso:MLGym": {
    "completion_receipt": {
     "path": "a5-predict-only/A5@loso:MLGym/complete.json",
     "sha256": "2b7cec0c47a8ea8e4ad5e4864d0f519f7e857dba5f053fbe07bac16f1acf3bf7"
    },
    "n_predictions": 1105,
    "preselect": {
     "path": "docs/r1/proposals/trackp_p4_predict_only_20261208/preselect/A5@loso-MLGym.json",
     "sha256": "aa74d7f1dd5c46768faa924bd61ab68e35d09984de59591a7f96663bc79193dc"
    }
   }
  },
  "dev_prompt_equality": {
   "A5": {
    "equal": true,
    "measurement_dev_prompt_sha256": "50961a5d1cba902f98e801e62b4f16a4da4e6e669098dd6b53f5fa2f6bea4473",
    "production_complete_sha256": "70ca23895782f5a21e91f96fd032e3e3ad77f277b2a3745f4544d993875fae1f",
    "production_dev_prompt_sha256": "50961a5d1cba902f98e801e62b4f16a4da4e6e669098dd6b53f5fa2f6bea4473"
   },
   "A5-kev-0.8b": {
    "equal": true,
    "measurement_dev_prompt_sha256": "50961a5d1cba902f98e801e62b4f16a4da4e6e669098dd6b53f5fa2f6bea4473",
    "production_complete_sha256": "00b7ce0061b35c805df3906e1b313de3fc8cb2b6e7505bfa48a7c18828a60b93",
    "production_dev_prompt_sha256": "50961a5d1cba902f98e801e62b4f16a4da4e6e669098dd6b53f5fa2f6bea4473"
   },
   "A5-qwen3.5-0.8b-base": {
    "equal": true,
    "measurement_dev_prompt_sha256": "50961a5d1cba902f98e801e62b4f16a4da4e6e669098dd6b53f5fa2f6bea4473",
    "production_complete_sha256": "7329a039af6f5287446d0077183b8b56bb15c80668d0e5e5776634fee02c43d9",
    "production_dev_prompt_sha256": "50961a5d1cba902f98e801e62b4f16a4da4e6e669098dd6b53f5fa2f6bea4473"
   },
   "A5-qwen3.5-4b-base": {
    "equal": true,
    "measurement_dev_prompt_sha256": "50961a5d1cba902f98e801e62b4f16a4da4e6e669098dd6b53f5fa2f6bea4473",
    "production_complete_sha256": "9759a26f04f2e540d5bb5785629cd7c0e20b669034e148df3f77561a28628f1c",
    "production_dev_prompt_sha256": "50961a5d1cba902f98e801e62b4f16a4da4e6e669098dd6b53f5fa2f6bea4473"
   }
  },
  "dev_replay_measurement_manifest": {
   "path": "docs/r1/proposals/trackp_p4_predict_only_20261208/dev-replay-measurement.json",
   "sha256": "b780654f529d48491fae8777585b140cfba05464d24d777a2e230afa926023f7"
  },
  "dev_replay_tolerance": 0.0001,
  "inputs_manifest": {
   "path": "docs/r1/proposals/trackp_p4_predict_only_20261208/INPUTS.json",
   "sha256": "1447c8793cdbbfe8055330a2b03d3b3ed010fe4e4abbbaf382d7bff461cbe50f"
  },
  "kernel_config_scope": "The four full-arm development projections reproduced sealed phase-2 logits. The measured Kev-4B full and tail shapes were B=16/NB=7 and B=3/NB=2. Test-row and fold forecasts use the pinned configs; phase-2 reproduction was measured only on the four full-arm dev projections.",
  "qwen_bin_token_readout": {
   "definition": "After strict load of the selected linear12 checkpoint, use the same BinTokenWrapper belief-position hidden state and the checkpoint's tied <b0> through <b11> token rows. Take softmax of their native dot-product logits in canonical order, with no refit or transfer of the linear-head temperature. Report the secondary descriptive row separately. Freeze raw float32 logits for live proposals before the gate, with the rule-inert IDs recorded separately for point-mass bin 0.",
   "implementation": {
    "path": "r1/c3/train/model.py",
    "sha256": "d53a5260241c76ace86558c9e73a679e04f1df53900b39fff5e7df189c060459"
   },
   "source_arms": [
    "A5-qwen3.5-0.8b-base",
    "A5-qwen3.5-4b-base"
   ]
  },
  "recovery_manifest": {
   "commit": "9a56fd6a9afcf53ca7c3493d21044c026fcd1cca",
   "path": "docs/r1/reports/a5_predict_only_b_result_20261208/captures/run-manifest.json",
   "sha256": "01943d4a21eb9cd82ef63c5421447b5b5736e51f02fdace7fbfc1e71c9d605a4"
  },
  "run_id": "trackp-p4-p2-a5-predict-20261208-b",
  "signed_note": {
   "path": "docs/r1/authorizations/trackp_p4_predict_only_b_20261208.md",
   "sha256": "2a7de336725d5eece4f8c0438b1e8ad27278d7196496fe2717a605635760d659"
  }
 },
 "preregistration": {
  "path": "docs/r1/authorizations/C3_SWEEP2_ANALYSIS_PREREG_20261121.md",
  "sha256": "aa1a961ba8eb4ab5c45579ea194260597ea3c2a804c731c92ed4ee778d7d7cc5"
 },
 "reporting": {
  "learning_curves": "Secondary development diagnostic.",
  "suite_autoresearch": {
   "computable_t1_fold_suites": [
    "MLAgentBench",
    "MLGym"
   ],
   "reason": "The signed release excludes autoresearch_fixedtokens (R1-G5-NODE8-EXCLUDED), leaving its suite without an admitted node.",
   "status": "STOP"
  }
 },
 "rule_arms": {
  "A0": {
   "constants": null,
   "rule": "r1.c3.offline_eval.rho"
  },
  "A1": {
   "constants": {
    "path": "docs/r1/reports/arms_t1_20261206/a1_a2_constants.json",
    "sha256": "6cb2199b2aee3ce6491cafcd1785269ca1e4e07b797381b00ee8cb2f6536965c"
   },
   "fit_population": "dev label block, full dev population, gate sources",
   "fitter": {
    "code_commit": "282b85745cf33c79e43d7fd505de0ec7ae799535",
    "path": "r1/c3/arms_constants.py",
    "sha256": "ec0c8aa5b180ef6d878361ac1f9caad0560674c67fdf3c7429b048ee6251f7ef"
   },
   "offline": "no rule layer; no verify offline",
   "receipts": {
    "g5": "aa65bceb822a45c077493220223dd352a08828911710d462b1ca85768ff08604",
    "sweep2": "de95b218486e39369f5143637de904d1f73ae18c13d31a9a1aebaa4072ed2d9c"
   },
   "vectors": {
    "digits_mlp": [
     0.0,
     0.05827203833842145,
     0.009300543501687736,
     0.02042484756911846,
     0.10165183319716051,
     0.1665679258251461,
     0.17901717455884242,
     0.17595235515313326,
     0.14427578594240348,
     0.13509946322192437,
     0.009426108031333641,
     1.1924660828602076e-05
    ],
    "mlab_cifar10": [
     0.0,
     0.030573879118666263,
     0.01538429104689158,
     0.06909108692753071,
     0.09823084717440421,
     0.13112249720017524,
     0.14073498136331158,
     0.14772416557801948,
     0.12295399909776482,
     0.09362364771302413,
     0.03056099465583608,
     0.11999961012437596
    ],
    "mlab_imdb": [
     0.0,
     3.5899041102919105e-07,
     0.0012501082548350621,
     0.07779183719822474,
     0.1691127042006788,
     0.17327723777443438,
     0.1390481571433343,
     0.11826120553803222,
     0.11423575394918843,
     0.09340435130794873,
     0.002548699429206099,
     0.11106958621370623
    ],
    "mlab_ogbn_arxiv": [
     0.0,
     0.045636462613746855,
     0.0014312837500810515,
     0.03704963433834982,
     0.13207844030785648,
     0.1925216091141593,
     0.20193688474559798,
     0.16816523108989667,
     0.09121703572594192,
     0.03743742672393752,
     0.0033705420007447123,
     0.08915544958968767
    ],
    "mlgym_breakout_minatar": [
     0.0,
     0.0005775472555788673,
     0.008885947615656918,
     0.17631996288819501,
     0.2483759738071535,
     0.18600145762761625,
     0.14046440928987924,
     0.10901182052642781,
     0.07628658648822341,
     0.051594399719867526,
     0.002274974566268173,
     0.0002069202151332185
    ],
    "mlgym_cifar10": [
     0.0,
     0.09297866155348294,
     0.07149097987779043,
     0.04389475848224867,
     0.09892286572746868,
     0.1033155705724759,
     0.09156648777779296,
     0.08977385113871966,
     0.0905821641586071,
     0.15090576870473976,
     0.02845789966778928,
     0.13811099233888455
    ],
    "mlgym_fmnist": [
     0.0,
     6.3328097615480954e-06,
     0.0035051576853456366,
     0.06531308648125812,
     0.13984965379191822,
     0.1599258861116393,
     0.14022287438295608,
     0.12884116561597303,
     0.12727110616218384,
     0.14630972146480373,
     0.011807493285960287,
     0.07694752220820028
    ],
    "mlgym_houseprice": [
     0.0,
     1.397134237733716e-11,
     3.7432200481812006e-06,
     0.009615634798536552,
     0.08535944842537131,
     0.17173566521467162,
     0.20724766264678549,
     0.2331943947876878,
     0.2101016513795961,
     0.08215062010265334,
     0.0005911260722780266,
     5.333840025212311e-08
    ],
    "mlgym_titanic": [
     0.0,
     4.0811204263511344e-10,
     2.564154070011177e-05,
     0.01940961338880766,
     0.10567971361901761,
     0.16295731081565706,
     0.17416862966539376,
     0.1921364605630765,
     0.1976169893754443,
     0.14063782501786035,
     0.007352801523830247,
     1.5014082100357654e-05
    ],
    "openml_breast_w": [
     0.0,
     2.1987451753535242e-08,
     0.00021656159666219455,
     0.036291950484979296,
     0.15390494139321895,
     0.24069417896083056,
     0.24392468792231584,
     0.20997415356766,
     0.10358843919527348,
     0.011400160713483038,
     4.904148278245762e-06,
     2.9846569660207933e-11
    ],
    "openml_climate": [
     0.0,
     0.08846596699768879,
     0.06944136481368442,
     0.08765332662001589,
     0.08945392868333478,
     0.1151798405048768,
     0.12432769352641103,
     0.13729541364700423,
     0.13390410918385284,
     0.10014802263663039,
     0.0350687496963219,
     0.019061583690178744
    ],
    "openml_credit_approval": [
     0.0,
     6.311906022797846e-10,
     2.6492611709901943e-05,
     0.018732606146703967,
     0.11885188938807122,
     0.20922967249489943,
     0.23249148310401946,
     0.23129471140225027,
     0.15505046296857988,
     0.034220497910449725,
     0.00010217896636193841,
     4.375763596875043e-09
    ],
    "openml_ionosphere": [
     0.0,
     2.7434034334040123e-05,
     0.009245203235397662,
     0.09471982213776549,
     0.12901624299034134,
     0.19031821381960112,
     0.21008343117217468,
     0.20797400604263083,
     0.13359494485065998,
     0.024977276812749402,
     4.342388654658664e-05,
     1.0177988822116883e-09
    ],
    "openml_sonar": [
     0.0,
     1.6869871267930588e-09,
     3.799043826402881e-05,
     0.01875995083816039,
     0.11528128620746743,
     0.20480930502543934,
     0.22967765018681083,
     0.22741608227097768,
     0.14540835462324345,
     0.04966641729864801,
     0.008841964979401314,
     0.00010099644460034808
    ],
    "openml_wdbc": [
     0.0,
     4.985382372380988e-10,
     2.8316423464180938e-05,
     0.02478095253247226,
     0.1545358118773343,
     0.25070746039368924,
     0.249214781969792,
     0.20962358304531484,
     0.10060602768392699,
     0.01049966938286887,
     3.3961823285354485e-06,
     1.027040761804457e-11
    ],
    "tabular_mlp": [
     0.0,
     0.08896083535120489,
     0.02451924411534285,
     0.05979353374281347,
     0.10779474410649971,
     0.15312643798659842,
     0.17202756632137886,
     0.18605525549042828,
     0.14539214328270672,
     0.05079878615383078,
     0.010462294831017079,
     0.001069158618178837
    ]
   }
  },
  "A2": {
   "constants": {
    "path": "docs/r1/reports/arms_t1_20261206/a1_a2_constants.json",
    "sha256": "6cb2199b2aee3ce6491cafcd1785269ca1e4e07b797381b00ee8cb2f6536965c"
   },
   "fit_population": "dev label block, full dev population, gate sources",
   "fitter": {
    "code_commit": "282b85745cf33c79e43d7fd505de0ec7ae799535",
    "path": "r1/c3/arms_constants.py",
    "sha256": "ec0c8aa5b180ef6d878361ac1f9caad0560674c67fdf3c7429b048ee6251f7ef"
   },
   "receipts": {
    "g5": "aa65bceb822a45c077493220223dd352a08828911710d462b1ca85768ff08604",
    "sweep2": "de95b218486e39369f5143637de904d1f73ae18c13d31a9a1aebaa4072ed2d9c"
   },
   "vectors": {
    "digits_mlp": [
     0.0,
     0.058272038338421456,
     0.009300543501687738,
     0.020424847569118464,
     0.10165183319716052,
     0.16656792582514612,
     0.17901717455884245,
     0.1759523551531333,
     0.1442757859424035,
     0.1350994632219244,
     0.009426108031333643,
     1.1924660828602078e-05
    ],
    "mlab_cifar10": [
     0.0,
     0.030573879118666263,
     0.01538429104689158,
     0.06909108692753071,
     0.09823084717440421,
     0.13112249720017524,
     0.14073498136331158,
     0.14772416557801948,
     0.12295399909776482,
     0.09362364771302413,
     0.03056099465583608,
     0.11999961012437596
    ],
    "mlab_imdb": [
     0.0,
     3.5899041102919105e-07,
     0.0012501082548350621,
     0.07779183719822474,
     0.1691127042006788,
     0.17327723777443438,
     0.1390481571433343,
     0.11826120553803222,
     0.11423575394918843,
     0.09340435130794873,
     0.002548699429206099,
     0.11106958621370623
    ],
    "mlab_ogbn_arxiv": [
     0.0,
     0.045636462613746855,
     0.0014312837500810515,
     0.03704963433834982,
     0.13207844030785648,
     0.1925216091141593,
     0.20193688474559798,
     0.16816523108989667,
     0.09121703572594192,
     0.03743742672393752,
     0.0033705420007447123,
     0.08915544958968767
    ],
    "mlgym_breakout_minatar": [
     0.0,
     0.0005775472555788673,
     0.008885947615656918,
     0.17631996288819501,
     0.2483759738071535,
     0.18600145762761625,
     0.14046440928987924,
     0.10901182052642781,
     0.07628658648822341,
     0.051594399719867526,
     0.002274974566268173,
     0.0002069202151332185
    ],
    "mlgym_cifar10": [
     0.0,
     0.09297866155348294,
     0.07149097987779043,
     0.04389475848224867,
     0.09892286572746868,
     0.1033155705724759,
     0.09156648777779296,
     0.08977385113871966,
     0.0905821641586071,
     0.15090576870473976,
     0.02845789966778928,
     0.13811099233888455
    ],
    "mlgym_fmnist": [
     0.0,
     6.332809761548094e-06,
     0.0035051576853456358,
     0.06531308648125811,
     0.1398496537919182,
     0.15992588611163927,
     0.14022287438295605,
     0.128841165615973,
     0.12727110616218382,
     0.1463097214648037,
     0.011807493285960284,
     0.07694752220820027
    ],
    "mlgym_houseprice": [
     0.0,
     1.397134237733716e-11,
     3.7432200481812006e-06,
     0.009615634798536552,
     0.08535944842537131,
     0.17173566521467162,
     0.20724766264678549,
     0.2331943947876878,
     0.2101016513795961,
     0.08215062010265334,
     0.0005911260722780266,
     5.333840025212311e-08
    ],
    "mlgym_titanic": [
     0.0,
     4.081120426351135e-10,
     2.5641540700111774e-05,
     0.019409613388807662,
     0.10567971361901762,
     0.1629573108156571,
     0.1741686296653938,
     0.19213646056307654,
     0.19761698937544434,
     0.14063782501786037,
     0.007352801523830248,
     1.5014082100357656e-05
    ],
    "openml_breast_w": [
     0.0,
     2.1987451753535242e-08,
     0.00021656159666219455,
     0.036291950484979296,
     0.15390494139321895,
     0.24069417896083056,
     0.24392468792231584,
     0.20997415356766,
     0.10358843919527348,
     0.011400160713483038,
     4.904148278245762e-06,
     2.9846569660207933e-11
    ],
    "openml_climate": [
     0.0,
     0.0884659669976888,
     0.06944136481368443,
     0.0876533266200159,
     0.0894539286833348,
     0.11517984050487683,
     0.12432769352641106,
     0.13729541364700426,
     0.13390410918385287,
     0.10014802263663042,
     0.035068749696321906,
     0.019061583690178747
    ],
    "openml_credit_approval": [
     0.0,
     6.311906022797846e-10,
     2.6492611709901943e-05,
     0.018732606146703967,
     0.11885188938807122,
     0.20922967249489943,
     0.23249148310401946,
     0.23129471140225027,
     0.15505046296857988,
     0.034220497910449725,
     0.00010217896636193841,
     4.375763596875043e-09
    ],
    "openml_ionosphere": [
     0.0,
     2.7434034334040126e-05,
     0.009245203235397664,
     0.0947198221377655,
     0.12901624299034137,
     0.19031821381960115,
     0.2100834311721747,
     0.20797400604263086,
     0.13359494485066,
     0.024977276812749406,
     4.3423886546586645e-05,
     1.0177988822116886e-09
    ],
    "openml_sonar": [
     0.0,
     1.686987126793059e-09,
     3.7990438264028815e-05,
     0.018759950838160393,
     0.11528128620746744,
     0.20480930502543937,
     0.22967765018681086,
     0.2274160822709777,
     0.14540835462324347,
     0.04966641729864802,
     0.008841964979401316,
     0.0001009964446003481
    ],
    "openml_wdbc": [
     0.0,
     4.985382372380988e-10,
     2.8316423464180938e-05,
     0.02478095253247226,
     0.1545358118773343,
     0.25070746039368924,
     0.249214781969792,
     0.20962358304531484,
     0.10060602768392699,
     0.01049966938286887,
     3.3961823285354485e-06,
     1.027040761804457e-11
    ],
    "tabular_mlp": [
     0.0,
     0.08896083535120489,
     0.02451924411534285,
     0.05979353374281347,
     0.10779474410649971,
     0.15312643798659842,
     0.17202756632137886,
     0.18605525549042828,
     0.14539214328270672,
     0.05079878615383078,
     0.010462294831017079,
     0.001069158618178837
    ]
   }
  },
  "d3_constants": {
   "path": "docs/r1/reports/d3_g2_20261127/d3_constants.json",
   "sha256": "4f5f686be8f0210bcb27dfe0968296d68cf54e7266fb72c9038e741163776a93"
  }
 },
 "schema": "r1_c3_arms_frozen/v1",
 "secondary_arms": [
  "A5-kev-0.8b",
  "A5-qwen3.5-0.8b-base",
  "A5-qwen3.5-4b-base"
 ],
 "split_file": {
  "path": "r1/c3/splits/c3_p3_split_v2.json",
  "sha256": "4dd46796e50ec188b5f89ebc8f4c04e6ab60a5056f124538936dd1bb5d6ae53a"
 },
 "static_artefacts": {
  "path": "docs/r1/proposals/arms_frozen_assembly_20261208/STATIC.sha256",
  "sha256": "95cb083a005dc44671d33aca50f5f4a89da0d63d3666ada33bbc76d630b6d116"
 },
 "t0_nodes": [
  "digits_mlp",
  "openml_breast_w",
  "openml_climate",
  "openml_credit_approval",
  "openml_ionosphere",
  "openml_sonar",
  "tabular_mlp"
 ],
 "t1": {
  "d3_k6": false,
  "instances": [
   "mlab_cifar10__s5101",
   "mlab_cifar10__s5102",
   "mlab_cifar10__s5103",
   "mlab_cifar10__s5104",
   "mlab_cifar10__s5105",
   "mlab_cifar10__s5106",
   "mlab_cifar10__s5107",
   "mlab_cifar10__s5108",
   "mlab_cifar10__s5109",
   "mlab_cifar10__s5110",
   "mlab_cifar10__s5111",
   "mlab_cifar10__s5112",
   "mlab_imdb__s5101",
   "mlab_imdb__s5102",
   "mlab_imdb__s5103",
   "mlab_imdb__s5104",
   "mlab_imdb__s5105",
   "mlab_imdb__s5106",
   "mlab_imdb__s5107",
   "mlab_imdb__s5108",
   "mlab_imdb__s5109",
   "mlab_imdb__s5110",
   "mlab_imdb__s5111",
   "mlab_imdb__s5112",
   "mlab_ogbn_arxiv__s5101",
   "mlab_ogbn_arxiv__s5102",
   "mlab_ogbn_arxiv__s5103",
   "mlab_ogbn_arxiv__s5104",
   "mlab_ogbn_arxiv__s5105",
   "mlab_ogbn_arxiv__s5106",
   "mlab_ogbn_arxiv__s5107",
   "mlab_ogbn_arxiv__s5108",
   "mlab_ogbn_arxiv__s5109",
   "mlab_ogbn_arxiv__s5110",
   "mlab_ogbn_arxiv__s5111",
   "mlab_ogbn_arxiv__s5112",
   "mlgym_breakout_minatar__s5101",
   "mlgym_breakout_minatar__s5102",
   "mlgym_breakout_minatar__s5103",
   "mlgym_breakout_minatar__s5104",
   "mlgym_breakout_minatar__s5105",
   "mlgym_breakout_minatar__s5106",
   "mlgym_breakout_minatar__s5107",
   "mlgym_breakout_minatar__s5108",
   "mlgym_breakout_minatar__s5109",
   "mlgym_breakout_minatar__s5110",
   "mlgym_breakout_minatar__s5111",
   "mlgym_breakout_minatar__s5112",
   "mlgym_cifar10__s5101",
   "mlgym_cifar10__s5102",
   "mlgym_cifar10__s5103",
   "mlgym_cifar10__s5104",
   "mlgym_cifar10__s5105",
   "mlgym_cifar10__s5106",
   "mlgym_cifar10__s5107",
   "mlgym_cifar10__s5108",
   "mlgym_cifar10__s5109",
   "mlgym_cifar10__s5110",
   "mlgym_cifar10__s5111",
   "mlgym_cifar10__s5112",
   "mlgym_fmnist__s5101",
   "mlgym_fmnist__s5102",
   "mlgym_fmnist__s5103",
   "mlgym_fmnist__s5104",
   "mlgym_fmnist__s5105",
   "mlgym_fmnist__s5106",
   "mlgym_fmnist__s5107",
   "mlgym_fmnist__s5108",
   "mlgym_fmnist__s5109",
   "mlgym_fmnist__s5110",
   "mlgym_fmnist__s5111",
   "mlgym_fmnist__s5112",
   "mlgym_houseprice__s5101",
   "mlgym_houseprice__s5102",
   "mlgym_houseprice__s5103",
   "mlgym_houseprice__s5104",
   "mlgym_houseprice__s5105",
   "mlgym_houseprice__s5106",
   "mlgym_houseprice__s5107",
   "mlgym_houseprice__s5108",
   "mlgym_houseprice__s5109",
   "mlgym_houseprice__s5110",
   "mlgym_houseprice__s5111",
   "mlgym_houseprice__s5112",
   "mlgym_titanic__s5101",
   "mlgym_titanic__s5102",
   "mlgym_titanic__s5103",
   "mlgym_titanic__s5104",
   "mlgym_titanic__s5105",
   "mlgym_titanic__s5106",
   "mlgym_titanic__s5107",
   "mlgym_titanic__s5108",
   "mlgym_titanic__s5109",
   "mlgym_titanic__s5110",
   "mlgym_titanic__s5111",
   "mlgym_titanic__s5112"
  ],
  "modes": [
   "history"
  ],
  "suites": {
   "mlab_cifar10": "MLAgentBench",
   "mlab_imdb": "MLAgentBench",
   "mlab_ogbn_arxiv": "MLAgentBench",
   "mlgym_breakout_minatar": "MLGym",
   "mlgym_cifar10": "MLGym",
   "mlgym_fmnist": "MLGym",
   "mlgym_houseprice": "MLGym",
   "mlgym_titanic": "MLGym"
  }
 }
}
```
