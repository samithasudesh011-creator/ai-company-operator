"""Run the fixed tests against a candidate file in a locked-down Docker container."""
import shutil
import subprocess
import tempfile
import uuid
from pathlib import Path

BACKEND = Path(__file__).resolve().parents[1]
IMAGE = "aco-sandbox"


class SandboxError(Exception):
    """The sandbox itself failed (Docker not running, image missing)."""


def run_tests(filename: str, content: str) -> tuple[bool, str]:
    with tempfile.TemporaryDirectory() as tmp:
        work = Path(tmp)
        # only source files are copied, so .env never reaches the container
        for folder in ("app", "sandbox_tests"):
            shutil.copytree(BACKEND / folder, work / folder,
                            ignore=shutil.ignore_patterns("__pycache__", ".env"))
        (work / "app" / filename).write_text(content, encoding="utf-8")
        name = f"aco-{uuid.uuid4().hex[:12]}"
        cmd = [
            "docker", "run", "--rm", "--name", name, "--pull", "never",
            "--network", "none", "--memory", "256m", "--cpus", "1", "--pids-limit", "128",
            "--read-only", "--tmpfs", "/tmp", "--cap-drop", "ALL",
            "--security-opt", "no-new-privileges", "--user", "1000",
            "-e", "PYTHONDONTWRITEBYTECODE=1", "-e", "PYTHONPATH=/work",
            "-v", f"{work}:/work:ro", "-w", "/work", IMAGE,
            "python", "-m", "pytest", "-q", "-p", "no:cacheprovider", "sandbox_tests",
        ]
        try:
            res = subprocess.run(cmd, capture_output=True, text=True,
                                 encoding="utf-8", errors="replace", timeout=90)
        except FileNotFoundError as e:
            raise SandboxError("docker command not found") from e
        except subprocess.TimeoutExpired:
            subprocess.run(["docker", "rm", "-f", name], capture_output=True)
            return False, "Tests timed out after 90 seconds"
    if res.returncode in (125, 126, 127):
        raise SandboxError(f"Docker failed: {res.stderr[-300:]}")
    return res.returncode == 0, (res.stdout + res.stderr)[-3000:]
