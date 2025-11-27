#!/usr/bin/env python
"""Django's command-line utility for administrative tasks."""
import os
import sys
from os.path import abspath, dirname, join, exists

# If the repository has a project-local virtualenv at .venv, prefer that
# Python interpreter so users don't need to remember to "activate" it.
# This makes `python manage.py` work even if the venv isn't activated.
_THIS_DIR = dirname(abspath(__file__))
_VENV_PY = join(_THIS_DIR, '.venv', 'bin', 'python')
if exists(_VENV_PY) and sys.executable != _VENV_PY:
    # Re-exec the same command line using the venv python interpreter.
    # This is a convenience so `python manage.py` works out-of-the-box.
    os.execv(_VENV_PY, [_VENV_PY] + sys.argv)

def main():
    os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'hungryho.settings')
    try:
        from django.core.management import execute_from_command_line
    except ImportError as exc:
        raise ImportError(
            "Couldn't import Django. Are you sure it's installed and "
            "available on your PYTHONPATH environment variable? Did you "
            "forget to activate a virtual environment?"
        ) from exc
    execute_from_command_line(sys.argv)

if __name__ == '__main__':
    main()