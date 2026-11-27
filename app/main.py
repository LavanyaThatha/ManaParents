# import profile

from fastapi import FastAPI
from fastapi import Request
from fastapi import Form

from fastapi.responses import RedirectResponse

from fastapi.templating import Jinja2Templates

from starlette.middleware.sessions import SessionMiddleware

from app.database import Base
from app.database import engine
from app.database import SessionLocal

from app.models import (
    User,
    ParentProfile,
    ProviderProfile,
    ServiceRequest
)

from app.auth import hash_password
from app.auth import verify_password
from fastapi.staticfiles import StaticFiles
from app.config import settings

#app = FastAPI()

from contextlib import asynccontextmanager

def create_default_admin():
    if not settings.ADMIN_EMAIL or not settings.ADMIN_PASSWORD:
        return

    db = SessionLocal()
    try:
        admin = db.query(User).filter(
            User.email == settings.ADMIN_EMAIL
        ).first()

        if not admin:
            db.add(User(
                name="Admin",
                email=settings.ADMIN_EMAIL,
                password_hash=hash_password(settings.ADMIN_PASSWORD),
                role="ADMIN"
            ))
            db.commit()
    finally:
        db.close()


@asynccontextmanager
async def lifespan(app: FastAPI):
    Base.metadata.create_all(bind=engine)
    create_default_admin()
    yield


app = FastAPI(lifespan=lifespan)

app.add_middleware(
    SessionMiddleware,
    secret_key=settings.SECRET_KEY
)
Base.metadata.create_all(
    bind=engine
)

templates = Jinja2Templates(
    directory="templates"
)

app.mount(
    "/static",
    StaticFiles(directory="static"),
    name="static"
)

@app.get("/")
def login_page(
    request: Request
):

    return templates.TemplateResponse(
        request=request,
        name="login.html",
        context={
            "request": request
        }
    )


@app.get("/signup")
def signup_page(
    request: Request
):

    return templates.TemplateResponse(
        request=request,
        name="signup.html",
        context={
            "request": request
        }
    )

@app.post("/signup")
def signup_user(
    request: Request,
    name: str = Form(...),
    email: str = Form(...),
    password: str = Form(...),
    role: str = Form(...)
):

    db = SessionLocal()

    existing_user = db.query(
        User
    ).filter(
        User.email == email
    ).first()

    if existing_user:
        db.close()

        return templates.TemplateResponse(
            request=request,
            name="message.html",
            context={
                "request": request,
                "message":
                "User already exists. Please Login."
            }
        )

    user = User(
        name=name,
        email=email,
        password_hash=hash_password(
            password
        ),
        role=role
    )

    db.add(user)

    db.commit()

    db.close()

    return RedirectResponse(
        "/",
        status_code=303
    )

@app.post("/login")
def login_user(
    request: Request,
    email: str = Form(...),
    password: str = Form(...),
    role: str = Form(...)
):

    db = SessionLocal()

    user = db.query(User).filter(
        User.email == email
    ).first()

    db.close()

    # User does not exist
    if not user:

        return templates.TemplateResponse(
            request=request,
            name="message.html",
            context={
                "request": request,
                "message": "User does not exist. Please Sign Up."
            }
        )

    # Wrong role selected
    if user.role != role:

        return templates.TemplateResponse(
            request=request,
            name="message.html",
            context={
                "request": request,
                "message": "Wrong role selected."
            }
        )

    # Password verification
    if not verify_password(
        password,
        user.password_hash
    ):

        return templates.TemplateResponse(
            request=request,
            name="message.html",
            context={
                "request": request,
                "message": "Incorrect password."
            }
        )

    # Create Session
    request.session["user_id"] = user.id
    request.session["role"] = user.role

    if user.role == "ADMIN":

        return RedirectResponse(
            url="/admin-dashboard",
            status_code=303
        )

    # Success Login
    return RedirectResponse(
        url="/dashboard",
        status_code=303
    )


@app.get("/dashboard")
def dashboard(request: Request):

    user_id = request.session.get("user_id")
    role = request.session.get("role")

    if not user_id:

        return RedirectResponse(
            "/",
            status_code=303
        )

    db = SessionLocal()

    profile = None
    requests = []
    providers = []

    if role == "PARENT":

        profile = db.query(
            ParentProfile
        ).filter(
            ParentProfile.user_id == user_id
        ).first()

        providers = db.query(
            ProviderProfile,
            User
        ).join(
            User,
            ProviderProfile.user_id == User.id
        ).all()

        requests = db.query(
            ServiceRequest
        ).filter(
            ServiceRequest.parent_user_id == user_id
        ).all()

        for req in requests:

            provider_profile = db.query(
                ProviderProfile
            ).filter(
                ProviderProfile.id == req.provider_id
            ).first()

            if provider_profile:

                user = db.query(
                    User
                ).filter(
                    User.id == provider_profile.user_id
                ).first()

                if user:

                    req.provider_name = (
                        user.name
                        + " ("
                        + provider_profile.profession
                        + ")"
                    )

    elif role == "PROVIDER":

        profile = db.query(
            ProviderProfile
        ).filter(
            ProviderProfile.user_id == user_id
        ).first()

        if profile:

            requests = db.query(
                ServiceRequest
            ).filter(
                    ServiceRequest.provider_id == profile.id
            ).all()

            for req in requests:

                provider_profile = db.query(
                    ProviderProfile
                ).filter(
                    ProviderProfile.id == req.provider_id
                ).first()

                if provider_profile:

                    user = db.query(
                        User
                    ).filter(
                        User.id == provider_profile.user_id
                    ).first()

                    if user:

                        req.provider_name = (
                            user.name
                            + " ("
                            + provider_profile.profession
                            + ")"
                        )
    db.close()

    return templates.TemplateResponse(
        request=request,
        name="dashboard.html",
        context={
            "request": request,
            "role": role,
            "profile": profile,
            "providers": providers,
            "requests": requests
        }
    )

