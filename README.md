# CSPM Application

Cloud Security Posture Management (CSPM) backend built with FastAPI for AWS-focused security workflows. The API exposes endpoints for AWS account scanning, Open Policy Agent (OPA) evaluation, Prowler execution, Terraform initialization, and AWS Security Hub findings retrieval.

## Features

- FastAPI backend with interactive docs
- AWS account scan endpoint powered by `boto3`
- OPA policy evaluation using the bundled Rego policy
- Prowler scan trigger endpoint
- Terraform initialization endpoint for the sample infrastructure directory
- AWS Security Hub findings retrieval
- Docker support for running the API service in a container

## Project Structure

```text
.
├── Backend/
│   ├── main.py
│   ├── config.py
│   ├── routers/
│   ├── services/
│   ├── utils/
│   ├── opa/
│   │   ├── input.json
│   │   └── policies/cspm.rego
│   ├── terraform/
│   │   └── main.tf
│   └── tests/
├── Dockerfile
├── docker-compose.yml
├── Makefile
└── requirements.txt
```

## Requirements

### Core Requirements

- Python 3.10 or later
- `pip`
- Git

### Required for Specific Endpoints

- AWS credentials with permission to call the AWS services you want to inspect
- Terraform CLI installed and available on `PATH`, or configured using `CSPM_TERRAFORM_EXE`
- OPA CLI installed and available on `PATH`, or configured using `CSPM_OPA_EXE`
- Prowler CLI installed and available on `PATH`, or configured using `CSPM_PROWLER_EXE`

### Optional

- Docker and Docker Compose plugin if you want to run the API in containers

## Python Dependencies

The application installs the following Python packages from `requirements.txt`:

- `fastapi`
- `uvicorn[standard]`
- `boto3`
- `httpx`

Install them with:

```bash
pip install -r requirements.txt
```

## Environment Variables

The application supports these environment variables:

- `AWS_REGION`: Preferred AWS region for API calls
- `AWS_DEFAULT_REGION`: Fallback AWS region
- `CSPM_TERRAFORM_DIR`: Path to the Terraform working directory
- `CSPM_TERRAFORM_EXE`: Full path to the Terraform executable
- `CSPM_OPA_POLICY_PATH`: Path to the Rego policy file
- `CSPM_OPA_EXE`: Full path to the OPA executable
- `CSPM_PROWLER_EXE`: Full path to the Prowler executable
- `CSPM_PROWLER_OUTPUT_DIR`: Directory where Prowler output should be written

If neither `AWS_REGION` nor `AWS_DEFAULT_REGION` is set, the application defaults to `us-east-1`.

## Local Setup

### 1. Clone the Repository

```bash
git clone https://github.com/P-Dhanush310/CSPM.git
cd CSPM
```

### 2. Create and Activate a Virtual Environment

Linux/macOS:

```bash
python3 -m venv .venv
source .venv/bin/activate
```

Windows PowerShell:

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
```

### 3. Install Python Dependencies

```bash
pip install --upgrade pip
pip install -r requirements.txt
```

### 4. Configure AWS Credentials

Make sure AWS credentials are available before using AWS-backed endpoints. Common options include:

- `aws configure`
- exporting `AWS_ACCESS_KEY_ID`, `AWS_SECRET_ACCESS_KEY`, and optionally `AWS_SESSION_TOKEN`
- using an IAM role when running in AWS

### 5. Install External Tools

Install the following tools if you plan to use their related endpoints:

- Terraform CLI for `/terraform/init`
- OPA CLI for `/opa/evaluate`
- Prowler CLI for `/prowler/run`

If the executables are not on `PATH`, provide their paths through the environment variables listed above.

## Running the Application

### Start with Uvicorn

```bash
uvicorn Backend.main:app --reload
```

The API will be available at:

- App: `http://127.0.0.1:8000`
- Swagger UI: `http://127.0.0.1:8000/docs`
- ReDoc: `http://127.0.0.1:8000/redoc`

### Start with Make

```bash
make run
```

## API Endpoints

### Health Check

- `GET /healthz`

Sample response:

```json
{
  "status": "ok"
}
```

### AWS Scan

- `GET /aws/scan`

Scans the configured AWS account using the backend service logic.

### OPA Evaluation

- `POST /opa/evaluate`

Evaluates the request body against the configured Rego policy.

Example request:

```bash
curl -X POST http://127.0.0.1:8000/opa/evaluate \
  -H "Content-Type: application/json" \
  -d '{"bucket_public": true, "encryption_enabled": false}'
```

### Prowler Scan

- `POST /prowler/run`

Runs a Prowler scan and returns the execution result.

### Security Hub Findings

- `GET /securityhub/findings`

Fetches findings from AWS Security Hub for the configured account and region.

### Terraform Initialization

- `POST /terraform/init`

Runs `terraform init` in the configured Terraform directory.

## Testing

Run the test suite with:

```bash
python3 -m unittest discover -s Backend/tests
```

Or:

```bash
make test
```

## Compile Check

You can perform a syntax compilation check with:

```bash
make compile
```

## Docker Execution

### Build and Run

```bash
docker compose up --build
```

The container exposes port `8000`:

- `http://127.0.0.1:8000`

### Important Docker Note

The Python API runs inside the container, but endpoints that depend on Terraform, OPA, Prowler, or live AWS credentials still require those binaries and credentials to be available inside the container runtime as well.

## Troubleshooting

- If `/terraform/init` fails, verify Terraform is installed and reachable from `PATH` or set `CSPM_TERRAFORM_EXE`.
- If `/opa/evaluate` fails, verify OPA is installed and `CSPM_OPA_POLICY_PATH` points to a valid `.rego` file.
- If `/prowler/run` fails, verify Prowler is installed and writable output directories are available.
- If AWS endpoints fail, verify credentials, region configuration, and IAM permissions.

## GitHub Push Procedure

If you are working locally and want to push the project to GitHub:

```bash
git remote add origin https://github.com/P-Dhanush310/CSPM.git
git branch -M main
git add .
git commit -m "Initial project upload"
git push -u origin main
```

If `origin` already exists, update it with:

```bash
git remote set-url origin https://github.com/P-Dhanush310/CSPM.git
```

## License

Add your preferred license here if this repository is intended for public or shared use.
