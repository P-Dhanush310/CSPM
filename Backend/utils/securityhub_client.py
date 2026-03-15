from ..config import AWS_REGION

try:
    import boto3
    from botocore.exceptions import BotoCoreError, ClientError, NoCredentialsError
except ImportError:  # pragma: no cover - exercised when dependencies are missing
    boto3 = None

    class BotoCoreError(Exception):
        pass

    class ClientError(Exception):
        pass

    class NoCredentialsError(Exception):
        pass


def get_security_hub_findings(max_items: int = 25):
    if boto3 is None:
        raise RuntimeError("boto3 is not installed. Install dependencies before using Security Hub.")

    try:
        client = boto3.client("securityhub", region_name=AWS_REGION)
        paginator = client.get_paginator("get_findings")
        findings = []
        for page in paginator.paginate(PaginationConfig={"MaxItems": max_items}):
            findings.extend(page.get("Findings", []))

        return {
            "status": "success",
            "region": AWS_REGION,
            "count": len(findings),
            "findings": findings,
        }
    except NoCredentialsError as exc:
        raise RuntimeError("AWS credentials were not found.") from exc
    except (BotoCoreError, ClientError) as exc:
        raise RuntimeError(f"Security Hub request failed: {exc}") from exc
