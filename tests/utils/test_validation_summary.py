from rippling_cli.utils.validation_summary import Validation, ValidationSummary


class TestValidation:
    def test_creation(self):
        v = Validation(
            name="syntax",
            is_successful=True,
            error_count=0,
            warning_count=0,
            errors=[],
            warnings=[],
            log_file_url=None,
        )
        assert v.name == "syntax"
        assert v.is_successful is True
        assert v.error_count == 0

    def test_with_errors(self):
        v = Validation(
            name="import",
            is_successful=False,
            error_count=2,
            warning_count=1,
            errors=[{"detail": {"message": "error1"}}, {"detail": {"message": "error2"}}],
            warnings=[{"detail": {"message": "warn1"}}],
            log_file_url="https://logs.example.com/log.txt",
        )
        assert v.error_count == 2
        assert v.warning_count == 1
        assert v.log_file_url is not None


class TestValidationSummary:
    def test_print_summary_all_success(self, capsys):
        validations = {
            "syntax": Validation("syntax", True, 0, 0, [], [], None),
            "import": Validation("import", True, 0, 0, [], [], None),
        }
        summary = ValidationSummary(validations)
        summary.print_summary()
        output = capsys.readouterr().out
        assert "SUCCESS" in output
        assert "syntax" in output
        assert "import" in output

    def test_print_summary_with_failure(self, capsys):
        validations = {
            "syntax": Validation(
                "syntax", False, 1, 0,
                [{"detail": {"message": "Syntax error", "error_message": "details"}}],
                [], None,
            ),
        }
        summary = ValidationSummary(validations)
        summary.print_summary()
        output = capsys.readouterr().out
        assert "FAILURE" in output
        assert "syntax" in output

    def test_print_failure_with_file_path(self, capsys):
        error_detail = {
            "file_path": "app/main.py",
            "detail": {"message": "Import error", "path": "app/main.py", "line": 10, "column": 5},
        }
        validations = {
            "import": Validation("import", False, 1, 0, [{"detail": error_detail}], [], None),
        }
        summary = ValidationSummary(validations)
        summary.print_summary()
        output = capsys.readouterr().out
        assert "FAILURE" in output

    def test_print_failure_with_log_url(self, capsys):
        validations = {
            "check": Validation(
                "check", False, 1, 0,
                [{"detail": {"message": "error", "error_message": "details"}}],
                [], "https://logs.example.com/log.txt",
            ),
        }
        summary = ValidationSummary(validations)
        summary.print_summary()
        output = capsys.readouterr().out
        assert "logs.example.com" in output
