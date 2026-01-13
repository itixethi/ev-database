from fastapi import Request
from fastapi.responses import HTMLResponse
from firebase.helpers import getEvs, validateFirebaseToken
from fastapi.templating import Jinja2Templates
from google.auth.transport import requests
from google.cloud import firestore

firebase_request_adapter = requests.Request()
firestore_db = firestore.Client()

# this page will hold all the EV cars and the search functionality start point
async def home(request: Request, templates: Jinja2Templates):
    try:
        id_token = request.cookies.get("token")
        user_token = validateFirebaseToken(id_token=id_token, firebase_request_adapter=firebase_request_adapter)
        isAuthorized = user_token is not None
        
        evs = getEvs()
        
        return templates.TemplateResponse(request=request, name="index.html", context={"request": request, "isAuthorized": isAuthorized, "evs": evs})
    except Exception as e:
        return HTMLResponse(str(e), status_code=500)