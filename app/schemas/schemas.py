from datetime import datetime
from typing import List, Optional

from pydantic import BaseModel, ConfigDict



class OperatorBase(BaseModel):
    name: str
    is_active: bool = True
    max_active_load: int = 10

class OperatorCreate(OperatorBase):
    pass

class OperatorUpdate(BaseModel):
    name: Optional[str] = None
    is_active: Optional[bool] = None
    max_active_load: Optional[int] = None

class OperatorRead(OperatorBase):
    id: int

    model_config = ConfigDict(from_attributes=True)



class SourceBase(BaseModel):
    name: str

class SourceCreate(SourceBase):
    pass

class SourceRead(SourceBase):
    id: int

    model_config = ConfigDict(from_attributes=True)

class SourceOperatorConfigItem(BaseModel):
    operator_id: int
    weight: int

class SourceOperatorConfig(BaseModel):
    operators: List[SourceOperatorConfigItem]



class LeadBase(BaseModel):
    external_id: str
    name: Optional[str] = None
    email: Optional[str] = None
    phone: Optional[str] = None

class LeadCreate(LeadBase):
    pass

class LeadRead(LeadBase):
    id: int

    model_config = ConfigDict(from_attributes=True)



class ContactCreate(BaseModel):
    external_lead_id: str
    source_id: int
    message: Optional[str] = None
    lead_name: Optional[str] = None
    lead_email: Optional[str] = None
    lead_phone: Optional[str] = None

class ContactRead(BaseModel):
    id: int
    created_at: datetime
    status: str
    payload: Optional[str] = None

    lead: LeadRead
    source: SourceRead
    operator: Optional[OperatorRead]

    model_config = ConfigDict(from_attributes=True)



class OperatorStatsItem(BaseModel):
    operator_id: int
    operator_name: str
    source_id: int
    source_name: str
    contacts_count: int
