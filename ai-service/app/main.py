from fastapi import FastAPI

from app.core.config import settings
from app.core.database import Base, engine

from app.api.business_routes import router as business_router
from app.api.tender_routes import router as tender_router
from app.api.resource_rule_routes import (
    router as resource_rule_router
)

from app.api.technical_rule_routes import (
    router as technical_rule_router
)

from app.api.daily_rate_routes import (
    router as daily_rate_router
)

from app.api.go_no_go_rule_routes import (
    router as go_no_go_rule_router
)

from app.api.go_no_go_routes import (
    router as go_no_go_router
)

from app.api.final_report_routes import (
    router as final_report_router
)


from app.api.pdf_extractor import router as pdf_router

from app.api.download_routes import router as download_router

from app.api.roi_routes import router as roi_router


Base.metadata.create_all(bind=engine)

app = FastAPI(
    title=settings.APP_NAME,
    version="1.0.0"
)

app.include_router(business_router)
app.include_router(tender_router)

app.include_router(
    resource_rule_router
)

app.include_router(
    technical_rule_router
)


@app.get("/")
def root():
    return {
        "service": settings.APP_NAME,
        "status": "running"
    }


@app.get("/health")
def health():
    return {
        "status": "ok"
    }

app.include_router(
    daily_rate_router,
    prefix="/api/v1/daily-rates",
    tags=["Daily Rates"]
)

app.include_router(
    go_no_go_rule_router
)

app.include_router(
    go_no_go_router
)

app.include_router(
    final_report_router
)
app.include_router(pdf_router)


app.include_router(download_router)

from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse

@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request, exc):
    pass  # Sensitive debug output omitted
    pass  # Sensitive debug output omitted
    pass  # Sensitive debug output omitted
    return JSONResponse(
        status_code=422,
        content={"detail": "Invalid request payload"}
    )

app.include_router(
    roi_router
)

