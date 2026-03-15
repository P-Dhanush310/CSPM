from fastapi import APIRouter, HTTPException

from ..utils.securityhub_client import get_security_hub_findings

router = APIRouter(prefix="/securityhub", tags=["Security Hub"])


@router.get("/findings")
def list_findings():
    try:
        return get_security_hub_findings()
    except RuntimeError as exc:
        raise HTTPException(status_code=503, detail=str(exc)) from exc
