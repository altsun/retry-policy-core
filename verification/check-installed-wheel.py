"""Verify the built wheel in an isolated, offline environment."""

import importlib.metadata
import os
from pathlib import Path
import subprocess
import sys
import sysconfig
import tempfile
import textwrap
import venv


ROOT = Path(__file__).resolve().parents[1]
PACKAGE = "altsun-retry-policy"
WHEEL = "altsun_retry_policy-0.1.0-py3-none-any.whl"


def run(command, *, cwd):
    print("+", " ".join(map(str, command)))
    subprocess.run(command, cwd=cwd, check=True)


def main():
    # The build must use tools already available locally.
    import setuptools
    import wheel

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

        # Create a fresh environment and install only the local wheel.
        venv.EnvBuilder(with_pip=True).create(environment)

        if os.name == "nt":
            python = environment / "Scripts" / "python.exe"
        else:
            python = environment / "bin" / "python"

        run(
            [
                str(python), "-m", "pip", "install",
                "--no-index", "--no-deps", str(wheels[0]),
            ],
            cwd=outside,
        )

        # -I ignores PYTHONPATH and the current working directory.
        # The process also runs outside the source checkout.
        smoke_test = textwrap.dedent("""
            from datetime import datetime, timezone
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
                == now.replace() + __import__("datetime").timedelta(minutes=10),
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

            print("PASS: installed wheel verified")
            print(f"Imported from: {installed}")
        """)

        # Confirm that Python imports the installed distribution.
        origin_check = """
from pathlib import Path
import importlib.metadata
import sysconfig
import altsun_retry_policy as policy

installed = Path(policy.__file__).resolve()
site_packages = Path(sysconfig.get_paths()["purelib"]).resolve()

assert installed.is_relative_to(site_packages), (
    f"Imported outside site-packages: {installed}"
)

assert importlib.metadata.version("altsun-retry-policy") == "0.1.0"

print(f"PASS: imported installed package from {installed}")
"""

        run(
            [str(python), "-I", "-c", origin_check],
            cwd=outside,
        )

        # Run the full existing verification suite against that installation.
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
