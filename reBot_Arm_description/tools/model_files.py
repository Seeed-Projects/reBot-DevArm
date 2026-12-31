"""Read and synchronize generated arm and wrist files with standard Python."""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def read_json(path):
    return json.loads(path.read_text(encoding="utf8"))


def json_bytes(data):
    return (json.dumps(data, indent=2) + "\n").encode()


def sync_files(files, check=False):
    """Compare all outputs before writing. A check never creates a missing file."""
    changed = []
    for path, expected in files.items():
        current = path.read_bytes() if path.exists() else None
        if current is not None and path.suffix.lower() in {".xml", ".urdf", ".json", ".obj", ".md"}:
            current = current.replace(b"\r\n", b"\n")
        if current != expected:
            changed.append(path)
            print(path.relative_to(ROOT))
    if check and changed:
        raise SystemExit(f"{len(changed)} model file(s) out of date")
    for path in changed:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(files[path])
    return len(changed)
