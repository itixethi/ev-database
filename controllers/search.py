# Importing necessary modules
from fastapi import Request
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.templating import Jinja2Templates
import starlette.status as status
from google.cloud import firestore
from google.auth.transport import requests
import re
from google.cloud.firestore_v1.base_query import FieldFilter

# Importing helper functions from firebase
from firebase.helpers import addEvHelper, getEvById, validateFirebaseToken

# Initializing Firestore client and Firebase request adapter
firestore_db = firestore.Client()
firebase_request_adapter = requests.Request()

def normalize_name_compact(name: str) -> str:
    return re.sub(r"[^a-z0-9]", "", name.strip().lower())

async def searchEvPost(request: Request, templates: Jinja2Templates):
    try:
        # auth bool
        id_token = request.cookies.get("token")
        user_token = validateFirebaseToken(
            id_token=id_token,
            firebase_request_adapter=firebase_request_adapter
        )
        isAuthorized = user_token is not None

        # params
        search_by = request.query_params.get("by")
        search = request.query_params.get("search")
        min_value = request.query_params.get("min")
        max_value = request.query_params.get("max")

        # clean display string for UI (no tacky spacing)
        search_display = (search or "").strip()

        ev_col = firestore_db.collection("ev")

        # Requirement blank input returns all EVs
        no_search_by = not search_by
        blank_name_search = (search_by == "Name") and (search is None or search.strip() == "")
        blank_range_search = (search_by and search_by != "Name") and (
            min_value is None or min_value == "" or max_value is None or max_value == ""
        )

        if no_search_by or blank_name_search or blank_range_search:
            evstream = ev_col.stream()

        elif search_by == "Name":
            raw = search_display 

            # Normalize both ways
            s_lower = raw.lower()
            s_compact = normalize_name_compact(raw)

            # Try compact search first (handles spacing or no spacing)
            compact_stream = (
                ev_col
                .where(filter=FieldFilter("name_compact", ">=", s_compact))
                .where(filter=FieldFilter("name_compact", "<=", s_compact + "\uf8ff"))
                .stream()
            )

            compact_results = list(compact_stream)

            # Fallback to name_lower search if compact has no results
            if not compact_results:
                evstream = (
                    ev_col
                    .where(filter=FieldFilter("name_lower", ">=", s_lower))
                    .where(filter=FieldFilter("name_lower", "<=", s_lower + "\uf8ff"))
                    .stream()
                )
            else:
                # we already pulled results, so use them directly
                evstream = compact_results

        else:
            # numeric range query (cast to numbers so Firestore compares numerically)
            try:
                min_v = float(min_value)
                max_v = float(max_value)
            except (TypeError, ValueError):
                return HTMLResponse("Min and Max must be numeric.", status_code=400)

            evstream = (
                ev_col
                .where(filter=FieldFilter(search_by, ">=", min_v))
                .where(filter=FieldFilter(search_by, "<=", max_v))
                .stream()
            )

        # convert firestore docs to dicts for templates
        evs = [{**doc.to_dict(), "id": doc.id} for doc in evstream]

        return templates.TemplateResponse(
            request=request,
            name="searchEv.html",
            context={
                "request": request,
                "isAuthorized": isAuthorized,
                "evs": evs,
                "search_display": search_display,
                "search_by": search_by,
            },
        )

    except Exception as e:
        return HTMLResponse(str(e), status_code=500)
