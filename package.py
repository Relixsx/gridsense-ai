"""Create a self-contained public source download and isolated Passenger ZIP."""

from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED

base = Path(__file__).resolve().parent


def pack(out, files):
    with ZipFile(out, "w", ZIP_DEFLATED, compresslevel=9) as z:
        for p in sorted(files):
            if p.is_file() and "__pycache__" not in p.parts and p.name != ".DS_Store":
                z.write(p, p.relative_to(base))
    with ZipFile(out) as z:
        assert z.testzip() is None
        print(out.name, out.stat().st_size, len(z.namelist()))


sources = [
    "README.md",
    "LICENSE",
    "CONTRIBUTIONS.md",
    "DEPLOY.md",
    "SECURITY.md",
    ".gitignore",
    "verify.sh",
    "train.py",
    "explore.py",
    "robustness.py",
    "report.py",
    "package.py",
    "requirements-training.txt",
    "requirements-cpanel.txt",
    "passenger_wsgi.py",
]
paths = [base / n for n in sources]
for d in ["tests", "docs", "data", "dist"]:
    paths.extend(p for p in (base / d).rglob("*") if p.suffix != ".zip")
pack(base / "dist/GridSense_Code.zip", paths)
pack(
    base / "GridSense_cPanel.zip",
    [
        base / "passenger_wsgi.py",
        base / "requirements-cpanel.txt",
        *(base / "dist").iterdir(),
    ],
)
