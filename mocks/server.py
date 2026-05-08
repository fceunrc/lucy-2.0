"""Flask mock server exposing Teams, Moodle and SIAL on localhost:8001."""

from flask import Flask, jsonify, request

from mocks.fixtures import reset_storage, seed_sial
from mocks.moodle_mock import MoodleMock
from mocks.sial_mock import SialMock
from mocks.teams_mock import TeamsMock

app = Flask(__name__)
_teams = TeamsMock()
_moodle = MoodleMock()
_sial = SialMock()


def _resp(r):
    data = r.json()
    return jsonify(data if data is not None else {}), r.status_code


# ---------------------------------------------------------------------------
# Health
# ---------------------------------------------------------------------------


@app.get("/health")
def health():
    return jsonify({"status": "ok", "services": ["teams", "moodle", "sial"]}), 200


# ---------------------------------------------------------------------------
# Teams  —  Microsoft Graph API subset
# ---------------------------------------------------------------------------


@app.post("/teams/v1.0/users")
def teams_create_user():
    body = request.get_json(force=True, silent=True) or {}
    return _resp(
        _teams.create_user(
            user_principal_name=body.get("userPrincipalName", ""),
            display_name=body.get("displayName", ""),
            mail_nickname=body.get("mailNickname", ""),
            password_profile=body.get("passwordProfile", {}),
        )
    )


@app.get("/teams/v1.0/users/<user_id>")
def teams_get_user(user_id):
    return _resp(_teams.get_user(user_id))


@app.patch("/teams/v1.0/users/<user_id>")
def teams_update_user(user_id):
    body = request.get_json(force=True, silent=True) or {}
    return _resp(_teams.update_user(user_id, **body))


@app.post("/teams/v1.0/users/<user_id>/assignLicense")
def teams_assign_license(user_id):
    body = request.get_json(force=True, silent=True) or {}
    add = body.get("addLicenses", [{}])
    first = add[0] if add else {}
    return _resp(
        _teams.assign_license(
            user_id=user_id,
            sku_id=first.get("skuId", ""),
            disabled_plans=first.get("disabledPlans"),
        )
    )


# ---------------------------------------------------------------------------
# Moodle  —  webservice/rest/server.php
# ---------------------------------------------------------------------------


@app.route("/moodle/webservice/rest/server.php", methods=["GET", "POST"])
def moodle_api():
    wsfunction = request.args.get("wsfunction", "")
    token = request.args.get("wstoken") or request.form.get("wstoken", "")

    if wsfunction == "core_user_create_users":
        body = request.get_json(force=True, silent=True) or {}
        return _resp(_moodle.create_users(body.get("users", []), token))

    if wsfunction == "core_enrol_enrol_users":
        body = request.get_json(force=True, silent=True) or {}
        return _resp(_moodle.enrol_users(body.get("enrolments", []), token))

    if wsfunction == "core_user_get_users_by_field":
        field = request.args.get("field", "username")
        values = request.args.getlist("values[]")
        return _resp(_moodle.get_users_by_field(field, values, token))

    return (
        jsonify(
            {
                "exception": "moodle_exception",
                "errorcode": "unknownfunction",
                "message": f"Unknown wsfunction: {wsfunction}",
            }
        ),
        400,
    )


# ---------------------------------------------------------------------------
# SIAL  —  /api/aspirantes
# ---------------------------------------------------------------------------


@app.get("/sial/api/aspirantes")
def sial_list():
    return _resp(_sial.list_aspirantes(estado=request.args.get("estado")))


@app.post("/sial/api/aspirantes")
def sial_create():
    return _resp(_sial.create_aspirante(request.get_json(force=True, silent=True) or {}))


@app.get("/sial/api/aspirantes/<dni>")
def sial_get(dni):
    return _resp(_sial.get_aspirante(dni))


@app.put("/sial/api/aspirantes/<dni>")
def sial_update(dni):
    return _resp(_sial.update_aspirante(dni, request.get_json(force=True, silent=True) or {}))


# ---------------------------------------------------------------------------
# Admin
# ---------------------------------------------------------------------------


@app.post("/admin/reset")
def admin_reset():
    reset_storage()
    seed_sial()
    return jsonify({"status": "reset", "message": "All mock stores cleared and re-seeded"}), 200


if __name__ == "__main__":
    seed_sial()
    app.run(host="0.0.0.0", port=8001, debug=True)
