import os
import shutil
from pathlib import Path


BASE_DIR = Path(__file__).resolve().parent
TERRAFORM_DIR = Path(os.getenv("CSPM_TERRAFORM_DIR", BASE_DIR / "terraform")).resolve()
OPA_POLICY_PATH = Path(
    os.getenv("CSPM_OPA_POLICY_PATH", BASE_DIR / "opa" / "policies" / "cspm.rego")
).resolve()
PROWLER_OUTPUT_DIR = Path(
    os.getenv("CSPM_PROWLER_OUTPUT_DIR", BASE_DIR / "output")
).resolve()
AWS_REGION = os.getenv("AWS_REGION") or os.getenv("AWS_DEFAULT_REGION") or "us-east-1"


def resolve_executable(env_var: str, default_name: str) -> str:
    configured = os.getenv(env_var)
    if configured:
        return configured

    discovered = shutil.which(default_name)
    if discovered:
        return discovered

    raise FileNotFoundError(
        f"Unable to find executable '{default_name}'. Set {env_var} or install it on PATH."
    )
