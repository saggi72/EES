"""SC-08 Validation Engine skeleton (M02 · WP2.4).

Conceptual framework only: severity levels, findings, reports, rule protocol
and registry. Engineering rules arrive in later phases (M04+).
"""

from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum
from typing import Any, Protocol


class Severity(Enum):
    """Validation finding severity (REQ-FR-016)."""

    ERROR = "ERROR"
    WARNING = "WARNING"
    INFO = "INFO"


@dataclass(frozen=True)
class Finding:
    """A single validation finding pointing at the object that caused it."""

    severity: Severity
    code: str
    message: str
    rule_id: str
    object_ref: str | None = None


@dataclass
class ValidationReport:
    """Collected findings for one validation run."""

    profile: str = "default"
    items: list[Finding] = field(default_factory=list)

    def add(self, finding: Finding) -> None:
        """Append a finding to the report."""
        self.items.append(finding)

    def count(self, severity: Severity) -> int:
        """Return the number of findings with *severity*."""
        return sum(1 for item in self.items if item.severity is severity)

    @property
    def error_count(self) -> int:
        """Number of ERROR findings."""
        return self.count(Severity.ERROR)

    @property
    def warning_count(self) -> int:
        """Number of WARNING findings."""
        return self.count(Severity.WARNING)

    @property
    def has_errors(self) -> bool:
        """True when at least one ERROR finding exists."""
        return self.error_count > 0


class Rule(Protocol):
    """Validation rule contract (conceptual, Plan §12 SC-08)."""

    rule_id: str

    def applies_to(self, model_type: type[Any]) -> bool:
        """Return True when this rule applies to *model_type*."""
        ...

    def evaluate(self, model: Any, profile: str) -> list[Finding]:
        """Evaluate the rule against *model* and return findings."""
        ...


class RuleRegistry:
    """Registry of validation rules, runnable per model and profile."""

    def __init__(self) -> None:
        self._rules: dict[str, Rule] = {}

    def register(self, rule: Rule) -> None:
        """Register *rule*; rule ids must be unique."""
        if rule.rule_id in self._rules:
            raise ValueError(f"Duplicate rule id: {rule.rule_id}")
        self._rules[rule.rule_id] = rule

    def rules_for(self, model_type: type[Any]) -> list[Rule]:
        """Return registered rules that apply to *model_type*."""
        return [rule for rule in self._rules.values() if rule.applies_to(model_type)]

    def run(self, model: Any, profile: str = "default") -> ValidationReport:
        """Run all applicable rules against *model* and collect findings."""
        report = ValidationReport(profile=profile)
        for rule in self.rules_for(type(model)):
            for finding in rule.evaluate(model, profile):
                report.add(finding)
        return report
