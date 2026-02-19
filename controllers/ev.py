# Importing necessary modules
from fastapi import Request
from fastapi.responses import HTMLResponse, JSONResponse, RedirectResponse
from fastapi.templating import Jinja2Templates
import starlette.status as status
from google.cloud import firestore
from google.auth.transport import requests

# Importing helper functions from firebase
from firebase.helpers import addEvHelper, getEvById, getEvs, validateFirebaseToken

# Initializing Firestore client and Firebase request adapter
firestore_db = firestore.Client()
firebase_request_adapter = requests.Request()

# Function to view or edit an EV
async def viewEditEv(ev: str, request: Request, templates: Jinja2Templates):
    try:
        # Getting the token from the request cookies
        id_token = request.cookies.get("token")
        # Validating the token
        user_token = validateFirebaseToken(id_token=id_token, firebase_request_adapter=firebase_request_adapter)
        isAuthorized = user_token is not None

        # If the user is not authorized, redirect to login
        if not isAuthorized:
            return RedirectResponse("/login")

        # Getting the EV data by name
        evData = getEvById(ev)

        # Checking if the request is for view or edit
        wants_edit = "edit" in request.query_params
        view = not (wants_edit and isAuthorized)

        if wants_edit and not isAuthorized:
            return RedirectResponse(f"/ev-info/{ev}", status_code=303)
        
        # Fetch reviews (newest first)
        reviews_ref = (firestore_db.collection("ev").document(ev).collection("reviews").order_by("createdAt", direction=firestore.Query.DESCENDING).limit(25))

        reviews =[]
        for doc in reviews_ref.stream():
            reviews.append({**doc.to_dict(), "id": doc.id})
        
        # Returning the template response with the necessary context
        return templates.TemplateResponse(request=request, name="evInfo.html", context={"request": request, "isAuthorized": isAuthorized, "ev": evData, "view": view, "reviews": reviews,})
    except Exception as e:
        # Handling any exceptions and returning a 500 status code
        return HTMLResponse(str(e), status_code=500)

# Function to view the form for adding an EV
async def addEvFormView(request: Request, templates: Jinja2Templates):
    try:
        # Getting the token from the request cookies
        id_token = request.cookies.get("token")
        # Validating the token
        user_token = validateFirebaseToken(id_token=id_token, firebase_request_adapter=firebase_request_adapter)
        isAuthorized = user_token is not None

        # If the user is not authorized, redirect to login
        if not isAuthorized:
            return RedirectResponse("/login", status_code=303)

        # Returning the template response with the necessary context
        return templates.TemplateResponse(request=request, name="addEv.html", context={"request": request, "isAuthorized": isAuthorized })
    except Exception as e:
        # Handling any exceptions and returning a 500 status code
        return HTMLResponse(str(e), status_code=500)

# Function to handle the post request for adding an EV
async def addEvPost(request: Request):
    try:
        # Getting the token from the request cookies
        id_token = request.cookies.get("token")
        # Validating the token
        user_token = validateFirebaseToken(id_token=id_token, firebase_request_adapter=firebase_request_adapter)
        isAuthorized = user_token is not None

        # If the user is not authorized, redirect to home
        if not isAuthorized:
            return RedirectResponse("/", status_code=303)

        # Getting the form data from the request
        form = await request.form()
        # Adding the EV using the helper function
        response = addEvHelper(
            name=form["name"].strip(), 
            manufacturer=form["manufacturer"].strip(), 
            year=int(form["year"]), 
            battery_size=float(form["battery_size"]), 
            wltp_range=float(form["wltp_range"]), 
            cost=float(form["cost"]), 
            power=float(form["power"].strip()))

        # Redirecting to home after successful addition
        if response is True:
            return RedirectResponse("/", status_code=status.HTTP_302_FOUND)
        else: 
            return response
    except Exception as e:
        # Handling any exceptions and returning a 500 status code
        return HTMLResponse(str(e), status_code=500)

# Function to delete an EV
async def deleteEv(request: Request):
    try:
        # Getting the token from the request cookies
        id_token = request.cookies.get("token")
        # Validating the token
        user_token = validateFirebaseToken(id_token=id_token, firebase_request_adapter=firebase_request_adapter)
        isAuthorized = user_token is not None

        # If the user is not authorized, redirect to home
        if not isAuthorized:
            return RedirectResponse("/", status_code=303)

        # Getting the EV name from the form data
        form = await request.form()
        id = form.get("ev_name").strip()

        # If the EV name is not provided, return a 400 status code
        if not id:
            return HTMLResponse("EV id is required", status_code=400)

        # Querying the Firestore for the EV with the provided name
        ev_ref = firestore_db.collection("ev").document(id)
        if ev_ref.get().exists:
            ev_ref.delete()
        else:
            return HTMLResponse(f"No EV found with id: {id}", status_code=404)

        # Redirecting to home after successful deletion
        return RedirectResponse("/", status_code=status.HTTP_302_FOUND)
    except Exception as e:
        # Handling any exceptions and returning a 500 status code
        return HTMLResponse(str(e), status_code=500)

