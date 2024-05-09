from http.client import NOT_FOUND
from fastapi import FastAPI, Request
from fastapi.responses import HTMLResponse, RedirectResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
import google.oauth2.id_token
from google.auth.transport import requests
from google.cloud import firestore
import starlette.status as status
from google.auth.exceptions import RefreshError
from controllers.search import searchEvPost


from firebase.helpers import getEvs, validateFirebaseToken
from controllers.login import login
from controllers.ev import addEvFormView, addEvPost, compareEv, deleteEv, updateEv, viewEditEv

# here i call the app i shall use.
app = FastAPI()
firestore_db = firestore.Client()
firebase_request_adapter = requests.Request()

# this where i set the static and templates folders
app.mount("/static", StaticFiles(directory="static"), name="static")
templates = Jinja2Templates(directory="templates")

def getUser(user_token):
    user = firestore_db.collection("users").document(user_token['user_id'])
    if not user.get().exists:
        user_data = {"name": "No name", "age": 0}

        user.set(user_data)
    return user

def checkAndReturnUser(id_token):
    user_token = validateFirebaseToken(id_token=id_token, firebase_request_adapter=firebase_request_adapter)
    if not user_token:
        return None

    return getUser(user_token)

# def addEvBatch():

# this page will hold all the EV cars and the search functionality start point
@app.get("/", response_class=HTMLResponse)
async def root(request: Request):
    try:
        id_token = request.cookies.get("token")
        user_token = validateFirebaseToken(id_token=id_token, firebase_request_adapter=firebase_request_adapter)
        isAuthorized = user_token is not None

        evs = getEvs()

        return templates.TemplateResponse(request=request, name="index.html", context={"isAuthorized": isAuthorized, "request": request, "evs": evs})
    except Exception as e:
        return HTMLResponse(str(e), status_code=500)

@app.get("/login", response_class=HTMLResponse)
async def handleLoginRoute(request: Request):
    return await login(request=request, templates=templates)

@app.get("/add-ev", response_class=HTMLResponse)
async def addEv(request: Request):
    return await addEvFormView(request=request, templates=templates)

@app.post("/add-ev", response_class=RedirectResponse)
async def handleAddEvRoute(request: Request):
    return await addEvPost(request=request)

@app.post("/update-ev", response_class=RedirectResponse)
async def handleUpdateEvRoute(request: Request):
    return await updateEv(request=request)

@app.post("/delete-ev", response_class=RedirectResponse)
async def handleDeleteEvRoute(request: Request):
    return await deleteEv(request=request)

@app.get("/search-ev", response_class=HTMLResponse)
async def handleSearch(request: Request):
    return await searchEvPost(request=request, templates=templates)

@app.get("/compare-ev", response_class=HTMLResponse)
async def handleCompareEv(request: Request):
    return await compareEv(request=request, templates=templates)

@app.post("/compare-ev", response_class=RedirectResponse)
async def compareEvPost(request: Request):
    try:
        id_token = request.cookies.get("token")
        user_token = validateFirebaseToken(id_token=id_token, firebase_request_adapter=firebase_request_adapter)
        isAuthorized = user_token

        if not isAuthorized:
            return RedirectResponse("/")

        return RedirectResponse("/compare-ev",)
    except Exception as e:
        return HTMLResponse(str(e), status_code=500)

@app.get("/ev-info/{ev}", response_class=HTMLResponse)
async def evInfo(request: Request, ev: str):
    return await viewEditEv(ev=ev, request=request, templates=templates)

@app.post("/submit-review/{ev}", response_class=RedirectResponse)
async def submitReview(request: Request, ev: str):
    try:
         
         return RedirectResponse("/ev-info/{ev}")  # Redirect back to EV info page
    except Exception as e:
        return HTMLResponse(str(e), status_code=500)
