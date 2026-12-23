"""Write the OpenAPI schema of the API to a file, without starting the server.

The frontend uses it to generate TypeScript types: `cd frontend && npm run generate:api`.
"""

import json
import sys
from pathlib import Path

from app.main import app

if __name__ == "__main__":
    Path(sys.argv[1]).write_text(json.dumps(app.openapi(), indent=2), encoding="utf-8")
