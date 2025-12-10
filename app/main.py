from routers.v1.phones import router as v1_phones_router
from settings import app

app.include_router(v1_phones_router, prefix="/v1/phones")


