"""Check tracked studio sources without opening or modifying an editor."""

import argparse
import shutil
import subprocess
import sys
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parents[2]


def run(*args, **options):
    return subprocess.run(args, cwd=ROOT, check=True, **options)


def scripts():
    result = run("git", "ls-files", "-z", "--", "Common", "Games", stdout=subprocess.PIPE)
    files = [Path(name) for name in result.stdout.decode().split("\0") if name]
    python = [p for p in files if p.suffix == ".py"]
    for path in python:
        compile((ROOT / path).read_bytes(), str(path), "exec")
    for action in (("check",), ("format", "--check")):
        run(sys.executable, "-m", "ruff", *action, "--no-cache", *python)
    csharp = [p for p in files if p.suffix == ".cs"]
    with TemporaryDirectory() as tmp:
        shutil.copyfile(ROOT / ".editorconfig", Path(tmp) / ".editorconfig")
        for path in csharp:
            dest = Path(tmp) / path
            dest.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(ROOT / path, dest)
        run("dotnet", "format", "whitespace", tmp, "--folder", "--verify-no-changes")
    shell = [p for p in files if p.suffix == ".ps1"]
    for path in shell:
        run(
            "pwsh",
            "-NoProfile",
            "-Command",
            """
        $errors = $null
        [void][System.Management.Automation.Language.Parser]::ParseInput(
            [Console]::In.ReadToEnd(), [ref]$null, [ref]$errors)
        if ($errors.Count) { $errors; exit 1 }
        """,
            input=(ROOT / path).read_bytes(),
        )
    print(f"Checked {len(python)} Python, {len(csharp)} C# and {len(shell)} PowerShell sources")


def check_daz(package):
    with ZipFile(package) as archive:
        scripts = [name for name in archive.namelist() if name.endswith(".dsa")]
        if not scripts:
            raise ValueError("No generated DAZ scripts")
        for name in scripts:
            run("node", "--check", input=archive.read(name))
        print(f"Parsed {len(scripts)} generated DAZ scripts")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--daz", type=Path, help="Also parse all scripts in an assembled DAZ ZIP")
    args = parser.parse_args()
    scripts()
    if args.daz:
        check_daz(args.daz)
