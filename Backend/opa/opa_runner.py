import json
import os
import subprocess
import tempfile

from ..config import resolve_executable


def _extract_violations(opa_output: dict) -> list[str]:
    results = opa_output.get("result", [])
    if not results:
        return []

    expressions = results[0].get("expressions", [])
    if not expressions:
        return []

    value = expressions[0].get("value", {})
    deny_value = value.get("deny", [])

    if isinstance(deny_value, dict):
        return list(deny_value.keys())
    if isinstance(deny_value, (list, tuple, set)):
        return [str(item) for item in deny_value]
    if deny_value:
        return [str(deny_value)]
    return []


def evaluate_policy(policy_path: str, input_data: dict):
    if not os.path.exists(policy_path):
        raise RuntimeError(f"OPA policy file does not exist: {policy_path}")

    try:
        opa_executable = resolve_executable("CSPM_OPA_EXE", "opa")
    except FileNotFoundError as exc:
        raise RuntimeError(str(exc)) from exc

    tmp_path = None
    try:
        with tempfile.NamedTemporaryFile(mode="w+", suffix=".json", delete=False) as tmp:
            json.dump(input_data, tmp)
            tmp.flush()
            tmp_path = tmp.name

        result = subprocess.run(
            [opa_executable, "eval", "-f", "json", "-i", tmp_path, "-d", policy_path, "data.cspm"],
            capture_output=True,
            text=True,
        )
        if result.returncode != 0:
            raise RuntimeError(result.stderr.strip() or "OPA evaluation failed.")

        opa_output = json.loads(result.stdout)
        violations = _extract_violations(opa_output)
        return {"violations": violations, "violation_count": len(violations)}
    except json.JSONDecodeError as exc:
        raise RuntimeError(f"OPA returned invalid JSON: {exc}") from exc
    finally:
        if tmp_path and os.path.exists(tmp_path):
            os.unlink(tmp_path)
