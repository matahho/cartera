from pathlib import Path

import dotenv
from django.core.wsgi import get_wsgi_application

dotenv.read_dotenv(Path(__file__).resolve().parent.parent.parent)

application = get_wsgi_application()
