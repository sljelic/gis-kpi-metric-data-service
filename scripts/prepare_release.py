import re
import subprocess
import sys
import tomllib
from pathlib import Path

from packaging.version import Version


def main():
    version = str(Version(sys.argv[1]))
    root = Path(__file__).resolve().parents[1]
    pyproject = root / "pyproject.toml"
    text = pyproject.read_text(encoding="utf-8")

    project_section = re.search(
        r"(?ms)^\[project\][ \t]*\n(.*?)(?=^\[|\Z)", text
    )
    if project_section is None:
        raise SystemExit("Missing [project] in pyproject.toml")

    section, count = re.subn(
        r"""(?m)^([ \t]*version[ \t]*=[ \t]*)(?:"[^"]*"|'[^']*')""",
        lambda match: f'{match[1]}"{version}"',
        project_section[1],
    )
    updated = text[:project_section.start(1)] + section + text[project_section.end(1):]
    if count != 1 or tomllib.loads(updated)["project"].get("version") != version:
        raise SystemExit("Expected one static [project].version in pyproject.toml")

    pyproject.write_text(updated, encoding="utf-8")
    subprocess.run([sys.executable, "-m", "build"], cwd=root, check=True)


if __name__ == "__main__":
    main()