"""Exercise the PowerShell installer with a disposable project and mock native git."""
import os
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
POWERSHELL = shutil.which("powershell.exe") if os.name == "nt" else None


@unittest.skipUnless(POWERSHELL, "requires Windows PowerShell")
class TestWindowsInstaller(unittest.TestCase):
    def run_installer(self, git_script, existing=False):
        with tempfile.TemporaryDirectory(prefix="lceda-install-") as directory:
            base = Path(directory)
            fake_bin = base / "bin"
            fake_bin.mkdir()
            (fake_bin / "git.cmd").write_bytes(
                ("@echo off\r\n" + git_script.replace("\n", "\r\n")).encode("ascii")
            )
            dest = base / ".agents" / "skills" / "lceda-layout-skill"
            if existing:
                (dest / ".git").mkdir(parents=True)
                (dest / "SKILL.md").write_text("existing", encoding="utf-8")
            env = os.environ.copy()
            env["PATH"] = str(fake_bin) + os.pathsep + env["PATH"]
            env["LCEDA_SKILL_TARGET"] = "local"
            env["LCEDA_TEST_INSTALLER"] = str(ROOT / "scripts" / "install.ps1")
            proc = subprocess.run(
                [POWERSHELL, "-NoProfile", "-NonInteractive", "-Command",
                 "[Console]::OutputEncoding = [Text.UTF8Encoding]::new($false); "
                 "& ([scriptblock]::Create([IO.File]::ReadAllText($env:LCEDA_TEST_INSTALLER)))"],
                cwd=base, env=env, capture_output=True, timeout=30,
            )
            output = (proc.stdout + proc.stderr).decode("utf-8", errors="replace")
            return proc.returncode, output, (dest / "SKILL.md").is_file()

    def test_clone_failure(self):
        code, output, _ = self.run_installer("exit /b 42")
        self.assertNotEqual(code, 0, output)
        self.assertNotIn("Skill 已就绪", output)

    def test_pull_failure(self):
        code, output, exists = self.run_installer("exit /b 43", existing=True)
        self.assertNotEqual(code, 0, output)
        self.assertTrue(exists)
        self.assertNotIn("Skill 已就绪", output)

    def test_missing_skill_after_git_success(self):
        code, output, exists = self.run_installer("exit /b 0")
        self.assertNotEqual(code, 0, output)
        self.assertFalse(exists)
        self.assertNotIn("Skill 已就绪", output)

    def test_clone_success(self):
        code, output, exists = self.run_installer(
            'mkdir "%~5"\necho test>"%~5\\SKILL.md"\nexit /b 0'
        )
        self.assertEqual(code, 0, output)
        self.assertTrue(exists)
        self.assertIn("Skill 已就绪", output)
