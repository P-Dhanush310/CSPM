package cspm

deny[msg] if {
  input.public_s3_buckets[_] == "public-bucket"
  msg := "S3 bucket 'public-bucket' should not be public"
}

deny[msg] if {
  input.insecure_iam_roles[_] == "admin-role"
  msg := "IAM role 'admin-role' has overly permissive access"
}

deny[msg] if {
  sg := input.open_security_groups[_]
  sg.Port == 22
  sg.CIDR == "0.0.0.0/0"
  msg := sprintf("Security group '%v' allows SSH from anywhere", [sg.GroupId])
}
