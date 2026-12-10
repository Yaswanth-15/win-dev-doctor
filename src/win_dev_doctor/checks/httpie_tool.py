"""Check that HTTPie is available on PATH and report its version."""

from __future__ import annotations

import shutil
import subprocess

from win_dev_doctor.models import BaseCheck, CheckResult, Status


def _httpie_version() -> str | None:
    """Return HTTPie's version string, or None when it cannot be read."""
    try:
        proc = subprocess.run(
            ["http", "--version"],
            capture_output=True,
            text=True,
            timeout=3,
            check=False,
        )
    except (OSError, subprocess.SubprocessError):
        return None
    if proc.returncode != 0:
        return None
    output = (proc.stdout or proc.stderr).strip()
    return output.splitlines()[0] if output else None


class HttpieCheck(BaseCheck):
    id = "httpie"
    name = "HTTPie"
    category = "toolchain"
    description = "Check whether HTTPie is on PATH and report its version."
    order = 58

    def run(self) -> CheckResult:
        if not shutil.which("http"):
            return CheckResult(
                check_id=self.id,
                name=self.name,
                category=self.category,
                status=Status.INFO,
                summary="HTTPie is not installed or not on PATH (skipped)",
                fix_hint="Install HTTPie and ensure the http executable is on PATH.",
            )

        version = _httpie_version()
        if version is None:
            return CheckResult(
                check_id=self.id,
                name=self.name,
                category=self.category,
                status=Status.WARN,
                summary="HTTPie is on PATH but its version output could not be read",
                fix_hint=(
                    "Run http --version in a terminal to inspect the error, "
                    "or reinstall HTTPie."
                ),
            )

        return CheckResult(
            check_id=self.id,
            name=self.name,
            category=self.category,
            status=Status.OK,
            summary=f"HTTPie is installed ({version})",
        )
