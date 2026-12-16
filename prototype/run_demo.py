"""Start the prototype even when Windows' WMI service is hung.

On Python 3.13 for Windows, `import torch` asks WMI for the OS version through platform._wmi_query. If the WMI
service is stuck, that call never returns and app.py hangs before it prints anything. This launcher makes the
query fail at once, so platform falls back to its non-WMI method, then runs app.py unchanged.

    .\.venv\Scripts\python.exe prototype\run_demo.py --port 8000
"""
import os
import platform
import runpy
import sys


def _skip_wmi(*args, **kwargs):
    raise OSError("WMI query skipped")


platform._wmi_query = _skip_wmi

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.argv[0] = os.path.join(HERE, "app.py")
runpy.run_path(sys.argv[0], run_name="__main__")
