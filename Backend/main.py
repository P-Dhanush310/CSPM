from fastapi import FastAPI

from .routers import aws
from .routers import opa
from .routers import prowler
from .routers import securityhub
from .routers import terraform

app = FastAPI(
    title="CSPM AWS Scanner",
    description="AWS, OPA, Prowler, and Terraform integrations for CSPM workflows",
    version="1.1.0",
)


@app.get("/healthz", tags=["Health"])
def healthcheck():
    return {"status": "ok"}


app.include_router(aws.router)
app.include_router(prowler.router)
app.include_router(opa.router)
app.include_router(terraform.router)
app.include_router(securityhub.router)
