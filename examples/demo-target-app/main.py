"""FixPilot AI — Demonstration Target Application (Hackers Unity Portal Mock).

Intentionally contains controlled, non-security-sensitive bugs for testing:
- Scenario A: Outdated URL (/old-dashboard) returns 404 while /dashboard returns 200.
- Scenario B: POST /api/projects/submit raises 500 when optional `project` field is omitted.
- Scenario C: GET /submit-button-bug returns HTTP 200 with a broken button handler (frontend bug).
- Scenario D: GET /api/protected returns 401 when auth header is missing/invalid.
"""
from typing import Any, Dict, Optional
from fastapi import Body, FastAPI, Header, HTTPException
from fastapi.responses import HTMLResponse, JSONResponse

app = FastAPI(title="Hackers Unity Demo Target App", version="0.1.0")


@app.get("/health")
def health():
    return {"status": "healthy", "service": "demo-target-app"}


@app.get("/dashboard", response_class=HTMLResponse)
def dashboard():
    return "<h1>Hackers Unity Dashboard</h1><p>Welcome! Use /api/projects/submit to submit your project.</p>"


# Scenario B: Controlled backend 500 bug when `project` object is missing
@app.post("/api/projects/submit")
def submit_project(payload: Dict[str, Any] = Body(default={})):
    try:
        # Intentional bug: unguarded access to nested `project.id`
        project_id = payload["project"]["id"]
    except KeyError:
        return JSONResponse(status_code=500, content={"error": "Internal server error: project object missing"})
    return {"submitted": True, "project_id": project_id}


# Scenario C: HTTP 200 response with broken frontend button
@app.get("/submit-button-bug", response_class=HTMLResponse)
def submit_button_bug():
    return """<!DOCTYPE html>
<html><body>
  <h1>Submit Project</h1>
  <button id="submit-btn" onclick="throw new Error('Submit handler not wired')">Submit</button>
</body></html>"""


# Scenario D: Auth endpoint returning 401
@app.get("/api/protected")
def protected_route(authorization: Optional[str] = Header(default=None)):
    if not authorization or not authorization.startswith("Bearer demo-valid-token"):
        raise HTTPException(status_code=401, detail="Unauthorized: invalid or missing token")
    return {"authenticated": True, "user": "demo-user"}
