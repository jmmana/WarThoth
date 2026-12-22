"""Routes that open and close a session."""

from fastapi import FastAPI, Request, Response

from .api_error import ApiError
from .parse_json_body import parse_json_body
from .session_keeper import SessionKeeper


def add_session_routes(app: FastAPI, sessions: SessionKeeper) -> None:
    """Add POST and DELETE /v1/session."""

    @app.post("/v1/session")
    async def create_session(request: Request) -> Response:
        """Exchange the start code for the session cookie."""
        code = parse_json_body(await request.body()).get("code")
        session = sessions.open_session(code) if isinstance(code, str) else None
        if session is None:
            raise ApiError(401, "invalid_code", "El código no es válido o ya se usó.")
        response = Response(status_code=204)
        response.set_cookie("warthoth_session", session, httponly=True, samesite="strict")
        return response

    @app.delete("/v1/session")
    async def delete_session(request: Request) -> Response:
        """Close the session of the cookie."""
        sessions.close_session(request.cookies.get("warthoth_session", ""))
        response = Response(status_code=204)
        response.delete_cookie("warthoth_session", httponly=True, samesite="strict")
        return response
