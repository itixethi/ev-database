from http.client import NOT_FOUND
from fastapi.responses import HTMLResponse, JSONResponse
import google.oauth2.id_token
from google.auth.transport import requests
from google.cloud import firestore
import starlette.status as status
from google.auth.exceptions import RefreshError
import re

firestore_db = firestore.Client()

def validateFirebaseToken(id_token, firebase_request_adapter):
    if not id_token:
        return None

    user_token = None

    try:
        user_token = google.oauth2.id_token.verify_firebase_token(id_token, firebase_request_adapter)
    except Exception as e:
        user_token = None

    return user_token

def normalize_name_compact(name: str) -> str:
    return re.sub(r"[a-z0-9]", "", (name or "").strip().lower())

def addEvHelper(name, manufacturer, year, battery_size, wltp_range, cost, power):
    clean_name = name.strip()

    Ev = {
        "Name": clean_name,
        "name_lower": clean_name.lower(),
        "name_compact": normalize_name_compact(clean_name),
        "Manufacturer": manufacturer.strip(),
        "Year": year,
        "BatterySize": battery_size,
        "WLTPRange": wltp_range,
        "Cost": cost,
        "Power": power
    }
    try:
        # Check if a record with the same name already exists
        evs = firestore_db.collection("ev").where("Name", "==", clean_name).get()
        if len(evs) > 0:
            return HTMLResponse(f"Already have an EV with name: {clean_name}", status_code=500)
        firestore_db.collection("ev").document(clean_name).set(Ev)
        return True
    except RefreshError as e:
        return HTMLResponse(str(e), status_code=503)

    return Ev

def getEvById(id: str):
    try:
        ev_doc = firestore_db.collection('ev').document(id).get()  # Get the document with the given id

        if not ev_doc.exists:
            # If no document is found, you might want to redirect or just return a simple message or empty dict
            return {"message": "EV not found"}  # Adjust based on your needs
        else:
            # Return the document data with id
            return {"id": id, **ev_doc.to_dict()} 
    except NOT_FOUND as e:
        # Handle not found error specifically if you wish
        return JSONResponse(content={"error": str(e)}, status_code=404)
    except Exception as e:
        # For general exceptions, adjust the response as needed
        return JSONResponse(content={"error": str(e)}, status_code=503)

def getEvs(count=10, page=1):
    try:
        evs = firestore_db.collection('ev').order_by('Name').offset((page - 1) * count).limit(count)
        evs_data = [{**doc.to_dict(), "id": doc.id} for doc in evs.stream()]
        return evs_data
    except RefreshError as e:
        return HTMLResponse(str(e), status_code=503)
    return None

def normalize_name_compact(name: str) -> str:
    return re.sub(r"[^a-z0-9]", "", name.strip().lower())