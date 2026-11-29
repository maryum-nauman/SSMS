"""Demo data seeding (moved out of server.py)."""
import logging

from app.models import ScheduleEntry, Settings, User
from app.repositories import schedule_repo, settings_repo, user_repo
from app.security import hash_password

logger = logging.getLogger(__name__)


async def init_demo_data():
    """Create the demo accounts, settings and timetable that are missing."""
    await seed_admin()
    await seed_teachers()
    await seed_settings()
    await seed_schedules_if_empty()

async def seed_admin():
    if not await user_repo.username_exists("admin123"):
        admin_user = User(
            username="admin123",
            name="Administrator",
            role="admin"
        )
        await user_repo.insert(admin_user, hash_password("password123"))
        logger.info("Admin user created")

def demo_teacher_accounts() -> list:
    return [
        {"username": "t_sagnik", "name": "Sagnik Sir", "password": "pass123"},
        {"username": "t_nadeem", "name": "Nadeem Sir", "password": "pass123"},
        {"username": "t_prinshu", "name": "Prinshu Sir", "password": "pass123"},
        {"username": "t_abhishek", "name": "Abhishek Sir", "password": "pass123"},
    ]

async def seed_teachers():
    for teacher in demo_teacher_accounts():
        if not await user_repo.username_exists(teacher["username"]):
            user = User(
                username=teacher["username"],
                name=teacher["name"],
                role="teacher"
            )
            await user_repo.insert(user, hash_password(teacher["password"]))
            logger.info(f"Teacher {teacher['name']} created")

async def seed_settings():
    if not await settings_repo.find():
        await settings_repo.insert(Settings())
        logger.info("Settings initialized")

async def seed_schedules_if_empty():
    if await schedule_repo.count() == 0:
        await load_demo_schedules()
        logger.info("Demo schedules loaded")

