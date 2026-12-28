# Model Registry & Governance (`shared/experiments/registry.py`)

Records for every registered model:
- `model_id`, `model_name`, `model_version`, `track`, `task_type`
- `hyperparameters`, `random_seed`
- `train_date_start`, `train_date_end`
- `feature_registry_version`, `feature_ids` snapshot
- `validation_results`, `artifact_path`, `registered_at`, `notes`
- `approval_status`: **always initializes to `pending_review`**. Models are never automatically promoted to `approved`.
