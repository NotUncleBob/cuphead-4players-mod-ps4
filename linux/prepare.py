"""Validate the release inputs and stage an offline, disposable .NET project."""

import hashlib
import shutil
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
LIBRARY_DIGEST = "d0304ed1f0f9c4f3f8e917e53c52c711b1c9088c8917b8a6d847064b3dea1afb"
BACKUPS = (
    ("base", 3751018496, "ba60ebad96c212510e4aaa83e74bded7a370adce16ae3f89e920a8261d187af9"),
    ("update", 247595008, "53b3929612346e62a75574d79fe5c809458a89a22d04c8f3ef912ce038ce7a84"),
    ("DLC", 1754005504, "f5033afee99cfd8c1f2779afa9110428eabb3f65118dd18b5e87743a5bd1005a"),
)


def check_backup(path, label, size, expected):
    if path.stat().st_size != size:
        raise ValueError(f"Wrong {label} size. Check the EU backup.")
    with path.open("rb") as stream:
        if hashlib.file_digest(stream, "sha256").hexdigest() != expected:
            raise ValueError(f"Wrong {label} SHA-256. Check the EU backup.")
    print(f"Verified {label}: {expected}", flush=True)


def library_sources(root):
    files = [p for p in (root / "LibOrbisPkg").rglob("*.cs")
             if not {"bin", "obj"}.intersection(p.relative_to(root).parts)
             and p.name != "AssemblyInfo.cs"]
    files.append(root / "LibOrbisPkgTests" / "TestHelper.cs")
    sources = {p.relative_to(root).as_posix(): p.read_bytes().replace(b"\r\n", b"\n")
               for p in files}
    manifest = "".join(f"{name} {hashlib.sha256(data).hexdigest()}\n"
                       for name, data in sorted(sources.items()))
    if len(sources) != 38 or hashlib.sha256(manifest.encode()).hexdigest() != LIBRARY_DIGEST:
        raise ValueError("Unexpected LibOrbisPkg source. Use the pinned revision.")
    return sources


def stage_host(sources):
    # Apply the same file inventory and exact-read rules as the tested release.
    # Read each backup through a read-only mapping, including on read-only mounts.
    edits = {
        "LibOrbisPkg/PFS/PfsProperties.cs": (
            'if(isApp && props.RootDir.GetFile("sce_sys/keystone") == null)',
            'if(props.VolumeType == GP4.VolumeType.pkg_ps4_app && props.RootDir.GetFile("sce_sys/keystone") == null)'),
        "LibOrbisPkg/PFS/PFSCReader.cs": (
            "ds.Read(output, 0, hdr.BlockSz);",
            "ds.ReadExactly(output, 0, hdr.BlockSz);"),
        "LibOrbisPkgTests/TestHelper.cs": (
            "MemoryMappedFile.CreateFromFile(pkgPath)",
            "MemoryMappedFile.CreateFromFile(pkgPath, System.IO.FileMode.Open, null, 0, MemoryMappedFileAccess.Read)"),
    }
    for name, (old, new) in edits.items():
        data = sources[name]
        if old.encode() not in data:
            raise ValueError(f"Unexpected library format: {name}")
        sources[name] = data.replace(old.encode(), new.encode())
    host = Path("host")
    host.mkdir()
    for name, data in sources.items():
        destination = host / name
        destination.parent.mkdir(parents=True, exist_ok=True)
        destination.write_bytes(data)
    for name in ("PackageHost.cs", "PackageHost.csproj", "NuGet.Config"):
        shutil.copyfile(HERE / name, host / name)
    shutil.copyfile(ROOT / "Package.cs", host / "Package.cs")


def main(mode, library, *inputs):
    if sys.version_info < (3, 11) or not __debug__:
        raise ValueError("Use Python 3.11 or newer with assertions enabled.")
    from PIL import __version__ as pillow_version
    if pillow_version != "13.0.0":
        raise ValueError("Install Pillow 13.0.0 in the active environment.")
    if mode == "delta":
        for line in (HERE / "delta.sha256").read_text(encoding="utf-8").splitlines():
            expected, name = line.split("  ", 1)
            if hashlib.sha256((ROOT / name).read_bytes()).hexdigest() != expected:
                raise ValueError(f"Modified delta input: {name}")
    sources = library_sources(Path(library))
    for path, info in zip(inputs, BACKUPS, strict=True):
        check_backup(Path(path), *info)
    stage_host(sources)


if __name__ == "__main__":
    try:
        main(*sys.argv[1:])
    except (OSError, ImportError, ValueError) as error:
        sys.exit(f"Error: {error}")
