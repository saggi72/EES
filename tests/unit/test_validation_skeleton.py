"""M02 · WP2.4: Validation Engine skeleton tests."""

from typing import Any

from msees.shared.validation.engine import (
    Finding,
    RuleRegistry,
    Severity,
    ValidationReport,
)


class _DummyRule:
    rule_id = "TEST-001"

    def applies_to(self, model_type: type[Any]) -> bool:
        return True

    def evaluate(self, model: Any, profile: str) -> list[Finding]:
        return [Finding(Severity.WARNING, "TEST-001", "dummy warning", self.rule_id)]


class _ErrorRule:
    rule_id = "TEST-002"

    def applies_to(self, model_type: type[Any]) -> bool:
        return model_type is dict

    def evaluate(self, model: Any, profile: str) -> list[Finding]:
        return [Finding(Severity.ERROR, "TEST-002", "dummy error", self.rule_id)]


def test_registry_runs_applicable_rules() -> None:
    registry = RuleRegistry()
    registry.register(_DummyRule())
    registry.register(_ErrorRule())
    report = registry.run(object(), "default")
    assert report.warning_count == 1
    assert report.error_count == 0
    assert not report.has_errors


def test_registry_filters_by_model_type() -> None:
    registry = RuleRegistry()
    registry.register(_ErrorRule())
    report = registry.run({}, "default")
    assert report.has_errors


def test_duplicate_rule_id_rejected() -> None:
    registry = RuleRegistry()
    registry.register(_DummyRule())
    try:
        registry.register(_DummyRule())
    except ValueError:
        pass
    else:  # pragma: no cover - defensive
        raise AssertionError("duplicate rule id was accepted")


def test_report_counts() -> None:
    report = ValidationReport(profile="p1")
    report.add(Finding(Severity.INFO, "I-1", "info", "R-1"))
    report.add(Finding(Severity.ERROR, "E-1", "error", "R-2"))
    assert report.count(Severity.INFO) == 1
    assert report.error_count == 1
    assert report.has_errors
