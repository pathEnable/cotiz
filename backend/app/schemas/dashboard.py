from pydantic import BaseModel

class DashboardSummary(BaseModel):
    total_collected_this_month: int
    active_members: int
    late_payments: int
    total_treasury: int

class MemberAtRisk(BaseModel):
    id: int
    name: str
    score: int

class DashboardExtended(DashboardSummary):
    forecast_trend: str
    members_at_risk: list[MemberAtRisk]
