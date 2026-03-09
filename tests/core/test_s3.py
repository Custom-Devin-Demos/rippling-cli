from dataclasses import asdict

from rippling_cli.core.s3 import S3UploadFileCredentials


class TestS3UploadFileCredentials:
    def test_creation(self):
        creds = S3UploadFileCredentials(
            url="https://s3.example.com",
            key="uploads/test.zip",
            s3_build_url="https://s3.example.com/builds/test.zip",
            policy="base64policy",
            x_amz_algorithm="AWS4-HMAC-SHA256",
            x_amz_credential="AKIA.../s3/aws4_request",
            x_amz_date="20240101T000000Z",
            x_amz_security_token="security-token",
            x_amz_signature="signature",
        )
        assert creds.url == "https://s3.example.com"
        assert creds.key == "uploads/test.zip"
        assert creds.s3_build_url == "https://s3.example.com/builds/test.zip"

    def test_asdict(self):
        creds = S3UploadFileCredentials(
            url="https://s3.example.com",
            key="key",
            s3_build_url="url",
            policy="policy",
            x_amz_algorithm="alg",
            x_amz_credential="cred",
            x_amz_date="date",
            x_amz_security_token="token",
            x_amz_signature="sig",
        )
        d = asdict(creds)
        assert "url" in d
        assert "x_amz_algorithm" in d
        assert d["policy"] == "policy"

    def test_all_fields_present(self):
        creds = S3UploadFileCredentials(
            url="u", key="k", s3_build_url="s", policy="p",
            x_amz_algorithm="a", x_amz_credential="c",
            x_amz_date="d", x_amz_security_token="t",
            x_amz_signature="s",
        )
        d = asdict(creds)
        assert len(d) == 9
