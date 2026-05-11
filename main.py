from fastapi import FastAPI
from fastapi.responses import JSONResponse
import requests

app = FastAPI()

@app.post("/createAbsence")
async def create_absence(payload: dict):

    oracle_response = requests.post(
        "https://iacbbn-test.fa.ocs.oraclecloud.com//hcmRestApi/resources/11.13.18.05/absences",
        json=payload,
        auth=("abuelfateh@dtcommittee.com", "Dtc@2026$")
    )

    print("STATUS:", oracle_response.status_code)
    print("HEADERS:", oracle_response.headers)
    print("TEXT:", oracle_response.text)

    # ── Guard: parse JSON only if the body is non-empty ──────────────────────
    try:
        data = oracle_response.json() if oracle_response.text.strip() else {}
    except requests.exceptions.JSONDecodeError:
        # Oracle returned something that isn't valid JSON
        return JSONResponse(
            status_code=200,
            content={
                "success": False,
                "message": f"Oracle returned a non-JSON response (HTTP {oracle_response.status_code})",
                "details": oracle_response.text
            }
        )
    # ─────────────────────────────────────────────────────────────────────────

    if oracle_response.status_code >= 400:
        # Safely extract the error title if it exists
        error_details = data.get("o:errorDetails", [{}])
        message = error_details[0].get("title", "Unknown error") if error_details else "Unknown error"

        return JSONResponse(
            status_code=200,
            content={
                "success": False,
                "message": message,
                "details": data
            }
        )

    # 204 No Content → success but no body
    if oracle_response.status_code == 204:
        return {"success": True, "data": {}}

    return {"success": True, "data": data}