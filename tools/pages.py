"""Build and inspect the exact archive passed to GitHub Pages. Standard library only."""
import base64
import hashlib
import io
from pathlib import Path
import re
import subprocess
import sys
import tarfile
import tempfile

PUBLIC = ("index.html", "demo/index.html")


def source(name):
    return subprocess.check_output(["git", "show", "HEAD:" + name])


def verify_html(data):
    html = data.decode()
    tags = re.findall(r'<meta http-equiv="Content-Security-Policy" content="([^"]+)">', html)
    policy = "default-src 'none'; base-uri 'none'; form-action 'none'; connect-src 'none';"
    for tag in ("style", "script"):
        blocks = re.findall(f"<{tag}>(.*?)</{tag}>", html, re.S)
        if blocks:
            hashes = [base64.b64encode(hashlib.sha256(b.encode()).digest()).decode() for b in blocks]
            policy += f" {tag}-src " + " ".join("'sha256-" + h + "'" for h in hashes) + ";"
    if tags != [policy] or html.index(tags[0]) > html.index("<style>"):
        raise ValueError("Incorrect or late CSP")


def inspect(archive, expected):
    seen = set()
    directories = set()
    with tarfile.open(archive, "r:") as tar:
        for entry in tar:
            if entry.isdir() and entry.name in (".", "./demo") and entry.name not in directories:
                directories.add(entry.name)
                continue
            if not entry.name.startswith("./"):
                raise ValueError("Noncanonical archive path")
            path = entry.name[2:]
            if path not in PUBLIC or path in seen or not entry.isfile():
                raise ValueError("Unexpected archive member")
            if entry.size != len(expected[path]) or tar.extractfile(entry).read() != expected[path]:
                raise ValueError("Content changed")
            seen.add(path)
    if seen != set(PUBLIC) or directories != {".", "./demo"}:
        raise ValueError("Incomplete site")


def build(target, expected):
    # Match the directory entries and relative paths used by upload-pages-artifact.
    target = target.absolute()
    with tempfile.TemporaryDirectory() as stage:
        root = Path(stage)
        (root / "demo").mkdir(mode=0o755)
        root.chmod(0o755)
        for name in PUBLIC:
            path = Path(name)
            if path.is_symlink() or path.parent.is_symlink() or not path.is_file():
                raise ValueError("Invalid source")
            data = path.read_bytes()
            verify_html(data)
            (root / name).write_bytes(data)
        with target.open("xb") as output:
            subprocess.run(["tar", "--directory", stage, "--create", "--file=-", "."],
                           stdout=output, check=True)
    inspect(target, expected)


def negative_tests(expected):
    with tempfile.TemporaryDirectory() as tmp:
        archive = Path(tmp) / "bad.tar"
        for case in ("extra", "missing", "duplicate", "changed", "symlink", "hardlink", "traversal"):
            with tarfile.open(archive, "w") as tar:
                for directory in (".", "./demo"):
                    folder = tarfile.TarInfo(directory)
                    folder.type = tarfile.DIRTYPE
                    tar.addfile(folder)
                for name in PUBLIC:
                    if case == "missing" and name == "index.html":
                        continue
                    data = expected[name]
                    if case == "changed":
                        data = b"!" + data[1:]
                    entry = tarfile.TarInfo("./" + name)
                    entry.size = len(data)
                    if case in ("symlink", "hardlink"):
                        entry.type = tarfile.SYMTYPE if case == "symlink" else tarfile.LNKTYPE
                        entry.linkname = "private"
                        entry.size = 0
                    tar.addfile(entry, io.BytesIO(data))
                if case in ("extra", "duplicate", "traversal"):
                    tar.addfile(tarfile.TarInfo(dict(extra="./.env", duplicate="./index.html",
                                                    traversal="./../private")[case]))
            try:
                inspect(archive, expected)
            except ValueError:
                continue
            raise AssertionError(case)
    print("Seven invalid archives rejected")


if __name__ == "__main__":
    expected = {name: source(name) for name in PUBLIC}
    negative_tests(expected)
    build(Path(sys.argv[1]), expected)
    for name, data in expected.items():
        print(hashlib.sha256(data).hexdigest(), name)
