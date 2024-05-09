# Importing necessary modules
from fastapi import Request
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.templating import Jinja2Templates
import starlette.status as status
from google.cloud import firestore
from google.auth.transport import requests

# Importing helper functions from firebase
from firebase.helpers import addEvHelper, getEvById, validateFirebaseToken

# Initializing Firestore client and Firebase request adapter
firestore_db = firestore.Client()
firebase_request_adapter = requests.Request()

async def searchEvPost(request: Request, templates: Jinja2Templates):
    try:
        id_token = request.cookies.get("token")
        user_token = validateFirebaseToken(id_token=id_token, firebase_request_adapter=firebase_request_adapter)
        isAuthorized = user_token

        search_by = request.query_params.get('by', None)
        search = request.query_params.get('search', None)
        min_value = request.query_params.get('min', None)
        max_value = request.query_params.get('max', None)

        if search_by == 'Name':
            evstream = firestore_db.collection('ev').where('Name', '==', search).stream()
        else:
            evstream = firestore_db.collection('ev').where(search_by, '>=', min_value).where(search_by, '<=', max_value).stream()

        evs = [{**doc.to_dict(), "id": doc.id} for doc in evstream]
        
        return templates.TemplateResponse(request=request, name="searchEv.html", context={"request": request, "isAuthorized": isAuthorized, "evs": evs, "search": search })
    except Exception as e:
        return HTMLResponse(str(e), status_code=500)
