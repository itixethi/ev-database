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

def validateFirebaseToken(id_token):
    if not id_token:
        return None

    user_token = None

    try:
        user_token = google.oauth2.id_token.verify_firebase_token(id_token, firebase_request_adapter)
    except Exception as e:
        user_token = None

    return user_token

def checkAndReturnUser(id_token):
    user_token = validateFirebaseToken(id_token=id_token)
    if not user_token:
        return None

    return getUser(user_token)

def addEvHelper(name, manufacturer, year, battery_size, wltp_range, cost, power):
    Ev = {
        "Name": name,
        "Manufacturer": manufacturer,
        "Year": year,
        "BatterySize": battery_size,
        "WLTPRange": wltp_range,
        "Cost": cost,
        "Power": power
    }
    try:
        firestore_db.collection("ev").add(Ev)
    except RefreshError as e:
        return HTMLResponse(str(e), status_code=503)

    return Ev

def getEvs(count=10, page=1):
    try:
        evs = firestore_db.collection('ev').order_by('Name').offset((page - 1) * count).limit(count)
        evs_data = [doc.to_dict() for doc in evs.stream()]
        return evs_data
    except RefreshError as e:
        return HTMLResponse(str(e), status_code=503)

    return None

def getEvByName(name):
    try:
        ev_query = firestore_db.collection('ev').where('Name', '==', name)
        ev_docs = ev_query.stream()  # Use stream() to get a generator of document snapshots

        ev_data_list = [doc.to_dict() for doc in ev_docs]  # Convert each doc to dict

        if not ev_data_list:
            # If no documents are found, you might want to redirect or just return a simple message or empty dict
            return {"message": "EV not found"}  # Adjust based on your needs
        else:
            # Assuming name is unique, return the first matched document
            return ev_data_list[0]
    except NOT_FOUND as e:
        # Handle not found error specifically if you wish
        return JSONResponse(content={"error": str(e)}, status_code=404)
    except Exception as e:
        # For general exceptions, adjust the response as needed
        return JSONResponse(content={"error": str(e)}, status_code=503)

# def addEvBatch():

# this page will hold all the EV cars and the search functionality start point
@app.get("/", response_class=HTMLResponse)
async def root(request: Request):
    try:
        id_token = request.cookies.get("token")
        user_token = validateFirebaseToken(id_token=id_token)
        isAuthorized = user_token is not None

        evs = getEvs()

        return templates.TemplateResponse(request=request, name="index.html", context={"isAuthorized": isAuthorized, "request": request, "evs": evs})
    except Exception as e:
        return HTMLResponse(str(e), status_code=500)

@app.get("/login", response_class=HTMLResponse)
async def login(request: Request):
    try:
        id_token = request.cookies.get("token")
        user_token = validateFirebaseToken(id_token=id_token)
        isAuthorized = user_token is not None

        return templates.TemplateResponse(request=request, name="login.html", context={"isAuthorized": isAuthorized, "request": request})
    except Exception as e:
        return HTMLResponse(str(e), status_code=500)

@app.get("/add-ev", response_class=HTMLResponse)
async def addEv(request: Request):
    try:
        id_token = request.cookies.get("token")
        user_token = validateFirebaseToken(id_token)
        isAuthorized = user_token

        if not isAuthorized:
            return RedirectResponse("/login")

        return templates.TemplateResponse(request=request, name="addEv.html", context={"request": request, "isAuthorized": isAuthorized }) 
    except Exception as e:
        return HTMLResponse(str(e), status_code=500)

@app.post("/add-ev", response_class=RedirectResponse)
async def addEvPost(request: Request):
    try:
        id_token = request.cookies.get("token")
        user_token = validateFirebaseToken(id_token)
        isAuthorized = user_token

        if not isAuthorized:
            return RedirectResponse("/")

        form = await request.form()
        addEvHelper(name=form["name"], manufacturer=form["manufacturer"], year=form["year"], battery_size=form["battery_size"], wltp_range=form["wltp_range"], cost=form["cost"], power=form["power"])
        return RedirectResponse("/", status_code=status.HTTP_302_FOUND)
    except Exception as e:
        return HTMLResponse(str(e), status_code=500)

@app.post("/delete-ev", response_class=RedirectResponse)
async def deleteEv(request: Request):
    try:
        id_token = request.cookies.get("token")
        user_token = validateFirebaseToken(id_token)
        isAuthorized = user_token

        if not isAuthorized:
            return RedirectResponse("/")

        form = await request.form()
        print(form)
        ev_name = form.get("ev_name")
        ev_ref = firestore_db.collection("ev").where("name", "==", ev_name).stream()
        for ev_doc in ev_ref:
            ev_doc.reference.delete()

        return RedirectResponse("/", status_code=status.HTTP_302_FOUND)
    except Exception as e:
         return HTMLResponse(str(e), status_code=500)

@app.get("/search-ev", response_class=HTMLResponse)
async def searchEv(request: Request):
    try:
        id_token = request.cookies.get("token")
        user_token = validateFirebaseToken(id_token)
        isAuthorized = user_token

        if not isAuthorized:
            return RedirectResponse("/")

        Ev = addEvHelper()
        return templates.TemplateResponse("searchEv.html", {"request": request, "ev": ev })
    except Exception as e:
        return HTMLResponse(str(e), status_code=500)

@app.post("/search-ev", response_class=RedirectResponse)
async def searchEvPost(request: Request):
    try:
        id_token = request.cookies.get("token")
        user_token = validateFirebaseToken(id_token)
        isAuthorized = user_token

        if not isAuthorized:
            return RedirectResponse("/")

        Ev = addEvHelper()
        return RedirectResponse("/searchev",)
    except Exception as e:
        return HTMLResponse(str(e), status_code=500)

@app.get("/compare-ev", response_class=HTMLResponse)
async def compareEv(request: Request):
    try:

        ev = addEvHelper()

        return templates.TemplateResponse("compareEv.html", {"request": request, "evs": ev })
    except Exception as e:
        return HTMLResponse(str(e), status_code=500)

@app.post("/compare-ev", response_class=RedirectResponse)
async def compareEvPost(request: Request):
    try:
        id_token = request.cookies.get("token")
        user_token = validateFirebaseToken(id_token)
        isAuthorized = user_token

        if not isAuthorized:
            return RedirectResponse("/")

        return RedirectResponse("/compare-ev",)
    except Exception as e:
        return HTMLResponse(str(e), status_code=500)

@app.get("/ev-info/{ev}", response_class=HTMLResponse)
async def evInfo(request: Request, ev: str):
    try:
        id_token = request.cookies.get("token")
        user_token = validateFirebaseToken(id_token)
        isAuthorized = user_token

        ev = getEvByName(ev)
        return templates.TemplateResponse(request=request, name="evInfo.html", context={"request": request, "isAuthorized": isAuthorized, "ev": ev, "view": True, "reviews": [] }) 
    except Exception as e:
        return HTMLResponse(str(e), status_code=500)

# @app.post("/update-ev/{ev}", response_class=HTMLResponse)
# async def updateEvInfo(request: Request, ev: str):

@app.post("/submit-review/{ev}", response_class=RedirectResponse)
async def submitReview(request: Request, ev: str):
    try:
         ev = addEvHelper()
         return RedirectResponse("/ev-info/{ev}")  # Redirect back to EV info page
    except Exception as e:
        return HTMLResponse(str(e), status_code=500)
