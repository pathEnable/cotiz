from pydantic import BaseModel, EmailStr
from app.models.all_models import OrgType

class OrganizationCreate(BaseModel):
    name: str
    org_type: OrgType
    admin_email: EmailStr
    admin_password: str

class OrganizationOut(BaseModel):
    id: int
    name: str
    org_type: str
    plan: str

    class Config:
        from_attributes = True
