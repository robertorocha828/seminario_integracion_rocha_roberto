# app/presentation/api/schemas/email.py
from pydantic import BaseModel, Field


class SendNotificationRequest(BaseModel):
    subject: str = Field(max_length=200)
    message: str
    user_id: int | None = None


class SendNotificationResponse(BaseModel):
    detail: str
    sent: int
    failed: int