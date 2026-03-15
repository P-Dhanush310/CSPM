from fastapi import APIRouter, HTTPException

from ..services.aws_scanner import scan_aws_account

router = APIRouter(prefix="/aws", tags=["AWS Scanning"])


@router.get("/scan")
def aws_scan():
    try:
        return scan_aws_account()
    except RuntimeError as exc:
        raise HTTPException(status_code=503, detail=str(exc)) from exc
