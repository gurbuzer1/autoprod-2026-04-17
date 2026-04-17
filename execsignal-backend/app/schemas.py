from datetime import datetime, date
from typing import Optional
from pydantic import BaseModel, EmailStr


# Auth
class RegisterRequest(BaseModel):
    email: EmailStr


class RegisterResponse(BaseModel):
    user_id: int
    api_key: str
    email: str


# Watchlist
class WatchlistAddRequest(BaseModel):
    ticker: str


class WatchlistEntry(BaseModel):
    ticker: str
    name: Optional[str]
    cik: Optional[str]
    cik_status: str
    added_at: datetime

    model_config = {"from_attributes": True}


class WatchlistAddResponse(BaseModel):
    ticker: str
    cik_status: str


# Changes
class ExecutiveChangeFeed(BaseModel):
    id: int
    ticker: str
    company_name: Optional[str]
    executive_name: str
    role: str
    change_type: str
    filing_date: date
    accession_number: str
    summary: Optional[str]
    draft_exists: bool

    model_config = {"from_attributes": True}


# Draft
class DraftRequest(BaseModel):
    sender_name: Optional[str] = None
    product_pitch: Optional[str] = None


class DraftResponse(BaseModel):
    id: int
    change_id: int
    sender_name: Optional[str]
    product_pitch: Optional[str]
    draft_body: str
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}


# Admin
class AdminStats(BaseModel):
    total_users: int
    total_companies: int
    total_changes: int
    total_drafts: int
