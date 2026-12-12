#!/usr/bin/env python
import os
import sys

def main():
    # Django needs this setting to know which project configuration to load.
    os.environ.setdefault("DJANGO_SETTINGS_MODULE", "greenlife_clinic.settings")
    # Run the command typed in the terminal, such as runserver or migrate.
    from django.core.management import execute_from_command_line
    execute_from_command_line(sys.argv)

if __name__ == "__main__":
    main()
