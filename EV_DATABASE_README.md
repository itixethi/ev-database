# EV Database --- FastAPI + Firebase Web Application

## Overview

EV Database is a full‑stack backend driven web application designed to
manage, explore, and compare electric vehicles through a clean,
interactive web interface.
The system combines FastAPI, Firebase Firestore, and server rendered
templates to deliver secure authentication, structured data management,
and analytical comparison features.

The project demonstrates backend architecture design, authentication
integration, modular controller patterns, and real-world CRUD workflows
using modern Python web technologies.

------------------------------------------------------------------------

## Core Objectives

-   Build a scalable backend web application using FastAPI
-   Implement secure authentication using Firebase ID Tokens
-   Provide structured CRUD operations for EV records
-   Enable intelligent search and comparison features
-   Support both guest and authenticated user roles
-   Maintain clean modular architecture suitable for production growth

------------------------------------------------------------------------

## Tech Stack

  Layer               Technology
  ------------------- -----------------------------------
  Backend Framework   FastAPI
  Database            Firebase Firestore (NoSQL)
  Authentication      Firebase Authentication
  Template Engine     Jinja2
  Language            Python 3.12
  Frontend            HTML5, Bootstrap, CSS, JavaScript
  Server              Uvicorn ASGI
  Version Control     Git & GitHub

------------------------------------------------------------------------

## Key Features

### Authentication

-   Firebase ID token verification
-   Secure login/logout flow
-   Role-based interaction:
    -   Guests: browse and compare EVs
    -   Users: add, update, delete, and review EVs

### Electric Vehicle Management

-   Add new EV entries
-   Update vehicle specifications
-   Delete vehicles (authorized users only)
-   Structured Firestore document storage

### Search System

-   Case-insensitive search
-   Space-insensitive matching (e.g. `CyberTruck` - `Cyber Truck`)
-   Numeric range filtering:
    -   Power
    -   Cost
    -   Range
    -   Battery Size
    -   Year

### Comparison Engine

-   Compare two EVs side by side
-   Automatic metric highlighting:
    -   Higher values shown in green
    -   Lower values shown in red
-   Review aware comparison using average ratings

### Review System

-   Authenticated users can submit reviews
-   Ratings from 0 - 10
-   Timestamped submissions
-   Average rating calculation
-   Reviews visible to all visitors

------------------------------------------------------------------------

## Project Structure

    EV-DATABASE/
    ├── main.py                     # FastAPI application entry point
    ├── controllers/
    │   ├── home.py                 # Homepage controller
    │   ├── ev.py                   # EV CRUD + review logic
    │   ├── search.py               # Search functionality
    │   ├── login.py                # Authentication views
    │   └── compare.py              # EV comparison logic
    ├── firebase/
    │   └── helpers.py              # Firebase utilities & token validation
    ├── templates/
    │   ├── abstracts/              # shared UI components
    │   ├── index.html
    │   ├── evInfo.html
    │   ├── compareEv.html
    │   └── searchEv.html
    ├── static/
    │   ├── styles.css
    │   └── firebase-login.js
    ├── requirements.txt
    └── README.md

------------------------------------------------------------------------

## Data Model (Firestore)

### Collection: `ev`

Each document represents an electric vehicle:

    Name
    Manufacturer
    Year
    BatterySize
    WLTPRange
    Cost
    Power
    name_lower        # lowercase search index
    name_compact      # space-insensitive search index

### Subcollection: `reviews`

    rating
    text
    createdAt
    userId

------------------------------------------------------------------------

## Running the Project Locally

### 1. Clone Repository

``` bash
git clone <your-repo-url>
cd EV-DATABASE
```

### 2. Create Virtual Environment

``` bash
python3 -m venv env
source env/bin/activate
```

### 3. Install Dependencies

``` bash
pip install -r requirements.txt
```

### 4. Configure Firebase Credentials

Export environment variables:

``` bash
export GOOGLE_APPLICATION_CREDENTIALS="service-account.json"
export GOOGLE_CLOUD_PROJECT="your-project-id"
```

> The service account file should remain gitignored.

### 5. Start Server

``` bash
uvicorn main:app --reload
```

Open browser:

    http://127.0.0.1:8000

------------------------------------------------------------------------

## Application Roles

  Capability     Guest   Logged User
  -------------- ------- -------------
  View EVs       ✅      ✅
  Search         ✅      ✅
  Compare        ✅      ✅
  View Reviews   ✅      ✅
  Add EV         ❌      ✅
  Update EV      ❌      ✅
  Delete EV      ❌      ✅
  Leave Review   ❌      ✅

------------------------------------------------------------------------

## Architecture Highlights

-   Controller-based routing for maintainability
-   Separation of concerns between views and data helpers
-   Firestore subcollections for scalable review storage
-   Defensive validation and authorization checks
-   Clean template inheritance for reusable UI components

------------------------------------------------------------------------

## Security Practices

-   Firebase token validation on protected actions
-   Credentials excluded via `.gitignore`
-   Server-side authorization enforcement
-   Input validation for numeric and text fields

------------------------------------------------------------------------

## Future Enhancements

-   Pagination for large EV datasets
-   Sorting and advanced filtering
-   REST API endpoints alongside templates
-   Unit and integration testing
-   Deployment via Docker or Cloud Run

------------------------------------------------------------------------

## Author

**Osabohien P. Igiehon**
Backend Developer | Data & Cloud Enthusiast

GitHub: https://github.com/itixethi

------------------------------------------------------------------------

## License

This project is provided for portfolio and educational demonstration
purposes.
