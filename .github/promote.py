"""Publish one reviewed file from a main-branch release. Requires a pinned SSH host."""
import argparse
import hashlib
import inspect
from pathlib import Path
import re
import shlex
import subprocess
import sys
import urllib.request

SITE = "aeo"
ALLOWED = r"(?:index\.html|llms\.txt|robots\.txt|sitemap\.xml|assets/(?:index-[\w-]+\.(?:css|js)|fonts\.css|fonts/[\w-]+\.woff2))"


def install(site, allowed, path, before, after, restore):
    import fcntl
    import hashlib
    import os
    from pathlib import Path
    import re
    import stat
    import sys
    import tempfile

    def require(condition):
        if not condition:
            raise ValueError("Refusing unsafe target or digest mismatch")

    def digest(data):
        return hashlib.sha256(data).hexdigest()

    require(re.fullmatch(allowed, path) and re.fullmatch("[a-f0-9]{64}", after))
    require(before == "missing" or re.fullmatch("[a-f0-9]{64}", before))
    os.umask(0o077)
    domain = Path.home() / "domains/kineticgain.com"
    target = domain / "public_html" / site / path
    require(target.resolve() == target and target.parent.is_dir() and not target.is_symlink())
    store = domain / ".kg-file-backups" / site
    require(store.resolve() == store)
    store.mkdir(mode=0o700, parents=True, exist_ok=True)
    require(store.stat().st_mode & 0o077 == 0)
    with (store / "publish.lock").open("a") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        def current():
            require(not target.is_symlink() and target.resolve() == target)
            if not target.exists():
                return "missing"
            require(target.is_file() and target.stat().st_nlink == 1)
            return digest(target.read_bytes())

        previous = current()
        if previous == after:
            print("Already current", after)
            return
        require(previous == before)
        mode = 0o644
        if previous != "missing":
            mode = stat.S_IMODE(target.stat().st_mode)
            backup = store / previous
            require(not backup.is_symlink())
            if not backup.exists():
                with backup.open("xb") as output:
                    output.write(target.read_bytes())
                    output.flush()
                    os.fsync(output.fileno())
            require(digest(backup.read_bytes()) == previous)
        if restore:
            require(not (store / after).is_symlink())
            data = (store / after).read_bytes()
        else:
            data = sys.stdin.buffer.read()
        require(data and digest(data) == after)
        with tempfile.NamedTemporaryFile(dir=str(store), delete=False) as out:
            tmp = Path(out.name)
            out.write(data)
            out.flush()
            os.fsync(out.fileno())
        try:
            tmp.chmod(mode)
            require(digest(tmp.read_bytes()) == after and current() == previous)
            os.replace(str(tmp), str(target))
            require(current() == after)
        finally:
            if tmp.exists():
                tmp.unlink()
        print("Published", path, after)


def promote(args, ssh):
    if not re.fullmatch(ALLOWED, args.path) or not re.fullmatch("[0-9a-f]{64}", args.after):
        sys.exit("Select a public release file and a SHA-256 digest")
    if args.restore:
        data = b""
    else:
        head = subprocess.check_output(["git", "ls-remote", "--exit-code", "origin", "refs/heads/main"], text=True).split()[0]
        root = Path(args.artifact).resolve()
        file = root / "site" / args.path
        if (root / "revision").read_text().strip() != head or file.resolve() != file:
            sys.exit("Expected a current main artifact with regular files")
        data = file.read_bytes()
        if hashlib.sha256(data).hexdigest() != args.after:
            sys.exit("Artifact digest mismatch")
    program = inspect.getsource(install) + "\ninstall(*" + repr((SITE, ALLOWED, args.path, args.before, args.after, args.restore)) + ")"
    subprocess.run([*ssh, "python3 -c " + shlex.quote(program)], input=data, check=True, timeout=120)
    url = "https://" + SITE + ".kineticgain.com/" + ("" if args.path == "index.html" else args.path)
    with urllib.request.urlopen(url, timeout=30) as page:
        if page.status != 200 or page.url != url or hashlib.sha256(page.read()).hexdigest() != args.after:
            sys.exit("Public response differs. Check origin and cache before retrying.")
    print("Verified", url)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("path")
    parser.add_argument("before")
    parser.add_argument("after")
    parser.add_argument("--host", default="kg-production", help="Local OpenSSH alias")
    source = parser.add_mutually_exclusive_group(required=True)
    source.add_argument("--artifact")
    source.add_argument("--restore", action="store_true")
    args = parser.parse_args()
    if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9.-]*", args.host):
        parser.error("Invalid SSH alias")
    promote(args, ["ssh", "-T", "-oBatchMode=yes", "-oIdentitiesOnly=yes",
                   "-oStrictHostKeyChecking=yes", "-oConnectTimeout=15", args.host])
