from rippling_cli.core.rippling_context import RipplingContext


class TestRipplingContext:
    def test_default_initialization(self):
        ctx = RipplingContext()
        assert ctx.auth_token is None
        assert ctx.oauth_credentials is None

    def test_set_auth_token(self):
        ctx = RipplingContext()
        ctx.auth_token = "test-token"
        assert ctx.auth_token == "test-token"

    def test_set_oauth_credentials(self):
        ctx = RipplingContext()
        ctx.oauth_credentials = "test-client-id"
        assert ctx.oauth_credentials == "test-client-id"

    def test_set_both_fields(self):
        ctx = RipplingContext()
        ctx.auth_token = "token-123"
        ctx.oauth_credentials = "cred-456"
        assert ctx.auth_token == "token-123"
        assert ctx.oauth_credentials == "cred-456"
