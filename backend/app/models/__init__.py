from pydantic import BaseModel, EmailStr, Field
from typing import Optional, List, Dict, Any
from datetime import datetime


# ==================== Upload Models ====================

class UploadResponse(BaseModel):
    upload_id: str
    status: str
    row_count: Optional[int] = 0
    persons_created: Optional[int] = 0
    companies_created: Optional[int] = 0
    error: Optional[str] = None


class UploadStatusResponse(BaseModel):
    upload_id: str
    filename: str
    uploaded_by: str
    status: str
    row_count: int
    created_at: datetime
    completed_at: Optional[datetime] = None
    error_message: Optional[str] = None


# ==================== Person Models ====================

class PersonBase(BaseModel):
    full_name: str
    first_name: Optional[str] = None
    last_name: Optional[str] = None
    email: Optional[EmailStr] = None
    linkedin_url: Optional[str] = None
    current_title: Optional[str] = None
    current_company: Optional[str] = None


class PersonEnriched(PersonBase):
    seniority_level: Optional[str] = None
    function: Optional[str] = None
    is_decision_maker: Optional[bool] = None
    person_fit_score: Optional[float] = None
    company_fit_score: Optional[float] = None
    overall_icp_score: Optional[float] = None
    icp_tier: Optional[str] = None
    scoring_reasoning: Optional[str] = None


class PersonResponse(BaseModel):
    id: str
    person: PersonEnriched
    company: Optional[Dict[str, Any]] = None


# ==================== Company Models ====================

class CompanyBase(BaseModel):
    name: str
    domain: Optional[str] = None
    industry: Optional[str] = None
    employee_count: Optional[str] = None
    funding_stage: Optional[str] = None


class CompanyResponse(BaseModel):
    id: str
    company: CompanyBase


# ==================== Deduplication Models ====================

class MatchCandidate(BaseModel):
    person_a: Dict[str, Any]
    person_b: Dict[str, Any]
    confidence: float
    match_type: str
    should_auto_merge: bool


class DedupeResponse(BaseModel):
    total_matches: int
    high_confidence: int
    medium_confidence: int
    low_confidence: int
    matches: List[MatchCandidate]


class MergeRequest(BaseModel):
    keep_id: str
    merge_id: str
    confidence: float = 1.0


class MergeResponse(BaseModel):
    success: bool
    message: str


# ==================== Enrichment Models ====================

class EnrichmentRequest(BaseModel):
    person_ids: Optional[List[str]] = None
    limit: int = 100


class EnrichmentResponse(BaseModel):
    enriched_count: int
    skipped_count: int = 0
    errors: List[Dict[str, Any]] = []


# ==================== ICP Scoring Models ====================

class ScoringRequest(BaseModel):
    person_ids: Optional[List[str]] = None
    limit: int = 100


class ScoringResponse(BaseModel):
    scored_count: int
    errors: List[Dict[str, Any]] = []


class LeaderboardRequest(BaseModel):
    tier: Optional[str] = None
    min_score: float = 0
    limit: int = 100


class LeaderboardResponse(BaseModel):
    prospects: List[Dict[str, Any]]
    total_count: int


# ==================== Search Models ====================

class SearchRequest(BaseModel):
    query: Optional[str] = None
    company: Optional[str] = None
    title_contains: Optional[str] = None
    seniority: Optional[List[str]] = None
    function: Optional[List[str]] = None
    tier: Optional[List[str]] = None
    min_score: float = 0
    max_score: float = 100
    limit: int = 50


class SearchResponse(BaseModel):
    results: List[Dict[str, Any]]
    total_count: int
    filters_applied: Dict[str, Any]


# ==================== Graph Query Models ====================

class IntroductionPathRequest(BaseModel):
    team_member_email: EmailStr
    target_company: str
    max_hops: int = 2


class IntroductionPathResponse(BaseModel):
    paths: List[Dict[str, Any]]
    total_paths: int


# ==================== Statistics Models ====================

class StatisticsResponse(BaseModel):
    total_people: int
    total_companies: int
    total_team_members: int
    avg_icp_score: float
    tier_a_count: int
    tier_b_count: int
    tier_c_count: int
    tier_d_count: int