# Function to update an EV
async def updateEv(request: Request):
    try:
        # Getting the token from the request cookies
        id_token = request.cookies.get("token")
        # Validating the token
        user_token = validateFirebaseToken(id_token=id_token, firebase_request_adapter=firebase_request_adapter)
        isAuthorized = user_token is not None

        # If the user is not authorized, redirect to home
        if not isAuthorized:
            return RedirectResponse("/", status_code=303)

        # Getting the form data from the request
        form = await request.form()
        id = form.get("id").strip()
        # Preparing the data for updating the EV
        data = {key: value.strip() for key, value in form.items() if key != "id"}
        Ev = {
            "Name": data['name'],
            "name_lower": data['name'].lower(),
            "Manufacturer": data['manufacturer'],
            "Year": int(data['year']),
            "BatterySize": float(data['battery_size']),
            "WLTPRange": float(data['wltp_range']),
            "Cost": float(data['cost']),
            "Power": float(data['power'])
        }

        # Updating the EV in Firestore
        ev_ref = firestore_db.collection("ev").document(id)
        ev_ref.update(Ev)
        
        # Redirecting to home after successful update
        return RedirectResponse("/", status_code=status.HTTP_302_FOUND)
    except Exception as e:
        # Handling any exceptions and returning a 500 status code
        return HTMLResponse(str(e), status_code=500)


# async def addEvFormView(request: Request, templates: Jinja2Templates):
#     try:
#         # Getting the token from the request cookies
#         id_token = request.cookies.get("token")
#         # Validating the token
#         user_token = validateFirebaseToken(id_token=id_token, firebase_request_adapter=firebase_request_adapter)
#         isAuthorized = user_token

#         # If the user is not authorized, redirect to login
#         if not isAuthorized:
#             return RedirectResponse("/login")

#         # Returning the template response with the necessary context
#         return templates.TemplateResponse(request=request, name="addEv.html", context={"request": request, "isAuthorized": isAuthorized })
#     except Exception as e:
#         # Handling any exceptions and returning a 500 status code
#         return HTMLResponse(str(e), status_code=500)

async def compareEv(request: Request, templates: Jinja2Templates):
    try:
        # Getting the token from the request cookies
        id_token = request.cookies.get("token")
        # Validating the token
        user_token = validateFirebaseToken(id_token=id_token, firebase_request_adapter=firebase_request_adapter)
        isAuthorized = user_token is not None

        evs = firestore_db.collection('ev')
        evs = [{"id": doc.id, "Name": doc.get(field_path="Name")} for doc in evs.stream()]

        # Get the select_one and select_two from the request query parameters
        select_one = request.query_params.get("select_one")
        select_two = request.query_params.get("select_two")

        # Initialize compare array
        compare = []

        # If select_one and select_two are provided, find the corresponding EVs
        if select_one and select_two:
            for ev in evs:
                if ev['id'] == select_one or ev['id'] == select_two:
                    evCompareData = firestore_db.collection('ev').document(ev['id']).get()
                    if evCompareData.exists:
                        evCompareData_dict = evCompareData.to_dict()

                        numeric_fields = ["Year", "BatterySize", "WLTPRange", "Cost", "Power"]
                        for key in numeric_fields:
                            if key in evCompareData_dict and evCompareData_dict[key] is not None:
                                evCompareData_dict[key] = float(evCompareData_dict[key])
                        evCompareData = {"id": ev['id'], **evCompareData_dict}
                        compare.append(evCompareData)
            # If one of the EVs is not found, return an error
            if len(compare) != 2:
                return HTMLResponse("One or both of the selected EVs were not found.", status_code=404)

        return templates.TemplateResponse(request=request, name="compareEv.html", context={"request": request, "isAuthorized": isAuthorized, "evs": evs, "compare": compare})
    except Exception as e:
        # Handling any exceptions and returning a 500 status code
        return HTMLResponse(str(e), status_code=500) 

async def getEvReviews(ev_id: str, limit: int = 50):
    reviews_ref = (firestore_db.collection("ev").document(ev_id).collection("reviews").order_by("createdAt", direction=firestore.Query.DESCENDING).limit(limit))
    return [{**doc.to_dict(), "id": doc.id} for doc in reviews_ref.stream()]

async def submitEvReview(request: Request, ev: str):
    try:
        id_token = request.cookies.get("token")
        user_token = validateFirebaseToken(id_token=id_token, firebase_request_adapter=firebase_request_adapter)
        isAuthorized = user_token is not None

        if not isAuthorized:
            return RedirectResponse("/login", status_code=303)
        
        # inputs 
        form = await request.form()
        rating_raw = (form.get("rating") or "").strip()
        text = (form.get("review") or "").strip()

        # validate rating
        try:
            rating = int(rating_raw)
        except ValueError:
            return HTMLResponse("Rating must be an integer from 0 to 10", status_code=400)
        
        if rating < 0 or rating > 10:
            return HTMLResponse("Review must be 1000 characters or less.", status_code=400)
        
        if text == "":
            return HTMLResponse("Review text cannot be empty.", status_code=400)
        
        if len(text) > 1000:
            return HTMLResponse("Review must be 1000 characters or less.", status_code=400)
        
        review_doc = {
            "rating": rating,
            "text": text,
            "createdAt": firestore.SERVER_TIMESTAMP,
            "userId": user_token.get("user_id"),
        }

        firestore_db.collection("ev").document(ev).collection("reviews").add(review_doc)

        return RedirectResponse(f"/ev-info/{ev}", status_code=303)
    
    except Exception as e:
        return HTMLResponse(str(e), status_code=500)
