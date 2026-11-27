# Mana Parents

A FastAPI-based elder care service platform.

## Features

- User Authentication
- Parent Profiles
- Provider Profiles
- Admin Dashboard
- Service Request Management
- Status Tracking

## Roles

### Parent

- Create Profile
- Raise Requests
- Track Request Status

### Provider

- Create Profile
- View Assigned Requests
- Update Request Status

### Admin

- Monitor Parent Statistics
- Monitor Provider Statistics
- View Request Analytics

## Tech Stack

- Python
- FastAPI
- SQLAlchemy
- SQLite
- Jinja2
- HTML/CSS

## Run

```bash
uvicorn app.main:app --reload