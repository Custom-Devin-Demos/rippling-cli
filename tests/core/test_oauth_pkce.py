from rippling_cli.core.oauth_pkce import PKCE


class TestPKCE:
    def test_generate_pkce_pair_default_length(self):
        verifier, challenge = PKCE.generate_pkce_pair()
        assert isinstance(verifier, str)
        assert isinstance(challenge, str)
        assert len(verifier) == 43
        assert len(challenge) > 0

    def test_generate_pkce_pair_custom_length(self):
        verifier, challenge = PKCE.generate_pkce_pair(code_verifier_length=64)
        assert len(verifier) == 64
        assert len(challenge) > 0

    def test_generate_pkce_pair_uniqueness(self):
        pair1 = PKCE.generate_pkce_pair()
        pair2 = PKCE.generate_pkce_pair()
        assert pair1[0] != pair2[0]
        assert pair1[1] != pair2[1]