@app.get("/create-profile")
def profile_page(
    request: Request
):

    role = request.session.get(
        "role"
    )

    return templates.TemplateResponse(
        request=request,
        name="profile.html",
        context={
            "request": request,
            "role": role
        }
    )


@app.post("/create-profile")
def save_profile(

    request: Request,

    parent_name: str = Form(None),

    age: int = Form(None),

    phone: str = Form(...),

    village: str = Form(None),

    address: str = Form(None),

    medical_notes: str = Form(None),

    profession: str = Form(None),

    experience: int = Form(None)

):

    role = request.session.get(
        "role"
    )

    user_id = request.session.get(
        "user_id"
    )

    db = SessionLocal()

    if role == "PARENT":

        existing_profile = db.query(
            ParentProfile
        ).filter(
            ParentProfile.user_id == user_id
        ).first()

        if existing_profile:

            db.close()

            return RedirectResponse(
                "/dashboard",
                status_code=303
            )

        profile = ParentProfile(

            user_id=user_id,

            parent_name=parent_name,

            age=age,

            phone=phone,

            village=village,

            address=address,

            medical_notes=medical_notes

        )

    else:

        existing_profile = db.query(
            ProviderProfile
        ).filter(
            ProviderProfile.user_id == user_id
        ).first()

        if existing_profile:

            db.close()

            return RedirectResponse(
                "/dashboard",
                status_code=303
            )

        profile = ProviderProfile(

            user_id=user_id,

            profession=profession,

            phone=phone,

            village=village,

            experience=experience,

            verified="NO"

        )

    db.add(profile)

    db.commit()

    db.close()

    return RedirectResponse(
        "/dashboard",
        status_code=303
    )

@app.get("/logout")
def logout(
    request: Request
):

    request.session.clear()

    return RedirectResponse(
        "/",
        status_code=303
    )

@app.post("/create-request")
def create_request(
    request: Request,
    problem: str = Form(...),
    provider_id: int = Form(...)
):

    user_id = request.session.get(
        "user_id"
    )

    db = SessionLocal()

    req = ServiceRequest(
        parent_user_id=user_id,
        provider_id=provider_id,
        problem=problem,
        status="OPEN"
    )

    db.add(req)

    db.commit()

    db.close()

    return RedirectResponse(
        "/dashboard",
        status_code=303
    )

@app.post("/update-request-status")
def update_request_status(

    request_id: int = Form(...),

    status: str = Form(...)

):

    valid_statuses = [

        "OPEN",

        "IN_PROGRESS",

        "CLOSED"

    ]

    if status not in valid_statuses:

        return RedirectResponse(
            "/dashboard",
            status_code=303
        )

    db = SessionLocal()

    req = db.query(
        ServiceRequest
    ).filter(
        ServiceRequest.id == request_id
    ).first()

    if req:

        req.status = status

        db.commit()

    db.close()

    return RedirectResponse(
        "/dashboard",
        status_code=303
    )



@app.get("/admin-dashboard")
def admin_dashboard(
    request: Request
):

    user_id = request.session.get(
        "user_id"
    )

    role = request.session.get(
        "role"
    )

    if not user_id or role != "ADMIN":

        return RedirectResponse(
            "/",
            status_code=303
        )

    db = SessionLocal()

    total_parents = db.query(
        ParentProfile
    ).count()

    total_providers = db.query(
        ProviderProfile
    ).count()

    total_requests = db.query(
        ServiceRequest
    ).count()

    open_requests = db.query(
        ServiceRequest
    ).filter(
        ServiceRequest.status == "OPEN"
    ).count()

    in_progress = db.query(
        ServiceRequest
    ).filter(
        ServiceRequest.status == "IN_PROGRESS"
    ).count()

    closed_requests = db.query(
        ServiceRequest
    ).filter(
        ServiceRequest.status == "CLOSED"
    ).count()

    parent_stats = []

    parents = db.query(
        ParentProfile
    ).all()

    for parent in parents:

        raised = db.query(
            ServiceRequest
        ).filter(
            ServiceRequest.parent_user_id == parent.user_id
        ).count()

        completed = db.query(
            ServiceRequest
        ).filter(
            ServiceRequest.parent_user_id == parent.user_id,
            ServiceRequest.status == "CLOSED"
        ).count()

        parent_stats.append({

            "name": parent.parent_name,

            "village": parent.village,

            "raised": raised,

            "completed": completed

        })

    provider_stats = []

    providers = db.query(
        ProviderProfile
    ).all()

    for provider in providers:

        assigned = db.query(
            ServiceRequest
        ).filter(
            ServiceRequest.provider_id == provider.id
        ).count()

        completed = db.query(
            ServiceRequest
        ).filter(
            ServiceRequest.provider_id == provider.id,
            ServiceRequest.status == "CLOSED"
        ).count()

        provider_stats.append({

            "profession": provider.profession,

            "village": provider.village,

            "assigned": assigned,

            "completed": completed

        })

    db.close()

    return templates.TemplateResponse(
        request=request,
        name="admin_dashboard.html",
        context={

            "request": request,

            "total_parents": total_parents,

            "total_providers": total_providers,

            "total_requests": total_requests,

            "open_requests": open_requests,

            "in_progress": in_progress,

            "closed_requests": closed_requests,

            "parent_stats": parent_stats,

            "provider_stats": provider_stats

        }
    )
