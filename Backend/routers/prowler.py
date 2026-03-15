from fastapi import APIRouter, HTTPException

from ..services.prowler_runner import run_prowler_scan

router = APIRouter(prefix="/prowler", tags=["Prowler"])


@router.post("/run")
def run_prowler():
    try:
        return run_prowler_scan()
    except RuntimeError as exc:
        raise HTTPException(status_code=503, detail=str(exc)) from exc
