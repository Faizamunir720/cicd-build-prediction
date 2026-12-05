# CI/CD Build Failure Prediction - Docker Inference Container

A Random Forest model predicts whether a CI/CD build will **succeed (0)** or **fail (1)**
from: `changed_files`, `build_duration`, `previous_test_failures`,
`dependency_changes`, `previous_build_errors`.

## Files

| File | Purpose |
| --- | --- |
| `train.py` | Trains the model on `data/cicd_build_training_dataset.csv`, saves `model.pkl` |
| `model.pkl` | Trained Random Forest model |
| `inference.py` | Reads `/input/data/cicd_build_test_data.csv`, writes `/output/predictions.csv` |
| `requirements.txt` | Python dependencies (pinned versions) |
| `Dockerfile` | Part (a): container image |
| `docker-compose.yml` | Part (b): mounts `./test/input` -> `/input/data`, `./test/output` -> `/output` |
| `Jenkinsfile` | Part (c): Build -> Push -> Deploy in Jenkins |
| `.github/workflows/cicd.yml` | Part (d): the same pipeline in GitHub Actions |

## Run locally

```bash
docker compose up --build
cat test/output/predictions.csv
```

## Output columns

`build_id, predicted_build_status (0/1), prediction (SUCCESS/FAILURE), failure_probability`
