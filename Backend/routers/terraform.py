from fastapi import APIRouter, HTTPException

from ..utils.terraform_runner import run_terraform_init

router = APIRouter(prefix="/terraform", tags=["Terraform"])


@router.post("/init")
def terraform_init():
    try:
        return run_terraform_init()
    except RuntimeError as exc:
        raise HTTPException(status_code=503, detail=str(exc)) from exc

