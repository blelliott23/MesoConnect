#!/usr/bin/env python3
"""Import a checked-out MesoConnect tutorial and its atlas release."""
from hashlib import sha256
from pathlib import Path
import re
import shutil
import stat
import subprocess
import sys
from tempfile import TemporaryDirectory
from zipfile import ZipFile


ROOT = Path(__file__).resolve().parents[2]
ATLAS = Path("MesoConnect_Atlas")
ARCHIVE = Path("MesoConnect_Atlas.zip")
CHECKSUM = ARCHIVE.with_suffix(".zip.sha256")
SITE_DOWNLOADS = Path("static/downloads")
UPSTREAM_PATH = "/MesoConnect-Tutorial/"
VERCEL_URL = "https://mesoconnect.vercel.app"
LOCAL_SITE_FILES = (Path("README.md"), Path("vercel.json"))


def git(directory, *args):
    return subprocess.check_output(["git", "-C", str(directory), *args]).decode()


def tracked_files(directory):
    return {Path(name) for name in git(directory, "ls-files", "-z").split("\0") if name}


def read_atlas(site, output):
    archive = site / SITE_DOWNLOADS / ARCHIVE
    checksum = site / SITE_DOWNLOADS / CHECKSUM
    expected, name = checksum.read_text().split()
    if name != ARCHIVE.name or sha256(archive.read_bytes()).hexdigest() != expected:
        raise ValueError("Upstream atlas archive does not match its SHA-256 checksum")

    files = set()
    with ZipFile(archive) as bundle:
        for member in bundle.infolist():
            path = Path(member.filename)
            if (not path.parts or path.parts[0] != ATLAS.name or ".." in path.parts
                    or stat.S_ISLNK(member.external_attr >> 16) or ".git" in path.parts):
                raise ValueError(f"Unexpected atlas ZIP entry: {member.filename}")
            if not member.is_dir():
                relative = path.relative_to(ATLAS)
                if relative in files:
                    raise ValueError(f"Duplicate atlas ZIP entry: {member.filename}")
                files.add(relative)
                bundle.extract(member, output.parent)

    required = {Path("LICENSE"), Path("README.md"), Path("mesoconnect_subject_counts.csv")}
    if not required <= files or not any(path.name.endswith(".nii.gz") for path in files):
        raise ValueError("Upstream ZIP does not contain the expected atlas data and documentation")
    return files


def prepare_site(upstream, site):
    files = {
        path for path in tracked_files(upstream)
        if path not in LOCAL_SITE_FILES and path.parts[0] != ".github"
    }
    for path in sorted(files):
        source = upstream / path
        target = site / path
        if not source.is_file() or source.is_symlink():
            raise ValueError(f"Expected a regular upstream file: {path}")
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(source, target)

        if path.parts[0] in {"docs", "src"} and path.suffix in {".md", ".mdx", ".ts", ".tsx", ".js", ".jsx"}:
            content = target.read_text(encoding="utf-8")
            adjusted = content.replace(f"pathname://{UPSTREAM_PATH}", "pathname:///")
            if adjusted != content:
                target.write_text(adjusted, encoding="utf-8")

    config = site / "docusaurus.config.ts"
    content = config.read_text(encoding="utf-8")
    for field, value in (("url", VERCEL_URL), ("baseUrl", "/")):
        content, count = re.subn(
            rf"(?m)^  {field}: ['\"][^'\"]*['\"],$", f"  {field}: '{value}',", content
        )
        if count != 1:
            raise ValueError(f"Could not set {field} in the upstream Docusaurus config")
    config.write_text(content.replace(f"pathname://{UPSTREAM_PATH}", "pathname:///"), encoding="utf-8")
    return files


def install_tree(source, destination, incoming, previous):
    for path in sorted(previous - incoming):
        filename = destination / path
        filename.unlink(missing_ok=True)
        for parent in filename.parents:
            if parent == destination or not parent.is_dir() or any(parent.iterdir()):
                break
            parent.rmdir()

    for path in sorted(incoming):
        target = destination / path
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(source / path, target)


def main(upstream):
    revision = git(upstream, "rev-parse", "HEAD").strip()
    previous = tracked_files(ROOT)

    with TemporaryDirectory() as temporary:
        site = Path(temporary) / "website"
        data = Path(temporary) / ATLAS
        website_files = prepare_site(upstream, site)
        atlas_files = read_atlas(site, data)
        for source, folder, incoming, local_files in (
            (site, Path("website"), website_files, LOCAL_SITE_FILES),
            (data, Path("data") / ATLAS, atlas_files, ()),
        ):
            existing = {p.relative_to(folder) for p in previous if folder in p.parents}
            install_tree(source, ROOT / folder, incoming, existing.difference(local_files))

        for path in (ARCHIVE, CHECKSUM):
            shutil.copy2(site / SITE_DOWNLOADS / path, ROOT / "downloads" / path)

    (ROOT / ".github/mesoconnect-upstream").write_text(f"{revision}\n", encoding="ascii")
    print(f"Imported tutorial {revision} and {len(atlas_files)} atlas files")


if __name__ == "__main__":
    main(Path(sys.argv[1]).resolve())
