
"""Verify the built wheel in an isolated, offline environment."""

import hashlib
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import textwrap
import venv


ROOT = Path(__file__).resolve().parents[1]
WHEEL = "altsun_retry_policy-0.1.0-py3-none-any.whl"


def run(command, *, cwd):
    print("+", " ".join(map(str, command)), flush=True)
    result = subprocess.run(command, cwd=cwd, check=False)
    print(f"Exit code: {result.returncode}", flush=True)

    if result.returncode != 0:
        raise subprocess.CalledProcessError(result.returncode, command)


def main():
    # Build tools must already be available locally.
    import setuptools  # noqa: F401
    import wheel  # noqa: F401

    with tempfile.TemporaryDirectory(prefix="retry-wheel-") as temporary:
        work = Path(temporary)
        wheel_dir = work / "wheels"
        environment = work / "venv"
        outside = work / "outside"

        wheel_dir.mkdir()
        outside.mkdir()

        # Build without package-index access or build isolation.
        run(
            [
                sys.executable, "-m", "pip", "wheel",
                "--no-index", "--no-deps", "--no-build-isolation",
                "--wheel-dir", str(wheel_dir), ".",
            ],
            cwd=ROOT,
        )

        wheels = list(wheel_dir.glob("*.whl"))
        if len(wheels) != 1 or wheels[0].name != WHEEL:
            raise RuntimeError(f"Unexpected wheel output: {wheels}")

        wheel_path = wheels[0]
        digest = hashlib.sha256(wheel_path.read_bytes()).hexdigest()

        print(f"Python version: {sys.version.split()[0]}")
        print(f"Wheel: {wheel_path.name}")
        print(f"Wheel SHA-256: {digest}")

        # Create a fresh environment and install only the local wheel.
        venv.EnvBuilder(with_pip=True).create(environment)

        if os.name == "nt":
            python = environment / "Scripts" / "python.exe"
        else:
            python = environment / "bin" / "python"

        # Negative control: before installation the package must be absent.
        # Only a ModuleNotFoundError naming the package itself is accepted.
        absent_test = textwrap.dedent("""
            try:
                import altsun_retry_policy as policy
            except ModuleNotFoundError as error:
                if error.name != "altsun_retry_policy":
                    raise
                print("PASS: package is not importable before installation")
            else:
                raise SystemExit(
                    "FAIL: importable before installation from "
                    f"{list(getattr(policy, '__path__', []))}"
                )
        """)

        run(
            [str(python), "-I", "-c", absent_test],
            cwd=outside,
        )

        run(
            [
                str(python), "-m", "pip", "install",
                "--no-index", "--no-deps", str(wheel_path),
            ],
            cwd=outside,
        )

        # Run behavioural checks against the installed wheel.
        # -I ignores PYTHONPATH and the current working directory.
        smoke_test = textwrap.dedent("""
            from datetime import datetime, timedelta, timezone
            from pathlib import Path
            import importlib.metadata
            import sysconfig

            import altsun_retry_policy as policy

            def check(condition, message):
                if not condition:
                    raise RuntimeError(message)

            installed = Path(policy.__file__).resolve()
            site_packages = Path(sysconfig.get_paths()["purelib"]).resolve()

            check(
                installed.is_relative_to(site_packages),
                f"Imported outside site-packages: {installed}",
            )

            check(
                importlib.metadata.version("altsun-retry-policy") == "0.1.0",
                "Unexpected installed package version",
            )

            check(
                policy.next_action(
                    [("completed", "failure")], start=False
                ) == ("check-retry", 2),
                "Retry decision failed",
            )

            check(
                policy.chain_options((), (), None, None) == (0, 0),
                "Option reconciliation failed",
            )

            check(
                policy.checkpoint_mode(
                    "success", "skipped", "skipped"
                ) == "absent",
                "Checkpoint decision failed",
            )

            now = datetime.now(timezone.utc)
            check(
                policy.retry_deadline(now, now, 10)
                == now + timedelta(minutes=10),
                "Retry deadline failed",
            )

            try:
                policy.checkpoint_mode("success", "skipped", "success")
            except policy.UnsafeState as error:
                check(
                    error.args == ("Inconsistent checkpoint step outcomes",),
                    "Wrong refusal reason",
                )
            else:
                raise RuntimeError("Invalid checkpoint evidence was accepted")

            print("PASS: installed wheel behavioural checks")
            print(f"Imported from: {installed}")
        """)

        run(
            [str(python), "-I", "-c", smoke_test],
            cwd=outside,
        )

        # Run the existing full verification suite against the installation.
        run(
            [
                str(python),
                "-I",
                str(ROOT / "verification" / "check-policy.py"),
            ],
            cwd=outside,
        )


if __name__ == "__main__":
    main()
