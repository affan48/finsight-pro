import uuid
from datetime import datetime
from typing import List, Optional
from pydantic import BaseModel, ConfigDict, Field, field_validator
from app.models.account import AccountType

class AccountBase(BaseModel):
    code: str = Field(..., min_length=1, max_length=50, description="Unique account code, e.g. 1010")
    name: str = Field(..., min_length=1, max_length=255, description="Account name, e.g. Petty Cash")
    type: AccountType = Field(..., description="Account category type")
    parent_id: Optional[uuid.UUID] = Field(None, description="Optional parent account ID for hierarchy")
    is_active: bool = Field(True, description="Whether the account is currently active")
    is_postable: bool = Field(True, description="Whether direct journal lines can be posted to this account")
    description: Optional[str] = Field(None, description="Account purpose and accounting notes")

    @field_validator("code")
    @classmethod
    def validate_code(cls, v: str) -> str:
        clean = v.strip()
        if not clean:
            raise ValueError("Account code cannot be empty")
        return clean

    @field_validator("name")
    @classmethod
    def validate_name(cls, v: str) -> str:
        clean = v.strip()
        if not clean:
            raise ValueError("Account name cannot be empty")
        return clean

    @field_validator("type", mode="before")
    @classmethod
    def validate_type(cls, v: any) -> AccountType:
        if isinstance(v, str):
            upper_v = v.strip().upper()
            try:
                return AccountType(upper_v)
            except ValueError:
                valid_types = [t.value for t in AccountType]
                raise ValueError(f"Invalid account type '{v}'. Allowed types: {', '.join(valid_types)}")
        return v

class AccountCreate(AccountBase):
    pass

class AccountUpdate(BaseModel):
    code: Optional[str] = Field(None, min_length=1, max_length=50)
    name: Optional[str] = Field(None, min_length=1, max_length=255)
    type: Optional[AccountType] = None
    parent_id: Optional[uuid.UUID] = None
    is_active: Optional[bool] = None
    is_postable: Optional[bool] = None
    description: Optional[str] = None

    @field_validator("code")
    @classmethod
    def validate_code(cls, v: Optional[str]) -> Optional[str]:
        if v is not None:
            clean = v.strip()
            if not clean:
                raise ValueError("Account code cannot be empty")
            return clean
        return v

    @field_validator("name")
    @classmethod
    def validate_name(cls, v: Optional[str]) -> Optional[str]:
        if v is not None:
            clean = v.strip()
            if not clean:
                raise ValueError("Account name cannot be empty")
            return clean
        return v

    @field_validator("type", mode="before")
    @classmethod
    def validate_type(cls, v: any) -> Optional[AccountType]:
        if v is None:
            return None
        if isinstance(v, str):
            upper_v = v.strip().upper()
            try:
                return AccountType(upper_v)
            except ValueError:
                valid_types = [t.value for t in AccountType]
                raise ValueError(f"Invalid account type '{v}'. Allowed types: {', '.join(valid_types)}")
        return v

class AccountResponse(AccountBase):
    id: uuid.UUID
    company_id: uuid.UUID
    created_at: datetime
    updated_at: datetime
    parent_code: Optional[str] = None
    parent_name: Optional[str] = None
    children_count: int = 0

    model_config = ConfigDict(from_attributes=True)

class AccountTreeResponse(AccountBase):
    id: uuid.UUID
    company_id: uuid.UUID
    created_at: datetime
    updated_at: datetime
    children: List["AccountTreeResponse"] = []

    model_config = ConfigDict(from_attributes=True)

