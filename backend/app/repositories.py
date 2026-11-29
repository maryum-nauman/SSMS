"""Data access (Extract Class): every MongoDB call of the application lives here.

Each repository owns one collection (Move Field: the global `db` is now reached
only through these objects) and the queries on it (Move Method: the find/insert/
update/delete code moved here from the endpoint functions). Repositories also own
the storage format, so callers receive documents whose dates are already parsed.
"""
from datetime import datetime, timezone
from typing import List, Optional

from app.database import db
from app.dates import parse_dates, to_document
from app.models import ChangeLog, ClassSlot, ScheduleEntry, ScheduleUpdate, Settings, User


class UserRepository:
    def __init__(self, database):
        self.collection = database.users

    async def find_by_id(self, user_id: str) -> Optional[dict]:
        doc = await self.collection.find_one({"id": user_id}, {"_id": 0})
        return parse_dates(doc, 'created_at') if doc else None

    async def find_by_username(self, username: str) -> Optional[dict]:
        doc = await self.collection.find_one({"username": username}, {"_id": 0})
        return parse_dates(doc, 'created_at') if doc else None

    async def username_exists(self, username: str) -> bool:
        return await self.collection.find_one({"username": username}) is not None

    async def list_without_passwords(self) -> List[dict]:
        users = await self.collection.find({}, {"_id": 0, "password_hash": 0}).to_list(1000)
        return [parse_dates(user, 'created_at') for user in users]

    async def list_teachers(self) -> List[dict]:
        return await self.collection.find({"role": "teacher"}, {"_id": 0}).to_list(100)

    async def insert(self, user: User, password_hash: str) -> None:
        user_doc = to_document(user, 'created_at')
        user_doc['password_hash'] = password_hash
        await self.collection.insert_one(user_doc)

    async def delete(self, user_id: str) -> bool:
        result = await self.collection.delete_one({"id": user_id})
        return result.deleted_count > 0


class ScheduleRepository:
    def __init__(self, database):
        self.collection = database.schedules

    async def find(self, query: dict) -> List[dict]:
        schedules = await self.collection.find(query, {"_id": 0}).to_list(1000)
        return [parse_dates(schedule, 'updated_at') for schedule in schedules]

    async def find_by_id(self, schedule_id: str) -> Optional[dict]:
        doc = await self.collection.find_one({"id": schedule_id}, {"_id": 0})
        return parse_dates(doc, 'updated_at') if doc else None

    async def slot_taken(self, slot: ClassSlot) -> bool:
        return await self.collection.find_one(slot.as_query()) is not None

    async def count(self) -> int:
        return await self.collection.count_documents({})

    async def insert(self, schedule: ScheduleEntry) -> None:
        await self.collection.insert_one(to_document(schedule, 'updated_at'))

    async def apply_update(self, schedule_id: str, update_data: ScheduleUpdate) -> ScheduleEntry:
        """Store the non-empty fields of the update and return the updated lesson."""
        update_dict = {k: v for k, v in update_data.model_dump().items() if v is not None}
        update_dict['updated_at'] = datetime.now(timezone.utc).isoformat()

        await self.collection.update_one({"id": schedule_id}, {"$set": update_dict})

        return ScheduleEntry(**await self.find_by_id(schedule_id))

    async def delete(self, schedule_id: str) -> bool:
        result = await self.collection.delete_one({"id": schedule_id})
        return result.deleted_count > 0

    async def delete_for_teacher(self, teacher_id: str) -> None:
        await self.collection.delete_many({"teacher_id": teacher_id})

    async def delete_all(self) -> None:
        await self.collection.delete_many({})


class SettingsRepository:
    def __init__(self, database):
        self.collection = database.settings

    async def find(self) -> Optional[dict]:
        doc = await self.collection.find_one({"id": "break_settings"}, {"_id": 0})
        return parse_dates(doc, 'updated_at') if doc else None

    async def insert(self, settings: Settings) -> None:
        await self.collection.insert_one(to_document(settings, 'updated_at'))

    async def set_break_after(self, period: int) -> None:
        await self.collection.update_one(
            {"id": "break_settings"},
            {"$set": {"break_after_period": period, "updated_at": datetime.now(timezone.utc).isoformat()}},
            upsert=True
        )


class ChangeLogRepository:
    def __init__(self, database):
        self.collection = database.changelogs

    async def insert(self, changelog: ChangeLog) -> None:
        await self.collection.insert_one(to_document(changelog, 'timestamp'))

    async def find_recent(self, query: dict) -> List[dict]:
        changelogs = await self.collection.find(query, {"_id": 0}).sort("timestamp", -1).to_list(100)
        return [parse_dates(log, 'timestamp') for log in changelogs]

    async def delete_all(self) -> None:
        await self.collection.delete_many({})


user_repo = UserRepository(db)
schedule_repo = ScheduleRepository(db)
settings_repo = SettingsRepository(db)
changelog_repo = ChangeLogRepository(db)
