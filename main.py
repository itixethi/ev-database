from fastapi import FastAPI, Request
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
import google.oauth2.id_token
from google.auth.transport import requests
from google.cloud import firestore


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

# def addEv(name, manufacturer, year, battery_size, wltp_range, cost, power)):
    # user = firestore_db.collection("user").document(user_token["user_id"])
    # if not user.get().exists:
        # Ev_data = {
        # "Name": name,
        # "Manufacturer": manufacturer,
        # "Year": year,
        # "BatterySize": battery_size,
        # "WLTPRange": wltp_range,
        # "cost": cost,
        # "power": power
    #}
   

# this page will hold all the EV cars and the search functionality start point
@app.get("/", response_class=HTMLResponse)
async def root(request: Request):
    try:
        id_token = request.cookies.get("token")
        user_token = validateFirebaseToken(id_token=id_token)
        isAuthorized = user_token is not None

        # if user_token is None:
        #     return templates.TemplateResponse("unauthorized.html", {"request": request})

        return templates.TemplateResponse(request=request, name="index.html", context={"isAuthorized": isAuthorized, "request": request})
    except Exception as e:
        return HTMLResponse(str(e), status_code=500)

@app.get("/login", response_class=HTMLResponse)
async def login(request: Request):
    try:
        id_token = request.cookies.get("token")
        user_token = validateFirebaseToken(id_token=id_token)
        isAuthorized = user_token is not None

        if isAuthorized:
            return RedirectResponse("/")

        return templates.TemplateResponse(request=request, name="login.html", context={"isAuthorized": isAuthorized, "request": request})
    except Exception as e:
        return HTMLResponse(str(e), status_code=500)

#@app.get("/update-user", response_class=HTMLResponse)
# async def updateForm(request: Request):

    # id_token = request.cookies.get("token")

    # user_token = validateFirebaseToken(id_token)
    # if not user_token:
    #     return RedirectResponse("/")

    # user = getUser(user_token)

