"""Fills the TOC field (and page numbers) of generated .docx files using LibreOffice headless (UNO).

Run with LibreOffice's bundled Python:
  /Applications/LibreOffice.app/Contents/Resources/python documentation/update_toc.py documentation/practices/*.docx
"""

import os
import subprocess
import sys
import time

import uno  # type: ignore  # provided by LibreOffice
from com.sun.star.beans import PropertyValue  # type: ignore

SOFFICE = "/Applications/LibreOffice.app/Contents/MacOS/soffice"
PIPE = "qonaqhub_toc"


def prop(name, value):
    p = PropertyValue()
    p.Name, p.Value = name, value
    return p


def main(paths):
    proc = subprocess.Popen([SOFFICE, "--headless", "--invisible", "--norestore", f"--accept=pipe,name={PIPE};urp;"])
    try:
        local = uno.getComponentContext()
        resolver = local.ServiceManager.createInstanceWithContext("com.sun.star.bridge.UnoUrlResolver", local)
        for _ in range(60):
            try:
                ctx = resolver.resolve(f"uno:pipe,name={PIPE};urp;StarOffice.ComponentContext")
                break
            except Exception:  # LibreOffice is still starting
                time.sleep(0.5)
        desktop = ctx.ServiceManager.createInstanceWithContext("com.sun.star.frame.Desktop", ctx)
        for path in paths:
            url = uno.systemPathToFileUrl(os.path.abspath(path))
            doc = desktop.loadComponentFromURL(url, "_blank", 0, (prop("Hidden", True),))
            indexes = doc.getDocumentIndexes()
            count = indexes.getCount()
            for i in range(count):
                indexes.getByIndex(i).update()
            doc.refresh()
            doc.storeToURL(url, (prop("FilterName", "MS Word 2007 XML"),))
            doc.close(True)
            print("TOC updated:", path, f"({count} index)")
    finally:
        proc.terminate()
        proc.wait(timeout=30)


if __name__ == "__main__":
    main(sys.argv[1:])
