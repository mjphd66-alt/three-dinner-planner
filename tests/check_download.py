"""Check the one-file download, or recreate it with --build (standard library only)."""
from pathlib import Path
import sys
from zipfile import ZipFile, ZipInfo, ZIP_DEFLATED

root = Path(__file__).resolve().parents[1]
source = root / 'five-nights.html'
archive = source.with_suffix('.zip')
data = source.read_bytes()

if sys.argv[1:] == ['--build']:
    item = ZipInfo(source.name, (1980, 1, 1, 0, 0, 0))
    item.create_system = 0
    item.external_attr = 0x20
    with ZipFile(archive, 'w') as bundle:
        bundle.writestr(item, data, compress_type=ZIP_DEFLATED, compresslevel=9)

with ZipFile(archive) as bundle:
    if bundle.namelist() != [source.name] or bundle.read(source.name) != data:
        raise SystemExit('Expected only the current five-nights.html at the ZIP root.')
    item = bundle.getinfo(source.name)
    if bundle.comment or item.comment or item.extra or item.date_time != (1980, 1, 1, 0, 0, 0):
        raise SystemExit('Unexpected ZIP metadata. Rebuild with --build.')
print('Verified one matching HTML file:', len(data), 'bytes')
