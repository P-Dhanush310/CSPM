import subprocess

from ..config import TERRAFORM_DIR, resolve_executable


def run_terraform_init():
    if not TERRAFORM_DIR.exists():
        raise RuntimeError(f"Terraform directory does not exist: {TERRAFORM_DIR}")

    try:
        terraform_executable = resolve_executable("CSPM_TERRAFORM_EXE", "terraform")
    except FileNotFoundError as exc:
        raise RuntimeError(str(exc)) from exc

    result = subprocess.run(
        [terraform_executable, "init"],
        cwd=TERRAFORM_DIR,
        capture_output=True,
        text=True,
    )

    if result.returncode != 0:
        raise RuntimeError(result.stderr.strip() or "Terraform init failed.")

    return {"status": "success", "stdout": result.stdout, "stderr": result.stderr}
