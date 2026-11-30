# Mana Parents

Mana Parents is a web application that helps families connect with care providers for elderly support services.

## Features

- User registration and login
- Role-based access (Parent, Provider, Admin)
- Parent profile management
- Provider profile management
- Create and manage service requests
- Request status tracking
- Admin dashboard with statistics

## Tech Stack

- Python
- FastAPI
- PostgreSQL
- SQLAlchemy
- Jinja2
- Docker
- Docker Compose
- GitHub Actions
- Render

## User Roles

### Parent
- Create profile
- Raise service requests
- Track request status

### Provider
- Create profile
- View assigned requests
- Update request status

### Admin
- Monitor requests
- View parent statistics
- View provider statistics

## Request Workflow

```text
Parent
   ↓
Create Request
   ↓
Provider
   ↓
Update Status
   ↓
Admin Monitoring
```

## Run Locally

```bash
docker compose up
```

Open:

```text
http://localhost:8000
```

## Live Demo

Render URL- https://manaparents.onrender.com/

## Author

Lavanya Thatha