from fastapi import APIRouter, Body, HTTPException

from ..config import OPA_POLICY_PATH
from ..opa.opa_runner import evaluate_policy

router = APIRouter(prefix="/opa", tags=["OPA"])


@router.post("/evaluate")
def opa_evaluate(input_data: dict = Body(...)):
    try:
        return evaluate_policy(str(OPA_POLICY_PATH), input_data)
    except RuntimeError as exc:
        raise HTTPException(status_code=503, detail=str(exc)) from exc
