"""
PyInstaller hook for tinify
"""
from PyInstaller.utils.hooks import collect_data_files

# Collect tinify data files (including cacert.pem)
datas = collect_data_files('tinify', include_py_files=False)
