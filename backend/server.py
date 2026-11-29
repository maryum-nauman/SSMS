"""SSMS HTTP API: routes only. Models, security, seeding and configuration live in app/."""
import logging
from typing import List, Optional

from fastapi import APIRouter, Depends, FastAPI, HTTPException
from starlette.middleware.cors import CORSMiddleware

from app.config import Config
from app.database import client
from app.repositories import changelog_repo, schedule_repo, settings_repo, user_repo
from app.models import (ChangeLog, ScheduleCreate, ScheduleEntry, ScheduleUpdate, Settings,
                        TokenResponse, User, UserCreate, UserLogin)
from app.security import (create_token, get_current_user, hash_password, require_admin,
                          teacher_scope_query, verify_password)
from app.seed import init_demo_data, load_demo_schedules

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)

# Create the main app
app = FastAPI()
api_router = APIRouter(prefix="/api")

@app.on_event("startup")
async def startup_event():
    await init_demo_data()

# ============ Auth Routes ============

@api_router.post("/auth/login", response_model=TokenResponse)
async def login(credentials: UserLogin):
    user_doc = await user_repo.find_by_username(credentials.username)

    if not user_doc or not verify_password(credentials.password, user_doc.get('password_hash', '')):
        raise HTTPException(status_code=401, detail="Invalid username or password")

    user = User(**{k: v for k, v in user_doc.items() if k != 'password_hash'})
    token = create_token(user.id, user.username, user.role)

    return TokenResponse(token=token, user=user)

@api_router.get("/auth/verify")
async def verify_token(current_user: User = Depends(get_current_user)):
    return {"valid": True, "user": current_user}

# ============ User Routes ============

@api_router.get("/users", response_model=List[User])
async def get_users(current_user: User = Depends(get_current_user)):
    require_admin(current_user)

    return await user_repo.list_without_passwords()

@api_router.post("/users", response_model=User)
async def create_user(user_data: UserCreate, current_user: User = Depends(get_current_user)):
    require_admin(current_user)

    # Check if username exists
    if await user_repo.username_exists(user_data.username):
        raise HTTPException(status_code=400, detail="Username already exists")

    user = User(
        username=user_data.username,
        name=user_data.name,
        role=user_data.role
    )

    await user_repo.insert(user, hash_password(user_data.password))
    return user

@api_router.delete("/users/{user_id}")
async def delete_user(user_id: str, current_user: User = Depends(get_current_user)):
    require_admin(current_user)

    if not await user_repo.delete(user_id):
        raise HTTPException(status_code=404, detail="User not found")

    # Delete associated schedules
    await schedule_repo.delete_for_teacher(user_id)

    return {"message": "User deleted successfully"}

# ============ Schedule Routes ============

@api_router.get("/schedules", response_model=List[ScheduleEntry])
async def get_schedules(teacher_id: Optional[str] = None, current_user: User = Depends(get_current_user)):
    query = teacher_scope_query(current_user, teacher_id)

    return await schedule_repo.find(query)

@api_router.post("/schedules", response_model=ScheduleEntry)
async def create_schedule(schedule_data: ScheduleCreate, current_user: User = Depends(get_current_user)):
    require_admin(current_user)

    # Check for conflicts
    if await schedule_repo.slot_taken(schedule_data.slot()):
        raise HTTPException(status_code=400, detail="Schedule conflict: This class already has a lesson at this time")

    schedule = ScheduleEntry(**schedule_data.model_dump())
    await schedule_repo.insert(schedule)
    return schedule

@api_router.put("/schedules/{schedule_id}", response_model=ScheduleEntry)
async def update_schedule(schedule_id: str, update_data: ScheduleUpdate, current_user: User = Depends(get_current_user)):
    require_admin(current_user)

    existing = await schedule_repo.find_by_id(schedule_id)
    if not existing:
        raise HTTPException(status_code=404, detail="Schedule not found")

    entry = ScheduleEntry(**existing)
    if entry.has_changes(update_data):
        await changelog_repo.insert(entry.change_log_for(update_data, current_user.name))

    return await schedule_repo.apply_update(schedule_id, update_data)

@api_router.delete("/schedules/{schedule_id}")
async def delete_schedule(schedule_id: str, current_user: User = Depends(get_current_user)):
    require_admin(current_user)

    if not await schedule_repo.delete(schedule_id):
        raise HTTPException(status_code=404, detail="Schedule not found")

    return {"message": "Schedule deleted successfully"}

# ============ Settings Routes ============

@api_router.get("/settings/break-period")
async def get_break_settings():
    settings = await settings_repo.find()
    if not settings:
        default = Settings()
        await settings_repo.insert(default)
        return default

    return Settings(**settings)

@api_router.put("/settings/break-period")
async def update_break_settings(break_after: int, current_user: User = Depends(get_current_user)):
    require_admin(current_user)

    if break_after not in [3, 4]:
        raise HTTPException(status_code=400, detail="Break can only be after period 3 or 4")

    await settings_repo.set_break_after(break_after)

    return {"break_after_period": break_after}

# ============ Changelog Routes ============

@api_router.get("/changelogs", response_model=List[ChangeLog])
async def get_changelogs(teacher_id: Optional[str] = None, current_user: User = Depends(get_current_user)):
    query = teacher_scope_query(current_user, teacher_id)

    return await changelog_repo.find_recent(query)

# ============ Demo Data Routes ============

@api_router.post("/demo/load-schedules")
async def load_demo_schedules_endpoint(current_user: User = Depends(get_current_user)):
    """Load comprehensive demo timetable data for all teachers (Admin only)"""
    require_admin(current_user)

    # Clear existing schedules
    await schedule_repo.delete_all()
    await changelog_repo.delete_all()

    # Load demo data
    await load_demo_schedules()

    return {"message": "Demo schedules loaded successfully", "status": "success"}

@api_router.post("/demo/clear-schedules")
async def clear_all_schedules(current_user: User = Depends(get_current_user)):
    """Clear all schedules and changelogs (Admin only)"""
    require_admin(current_user)

    await schedule_repo.delete_all()
    await changelog_repo.delete_all()

    return {"message": "All schedules cleared successfully", "status": "success"}

# Include the router
app.include_router(api_router)

app.add_middleware(
    CORSMiddleware,
    allow_credentials=True,
    allow_origins=Config.CORS_ORIGINS,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.on_event("shutdown")
async def shutdown_db_client():
    client.close()
