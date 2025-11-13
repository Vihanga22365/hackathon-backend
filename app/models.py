from __future__ import annotations

from datetime import date, datetime
from typing import List, Optional

from pydantic import BaseModel, ConfigDict, Field, field_validator


class TravelDates(BaseModel):
    model_config = ConfigDict(populate_by_name=True)

    start: date = Field(alias="from")
    end: date = Field(alias="to")

    @field_validator("end")
    @classmethod
    def validate_date_order(cls, v: date, values):
        start = values.data.get("start")
        if start and v < start:
            raise ValueError("'to' date must be on or after 'from' date")
        return v

    def model_dump(self, **kwargs):
        """Override to convert dates to ISO strings for Firestore compatibility"""
        data = super().model_dump(**kwargs)
        if isinstance(data.get('start'), date):
            data['start'] = data['start'].isoformat()
        if isinstance(data.get('end'), date):
            data['end'] = data['end'].isoformat()
        # Handle by_alias=True case
        if isinstance(data.get('from'), date):
            data['from'] = data['from'].isoformat()
        if isinstance(data.get('to'), date):
            data['to'] = data['to'].isoformat()
        return data


class BudgetRange(BaseModel):
    min: float
    max: float

    @field_validator("max")
    @classmethod
    def validate_budget(cls, v: float, values):
        min_val = values.data.get("min")
        if min_val is not None and v < min_val:
            raise ValueError("budgetRange.max must be >= budgetRange.min")
        return v


class LocationCoordinates(BaseModel):
    lat: float
    lon: float

    @field_validator("lat")
    @classmethod
    def validate_lat(cls, v: float):
        if not -90 <= v <= 90:
            raise ValueError("lat must be between -90 and 90")
        return v

    @field_validator("lon")
    @classmethod
    def validate_lon(cls, v: float):
        if not -180 <= v <= 180:
            raise ValueError("lon must be between -180 and 180")
        return v


class TravelRequest(BaseModel):
    model_config = ConfigDict(populate_by_name=True)

    destination: str
    travelDates: TravelDates
    interests: List[str]
    budgetRange: BudgetRange
    groupSize: int
    languagePreference: str
    locationCoordinates: LocationCoordinates
    authToken: str
    sessionId: str


class TravelRequestResponse(BaseModel):
    id: str
    sessionId: str
    savedAt: datetime


# ------------------------------------------------------------------------------
# Additional models for Users, Past Location, and Past Activity
# ------------------------------------------------------------------------------

class UserCreate(BaseModel):
    id: Optional[str] = None
    name: str
    email: str


class UserResponse(BaseModel):
    id: str
    name: str
    email: str


class PastLocationCreate(BaseModel):
    user_id: str
    location: str
    duration: str


class PastLocationResponse(BaseModel):
    id: str
    user_id: str
    location: str
    duration: str


class PastActivityCreate(BaseModel):
    user_id: str
    activity: str
    duration: str


class PastActivityResponse(BaseModel):
    id: str
    user_id: str
    activity: str
    duration: str
