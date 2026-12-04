"""Clear the 'last modified by' property that Word/PowerPoint (or the python-pptx template) write
into the generated Office files, so no local account name is distributed with the package.
Usage: python scrub_metadata.py file.docx|file.pptx [...]"""
import re
import shutil
import sys
import tempfile
import zipfile

for path in sys.argv[1:]:
    tmp = tempfile.NamedTemporaryFile(delete=False, suffix=".zip").name
    with zipfile.ZipFile(path) as zin, zipfile.ZipFile(tmp, "w", zipfile.ZIP_DEFLATED) as zout:
        for item in zin.infolist():
            data = zin.read(item.filename)
            if item.filename == "docProps/core.xml":
                data = re.sub(rb"<cp:lastModifiedBy>[^<]*</cp:lastModifiedBy>", b"<cp:lastModifiedBy></cp:lastModifiedBy>", data)
            zout.writestr(item, data)
    shutil.move(tmp, path)
    print("scrubbed", path)
