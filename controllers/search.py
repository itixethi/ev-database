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
        # auth (bool)
        id_token = request.cookies.get("token")
        user_token = validateFirebaseToken(id_token=id_token, firebase_request_adapter=firebase_request_adapter)
        isAuthorized = user_token is not None

        # params
        search_by = request.query_params.get("by")
        search = request.query_params.get("search")
        min_value = request.query_params.get("min")
        max_value = request.query_params.get("max")

        ev_col = firestore_db.collection("ev")

        # If nothing meaningful supplied - return all EVs
        no_search_by = not search_by
        blank_name_search = (search_by == "Name") and (search is None or search.strip() == "")
        blank_range_search = (search_by and search_by != "Name") and (min_value is None or min_value == "" or max_value is None or max_value == "")

        if no_search_by or blank_name_search or blank_range_search:
            evstream = ev_col.stream()

        elif search_by == "Name":
            # case-insensitive prefix search using name_lower
            s = search.strip().lower()
            evstream = (
                ev_col
                .where("name_lower", ">=", s)
                .where("name_lower", "<=", s + "\uf8ff")
                .stream()
            )

        else:
            # numeric range query (cast to numbers so Firestore compares numerically)
            try:
                min_v = float(min_value)
                max_v = float(max_value)
            except (TypeError, ValueError):
                return HTMLResponse("Min and Max must be numeric.", status_code=400)

            evstream = (
                ev_col
                .where(search_by, ">=", min_v)
                .where(search_by, "<=", max_v)
                .stream()
            )

        evs = [{**doc.to_dict(), "id": doc.id} for doc in evstream]

        return templates.TemplateResponse(request=request,name="searchEv.html", context={"request": request, "isAuthorized": isAuthorized, "evs": evs, "search": search},)
    except Exception as e:
        return HTMLResponse(str(e), status_code=500)
