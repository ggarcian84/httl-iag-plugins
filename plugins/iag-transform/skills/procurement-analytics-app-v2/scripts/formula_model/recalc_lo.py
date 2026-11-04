"""Recalculate an .xlsx with LibreOffice (headless, UNO) and save it as .xlsx with the computed values cached, so openpyxl
(data_only=True) can read the results of the formula model.

    python recalc_lo.py in.xlsx out.xlsx [port]

Needs LibreOffice (soffice) and its Python UNO bridge (on Debian/Ubuntu: python3-uno). A model with ~500k formulas loads in
~25 s and recalculates in a few seconds. LibreOffice is more permissive than desktop Excel: run xlsx_formula_check.py too.
"""
import os
import subprocess
import sys
import time

import uno
from com.sun.star.beans import PropertyValue

src, dst = os.path.abspath(sys.argv[1]), os.path.abspath(sys.argv[2])
port = sys.argv[3] if len(sys.argv) > 3 else '2202'
proc = subprocess.Popen(['soffice', '--headless', '--invisible', '--norestore', f'--accept=socket,host=localhost,port={port};urp;'])
ctx = None
for _ in range(90):
    try:
        local = uno.getComponentContext()
        resolver = local.ServiceManager.createInstanceWithContext('com.sun.star.bridge.UnoUrlResolver', local)
        ctx = resolver.resolve(f'uno:socket,host=localhost,port={port};urp;StarOffice.ComponentContext')
        break
    except Exception:
        time.sleep(1)
if ctx is None:
    sys.exit('LibreOffice did not start')
desk = ctx.ServiceManager.createInstanceWithContext('com.sun.star.frame.Desktop', ctx)


def pv(name, value):
    p = PropertyValue()
    p.Name, p.Value = name, value
    return p


t = time.time()
doc = desk.loadComponentFromURL(uno.systemPathToFileUrl(src), '_blank', 0, (pv('Hidden', True),))
print('load s', round(time.time() - t, 1))
t = time.time()
doc.calculateAll()
print('calc s', round(time.time() - t, 1))
doc.storeToURL(uno.systemPathToFileUrl(dst), (pv('FilterName', 'Calc MS Excel 2007 XML'),))
doc.close(True)
try:
    desk.terminate()
except Exception:
    pass
proc.wait(timeout=60)
