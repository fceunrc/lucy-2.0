# By Carlos Dagorret (c) - 2026
"""FastAPI mock server exposing Teams, Moodle and SIAL on localhost:8001."""

from contextlib import asynccontextmanager

from fastapi import FastAPI, Header, Query, Request
from fastapi.responses import JSONResponse

from mocks.fixtures import reset_storage, seed_sial_with_fixtures
from mocks.moodle_mock import MoodleMock
from mocks.sial_mock import SialMock
from mocks.teams_mock import TeamsMock


@asynccontextmanager
async def lifespan(app: FastAPI):
    reset_storage()
    seed_sial_with_fixtures()
    yield


app = FastAPI(title="LUCY Mock Services", version="2.0.0", lifespan=lifespan)

_teams = TeamsMock()
_moodle = MoodleMock()
_sial = SialMock()


def _bearer(authorization: str | None) -> str:
    """Extract token from 'Authorization: Bearer <token>' header."""
    if not authorization:
        return ""
    return authorization.removeprefix("Bearer ").strip()


def _resp(r):
    return JSONResponse(content=r.json(), status_code=r.status_code)


# ---------------------------------------------------------------------------
# Health
# ---------------------------------------------------------------------------


@app.get("/health")
def health():
    return {"status": "ok", "services": ["teams", "moodle", "sial"]}


# ---------------------------------------------------------------------------
# Teams  —  Microsoft Graph API subset
# ---------------------------------------------------------------------------


@app.post("/teams/v1.0/users", status_code=201)
async def teams_create_user(
    request: Request,
    authorization: str | None = Header(None),
):
    body = await request.json()
    return _resp(
        _teams.create_user(
            token=_bearer(authorization),
            user_principal_name=body.get("userPrincipalName", ""),
            display_name=body.get("displayName", ""),
            mail_nickname=body.get("mailNickname", ""),
            password_profile=body.get("passwordProfile", {}),
        )
    )


@app.get("/teams/v1.0/users/{user_id}")
def teams_get_user(
    user_id: str,
    authorization: str | None = Header(None),
):
    return _resp(_teams.get_user(token=_bearer(authorization), user_id=user_id))


@app.patch("/teams/v1.0/users/{user_id}", status_code=204)
async def teams_update_user(
    user_id: str,
    request: Request,
    authorization: str | None = Header(None),
):
    body = await request.json()
    return _resp(_teams.update_user(token=_bearer(authorization), user_id=user_id, **body))


@app.post("/teams/v1.0/users/batch")
async def teams_get_users_batch(
    request: Request,
    authorization: str | None = Header(None),
):
    body = await request.json()
    return _resp(
        _teams.get_users_batch(
            token=_bearer(authorization),
            users_list=body.get("ids", []),
        )
    )


@app.post("/teams/v1.0/users/{user_id}/assignLicense")
async def teams_assign_license(
    user_id: str,
    request: Request,
    authorization: str | None = Header(None),
):
    body = await request.json()
    add = body.get("addLicenses", [{}])
    first = add[0] if add else {}
    return _resp(
        _teams.assign_license(
            token=_bearer(authorization),
            user_id=user_id,
            sku_id=first.get("skuId", ""),
            disabled_plans=first.get("disabledPlans"),
        )
    )


# ---------------------------------------------------------------------------
# Moodle  —  webservice/rest/server.php
# ---------------------------------------------------------------------------


@app.api_route("/moodle/webservice/rest/server.php", methods=["GET", "POST"])
async def moodle_api(
    request: Request,
    wsfunction: str = Query(""),
    wstoken: str = Query(""),
):
    token = wstoken

    if wsfunction == "core_user_create_users":
        body = await request.json() if request.method == "POST" else {}
        return _resp(_moodle.create_users(body.get("users", []), token))

    if wsfunction == "core_enrol_enrol_users":
        body = await request.json() if request.method == "POST" else {}
        return _resp(_moodle.enrol_users(body.get("enrolments", []), token))

    if wsfunction == "core_user_get_users_by_field":
        field = request.query_params.get("field", "username")
        values = request.query_params.getlist("values[]")
        return _resp(_moodle.get_users_by_field(field, values, token))

    if wsfunction == "core_enrol_get_enrolled_users":
        course_id = int(request.query_params.get("courseid", 0))
        return _resp(_moodle.get_enrolled_users(token=token, course_id=course_id))

    return JSONResponse(
        content={
            "exception": "moodle_exception",
            "errorcode": "unknownfunction",
            "message": f"Unknown wsfunction: {wsfunction}",
        },
        status_code=400,
    )


# ---------------------------------------------------------------------------
# SIAL  —  /api/aspirantes
# ---------------------------------------------------------------------------


@app.get("/sial/api/aspirantes")
def sial_list(
    estado: str | None = Query(None),
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=200),
    authorization: str | None = Header(None),
):
    r = _sial.list_aspirantes(token=_bearer(authorization), estado=estado)
    if r.status_code != 200:
        return _resp(r)
    data = r.json()
    results = data["results"]
    total = data["count"]
    start = (page - 1) * page_size
    end = start + page_size
    return JSONResponse(
        content={
            "count": total,
            "page": page,
            "page_size": page_size,
            "num_pages": max(1, -(-total // page_size)),
            "results": results[start:end],
        },
        status_code=200,
    )


@app.post("/sial/api/aspirantes", status_code=201)
async def sial_create(
    request: Request,
    authorization: str | None = Header(None),
):
    body = await request.json()
    return _resp(_sial.create_aspirante(token=_bearer(authorization), data=body))


@app.get("/sial/api/aspirantes/{dni}")
def sial_get(
    dni: str,
    authorization: str | None = Header(None),
):
    return _resp(_sial.get_aspirante(token=_bearer(authorization), dni=dni))


@app.put("/sial/api/aspirantes/{dni}")
async def sial_update(
    dni: str,
    request: Request,
    authorization: str | None = Header(None),
):
    body = await request.json()
    return _resp(_sial.update_aspirante(token=_bearer(authorization), dni=dni, data=body))


# ---------------------------------------------------------------------------
# Admin
# ---------------------------------------------------------------------------


@app.post("/admin/reset")
def admin_reset():
    reset_storage()
    seed_sial_with_fixtures()
    return {"status": "reset", "message": "All mock stores cleared and re-seeded"}


if __name__ == "__main__":
    import uvicorn

    uvicorn.run("mocks.server:app", host="0.0.0.0", port=8001, reload=True)
