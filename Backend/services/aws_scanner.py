from collections.abc import Iterable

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


def _iter_roles(iam_client) -> Iterable[dict]:
    paginator = iam_client.get_paginator("list_roles")
    for page in paginator.paginate():
        yield from page.get("Roles", [])


def _get_boto3_client(service_name: str):
    if boto3 is None:
        raise RuntimeError("boto3 is not installed. Install dependencies before running AWS scans.")
    return boto3.client(service_name, region_name=AWS_REGION)


def scan_aws_account():
    findings = {
        "public_s3_buckets": [],
        "insecure_iam_roles": [],
        "open_security_groups": [],
        "errors": [],
        "region": AWS_REGION,
    }

    try:
        s3 = _get_boto3_client("s3")
        buckets = s3.list_buckets().get("Buckets", [])
        for bucket in buckets:
            bucket_name = bucket["Name"]
            try:
                acl = s3.get_bucket_acl(Bucket=bucket_name)
                grants = acl.get("Grants", [])
                for grant in grants:
                    uri = grant.get("Grantee", {}).get("URI", "")
                    if "AllUsers" in uri or "AuthenticatedUsers" in uri:
                        findings["public_s3_buckets"].append(bucket_name)
                        break
            except (BotoCoreError, ClientError) as exc:
                findings["errors"].append(f"S3 ACL check failed for {bucket_name}: {exc}")

        iam = _get_boto3_client("iam")
        for role in _iter_roles(iam):
            role_name = role["RoleName"]
            try:
                paginator = iam.get_paginator("list_attached_role_policies")
                for page in paginator.paginate(RoleName=role_name):
                    for policy in page.get("AttachedPolicies", []):
                        policy_details = iam.get_policy(PolicyArn=policy["PolicyArn"])
                        version = iam.get_policy_version(
                            PolicyArn=policy["PolicyArn"],
                            VersionId=policy_details["Policy"]["DefaultVersionId"],
                        )
                        document = version["PolicyVersion"]["Document"]
                        statements = document.get("Statement", [])
                        if not isinstance(statements, list):
                            statements = [statements]
                        for stmt in statements:
                            if (
                                stmt.get("Effect") == "Allow"
                                and stmt.get("Action") == "*"
                                and stmt.get("Resource") == "*"
                            ):
                                findings["insecure_iam_roles"].append(role_name)
                                raise StopIteration
            except StopIteration:
                continue
            except (BotoCoreError, ClientError) as exc:
                findings["errors"].append(f"IAM policy check failed for {role_name}: {exc}")

        ec2 = _get_boto3_client("ec2")
        paginator = ec2.get_paginator("describe_security_groups")
        for page in paginator.paginate():
            groups = page.get("SecurityGroups", [])
            for group in groups:
                for permission in group.get("IpPermissions", []):
                    from_port = permission.get("FromPort", -1)
                    for ip_range in permission.get("IpRanges", []):
                        cidr = ip_range.get("CidrIp", "")
                        if cidr == "0.0.0.0/0" and from_port in {22, 80}:
                            findings["open_security_groups"].append(
                                {
                                    "GroupId": group["GroupId"],
                                    "Port": from_port,
                                    "CIDR": cidr,
                                }
                            )
    except NoCredentialsError as exc:
        raise RuntimeError("AWS credentials were not found.") from exc
    except (BotoCoreError, ClientError) as exc:
        raise RuntimeError(f"AWS scan failed: {exc}") from exc

    findings["summary"] = {
        "public_s3_bucket_count": len(findings["public_s3_buckets"]),
        "insecure_iam_role_count": len(findings["insecure_iam_roles"]),
        "open_security_group_count": len(findings["open_security_groups"]),
        "error_count": len(findings["errors"]),
    }
    return findings
