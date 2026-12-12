import os
from django.core.asgi import get_asgi_application
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "green_life_clinic.settings")
application = get_asgi_application()