def demo_schedule_templates() -> dict:
    """Demo timetable per teacher name - realistic school subjects."""
    return {
        "Sagnik Sir": [
            # Monday
            {"day": "Monday", "period": 1, "subject": "Mathematics", "class_name": "Grade 10A"},
            {"day": "Monday", "period": 2, "subject": "Mathematics", "class_name": "Grade 10B"},
            {"day": "Monday", "period": 3, "subject": "Algebra", "class_name": "Grade 11A"},
            {"day": "Monday", "period": 4, "subject": "Statistics", "class_name": "Grade 12A"},
            {"day": "Monday", "period": 5, "subject": "Mathematics", "class_name": "Grade 9A"},
            # Tuesday
            {"day": "Tuesday", "period": 1, "subject": "Calculus", "class_name": "Grade 12B"},
            {"day": "Tuesday", "period": 2, "subject": "Mathematics", "class_name": "Grade 10A"},
            {"day": "Tuesday", "period": 4, "subject": "Geometry", "class_name": "Grade 11B"},
            {"day": "Tuesday", "period": 5, "subject": "Mathematics", "class_name": "Grade 9B"},
            # Wednesday
            {"day": "Wednesday", "period": 1, "subject": "Mathematics", "class_name": "Grade 10B"},
            {"day": "Wednesday", "period": 2, "subject": "Algebra", "class_name": "Grade 11A"},
            {"day": "Wednesday", "period": 4, "subject": "Mathematics", "class_name": "Grade 9A"},
            {"day": "Wednesday", "period": 5, "subject": "Statistics", "class_name": "Grade 12A"},
            # Thursday
            {"day": "Thursday", "period": 1, "subject": "Mathematics", "class_name": "Grade 10A"},
            {"day": "Thursday", "period": 2, "subject": "Calculus", "class_name": "Grade 12B"},
            {"day": "Thursday", "period": 4, "subject": "Mathematics", "class_name": "Grade 9B"},
            {"day": "Thursday", "period": 5, "subject": "Geometry", "class_name": "Grade 11B"},
            # Friday
            {"day": "Friday", "period": 1, "subject": "Mathematics", "class_name": "Grade 10B"},
            {"day": "Friday", "period": 2, "subject": "Mathematics", "class_name": "Grade 9A"},
            {"day": "Friday", "period": 4, "subject": "Algebra", "class_name": "Grade 11A"},
        ],
        "Nadeem Sir": [
            # Monday
            {"day": "Monday", "period": 1, "subject": "Physics", "class_name": "Grade 11A"},
            {"day": "Monday", "period": 2, "subject": "Physics", "class_name": "Grade 12A"},
            {"day": "Monday", "period": 4, "subject": "Chemistry", "class_name": "Grade 10A"},
            {"day": "Monday", "period": 5, "subject": "Science", "class_name": "Grade 9A"},
            # Tuesday
            {"day": "Tuesday", "period": 1, "subject": "Chemistry", "class_name": "Grade 11B"},
            {"day": "Tuesday", "period": 2, "subject": "Physics", "class_name": "Grade 12B"},
            {"day": "Tuesday", "period": 3, "subject": "Lab Session", "class_name": "Grade 11A"},
            {"day": "Tuesday", "period": 5, "subject": "Science", "class_name": "Grade 9B"},
            # Wednesday
            {"day": "Wednesday", "period": 1, "subject": "Physics", "class_name": "Grade 11A"},
            {"day": "Wednesday", "period": 2, "subject": "Chemistry", "class_name": "Grade 10A"},
            {"day": "Wednesday", "period": 4, "subject": "Physics", "class_name": "Grade 12A"},
            {"day": "Wednesday", "period": 5, "subject": "Science", "class_name": "Grade 9A"},
            # Thursday
            {"day": "Thursday", "period": 1, "subject": "Chemistry", "class_name": "Grade 11B"},
            {"day": "Thursday", "period": 2, "subject": "Physics", "class_name": "Grade 12B"},
            {"day": "Thursday", "period": 4, "subject": "Lab Session", "class_name": "Grade 12A"},
            {"day": "Thursday", "period": 5, "subject": "Science", "class_name": "Grade 9B"},
            # Friday
            {"day": "Friday", "period": 1, "subject": "Physics", "class_name": "Grade 11A"},
            {"day": "Friday", "period": 2, "subject": "Chemistry", "class_name": "Grade 10A"},
            {"day": "Friday", "period": 4, "subject": "Science", "class_name": "Grade 9A"},
        ],
        "Prinshu Sir": [
            # Monday
            {"day": "Monday", "period": 1, "subject": "English Literature", "class_name": "Grade 11A"},
            {"day": "Monday", "period": 2, "subject": "English", "class_name": "Grade 9A"},
            {"day": "Monday", "period": 4, "subject": "Creative Writing", "class_name": "Grade 12A"},
            {"day": "Monday", "period": 5, "subject": "English", "class_name": "Grade 10A"},
            # Tuesday
            {"day": "Tuesday", "period": 1, "subject": "English", "class_name": "Grade 9B"},
            {"day": "Tuesday", "period": 2, "subject": "English Literature", "class_name": "Grade 11B"},
            {"day": "Tuesday", "period": 4, "subject": "English", "class_name": "Grade 10B"},
            {"day": "Tuesday", "period": 5, "subject": "Drama", "class_name": "Grade 12B"},
            # Wednesday
            {"day": "Wednesday", "period": 1, "subject": "English", "class_name": "Grade 9A"},
            {"day": "Wednesday", "period": 2, "subject": "English Literature", "class_name": "Grade 11A"},
            {"day": "Wednesday", "period": 4, "subject": "English", "class_name": "Grade 10A"},
            {"day": "Wednesday", "period": 5, "subject": "Creative Writing", "class_name": "Grade 12A"},
            # Thursday
            {"day": "Thursday", "period": 1, "subject": "English", "class_name": "Grade 9B"},
            {"day": "Thursday", "period": 2, "subject": "English Literature", "class_name": "Grade 11B"},
            {"day": "Thursday", "period": 4, "subject": "English", "class_name": "Grade 10B"},
            {"day": "Thursday", "period": 5, "subject": "Drama", "class_name": "Grade 12B"},
            # Friday
            {"day": "Friday", "period": 1, "subject": "English", "class_name": "Grade 9A"},
            {"day": "Friday", "period": 2, "subject": "English", "class_name": "Grade 10A"},
            {"day": "Friday", "period": 4, "subject": "English Literature", "class_name": "Grade 11A"},
        ],
        "Abhishek Sir": [
            # Monday
            {"day": "Monday", "period": 1, "subject": "History", "class_name": "Grade 10A"},
            {"day": "Monday", "period": 2, "subject": "Geography", "class_name": "Grade 9A"},
            {"day": "Monday", "period": 4, "subject": "World History", "class_name": "Grade 11A"},
            {"day": "Monday", "period": 5, "subject": "Social Studies", "class_name": "Grade 12A"},
            # Tuesday
            {"day": "Tuesday", "period": 1, "subject": "History", "class_name": "Grade 10B"},
            {"day": "Tuesday", "period": 2, "subject": "Geography", "class_name": "Grade 9B"},
            {"day": "Tuesday", "period": 4, "subject": "World History", "class_name": "Grade 11B"},
            {"day": "Tuesday", "period": 5, "subject": "Economics", "class_name": "Grade 12B"},
            # Wednesday
            {"day": "Wednesday", "period": 1, "subject": "History", "class_name": "Grade 10A"},
            {"day": "Wednesday", "period": 2, "subject": "Geography", "class_name": "Grade 9A"},
            {"day": "Wednesday", "period": 4, "subject": "World History", "class_name": "Grade 11A"},
            {"day": "Wednesday", "period": 5, "subject": "Social Studies", "class_name": "Grade 12A"},
            # Thursday
            {"day": "Thursday", "period": 1, "subject": "History", "class_name": "Grade 10B"},
            {"day": "Thursday", "period": 2, "subject": "Geography", "class_name": "Grade 9B"},
            {"day": "Thursday", "period": 4, "subject": "World History", "class_name": "Grade 11B"},
            {"day": "Thursday", "period": 5, "subject": "Economics", "class_name": "Grade 12B"},
            # Friday
            {"day": "Friday", "period": 1, "subject": "History", "class_name": "Grade 10A"},
            {"day": "Friday", "period": 2, "subject": "Geography", "class_name": "Grade 9A"},
            {"day": "Friday", "period": 4, "subject": "World History", "class_name": "Grade 11A"},
        ],
    }

async def load_demo_schedules():
    """Load comprehensive demo timetable data for all teachers"""
    for teacher in await user_repo.list_teachers():
        await insert_demo_lessons(teacher, demo_schedule_templates().get(teacher["name"], []))

async def insert_demo_lessons(teacher: dict, lessons: list):
    for schedule_data in lessons:
        schedule = ScheduleEntry(
            teacher_id=teacher["id"],
            teacher_name=teacher["name"],
            day=schedule_data["day"],
            period=schedule_data["period"],
            subject=schedule_data["subject"],
            class_name=schedule_data["class_name"]
        )
        await schedule_repo.insert(schedule)
