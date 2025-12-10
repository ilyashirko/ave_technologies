import os

import uvicorn

from settings import env

if __name__ == "__main__":
    cpus = os.cpu_count() or 1
    uvicorn.run(
        "app.main:app",
        host=env.APP_HOST,
        port=env.APP_PORT,
        log_level=env.APP_LOG_LEVEL,
        workers=cpus * 2,
    )
