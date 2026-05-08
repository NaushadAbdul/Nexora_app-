import os
import django
from django.core.management import call_command

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'social_network.settings')
django.setup()

try:
    print("Running makemigrations...")
    call_command('makemigrations', 'core')
    print("Running migrate...")
    call_command('migrate', 'core')
    print("Done!")
except Exception as e:
    print(f"Error: {e}")
