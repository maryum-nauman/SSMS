"""Domain and transfer models (moved out of server.py)."""
import uuid
from dataclasses import dataclass
from datetime import datetime, timezone
from typing import Optional

from pydantic import BaseModel, ConfigDict, Field


class User(BaseModel):
    model_config = ConfigDict(extra="ignore")
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    username: str
    name: str
    role: str  # 'admin' or 'teacher'
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

class UserCreate(BaseModel):
    username: str
    password: str
    name: str
    role: str = 'teacher'

class UserLogin(BaseModel):
    username: str
    password: str

class TokenResponse(BaseModel):
    token: str
    user: User

class ScheduleEntry(BaseModel):
    model_config = ConfigDict(extra="ignore")
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    teacher_id: str
    teacher_name: str
    day: str  # Monday, Tuesday, etc.
    period: int  # 1-8
    subject: str
    class_name: str
    updated_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

    def describe(self) -> str:
        """How a lesson is shown in the change log: 'subject - class'."""
        return self.subject + ' - ' + self.class_name

    def describe_after(self, update: "ScheduleUpdate") -> str:
        """Description the lesson will have once the update is applied."""
        return (update.subject or self.subject) + ' - ' + (update.class_name or self.class_name)

    def has_changes(self, update: "ScheduleUpdate") -> bool:
        """True when the update really changes the subject or the class."""
        subject_changed = bool(update.subject) and update.subject != self.subject
        class_changed = bool(update.class_name) and update.class_name != self.class_name
        return subject_changed or class_changed

    def change_log_for(self, update: "ScheduleUpdate", changed_by: str) -> "ChangeLog":
        """Audit-log entry recording this lesson being changed by `update`."""
        return ChangeLog(
            schedule_id=self.id,
            teacher_id=self.teacher_id,
            teacher_name=self.teacher_name,
            day=self.day,
            period=self.period,
            old_value=self.describe(),
            new_value=self.describe_after(update),
            changed_by=changed_by
        )

@dataclass(frozen=True)
class ClassSlot:
    """One class's place in the timetable: a day, a period and the class."""
    day: str
    period: int
    class_name: str

    def as_query(self) -> dict:
        """Mongo filter matching any lesson that occupies this slot."""
        return {"day": self.day, "period": self.period, "class_name": self.class_name}

class ScheduleCreate(BaseModel):
    teacher_id: str
    teacher_name: str
    day: str
    period: int
    subject: str
    class_name: str

    def slot(self) -> ClassSlot:
        return ClassSlot(self.day, self.period, self.class_name)

class ScheduleUpdate(BaseModel):
    subject: Optional[str] = None
    class_name: Optional[str] = None

class Settings(BaseModel):
    model_config = ConfigDict(extra="ignore")
    id: str = "break_settings"
    break_after_period: int = 3  # 3 or 4
    updated_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

class ChangeLog(BaseModel):
    model_config = ConfigDict(extra="ignore")
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    schedule_id: str
    teacher_id: str
    teacher_name: str
    day: str
    period: int
    old_value: str
    new_value: str
    changed_by: str
    timestamp: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
