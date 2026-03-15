# CSPM Application

This project is a FastAPI backend for a Cloud Security Posture Management workflow. It exposes endpoints for:

- AWS account scanning with `boto3`
- OPA policy evaluation
- Prowler scan execution
- Terraform initialization
- AWS Security Hub findings retrieval

## Requirements

- Python 3.10+
- `terraform` available on `PATH` or configured with `CSPM_TERRAFORM_EXE`
- `opa` available on `PATH` or configured with `CSPM_OPA_EXE`
- `prowler` available on `PATH` or configured with `CSPM_PROWLER_EXE`
- AWS credentials configured for the account you want to scan

## Setup

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

## Run

```bash
uvicorn Backend.main:app --reload
```

## Optional Configuration

- `AWS_REGION`
- `AWS_DEFAULT_REGION`
- `CSPM_TERRAFORM_EXE`
- `CSPM_TERRAFORM_DIR`
- `CSPM_OPA_EXE`
- `CSPM_OPA_POLICY_PATH`
- `CSPM_PROWLER_EXE`
- `CSPM_PROWLER_OUTPUT_DIR`

## Test

```bash
python3 -m unittest discover -s Backend/tests
```

## Docker

```bash
docker compose up --build
```

The Python API will start in the container, but live Terraform, OPA, Prowler, and AWS-backed operations still require the corresponding binaries and credentials to be available to the container environment.
