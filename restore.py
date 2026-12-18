"""Restore the unchanged order archive. No network, passwords or dependencies."""
from pathlib import Path
import hashlib
root = Path(__file__).resolve().parent
parts = [root / 'delivery' / f'R18.zip.{i:03d}' for i in range(1, 5)]
expected = '830f19c4552d0f35aa1f591e0bf8be5b5ff8c5e94eafd579a5aa01b7f1b8a327'
dest = root / 'PCB-Parser-R18.zip'
h = hashlib.sha256()
for part in parts:
    h.update(part.read_bytes())
if h.hexdigest() != expected:
    raise SystemExit('Archive integrity failure. Download the complete repository.')
if not dest.exists():
    with dest.open('xb') as f:
        for part in parts:
            f.write(part.read_bytes())
if hashlib.sha256(dest.read_bytes()).hexdigest() != expected:
    raise SystemExit('An existing archive has different bytes.')
print('SHA256 OK', expected, dest.name)
