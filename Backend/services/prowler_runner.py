import subprocess

from ..config import PROWLER_OUTPUT_DIR, resolve_executable


def run_prowler_scan():
    try:
        prowler_executable = resolve_executable("CSPM_PROWLER_EXE", "prowler")
    except FileNotFoundError as exc:
        raise RuntimeError(str(exc)) from exc

    PROWLER_OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    result = subprocess.run(
        [
            prowler_executable,
            "aws",
            "--output-formats",
            "json-asff",
            "html",
            "--output-filename",
            "prowler-output",
            "--output-directory",
            str(PROWLER_OUTPUT_DIR),
        ],
        capture_output=True,
        text=True,
    )

    if result.returncode != 0:
        raise RuntimeError(result.stderr.strip() or "Prowler scan failed.")

    return {
        "status": "success",
        "stdout": result.stdout.strip(),
        "stderr": result.stderr.strip(),
        "output_directory": str(PROWLER_OUTPUT_DIR),
    }
