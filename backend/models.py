from pydantic import BaseModel, Field
from typing import List, Dict, Optional, Any
from enum import Enum
from datetime import datetime

class SeverityEnum(str, Enum):
    CRITICAL = "critical"
    HIGH = "high"
    MEDIUM = "medium"
    LOW = "low"
    INFO = "info"

class IncidentStatusEnum(str, Enum):
    ACTIVE = "active"
    ACKNOWLEDGED = "acknowledged"
    ESCALATED = "escalated"
    RESOLVED = "resolved"

class DedupStatusEnum(str, Enum):
    UNIQUE = "unique"
    DUPLICATE = "duplicate"
    CORRELATED = "correlated"
    SUPPRESSED = "suppressed"

class NexusEvent(BaseModel):
    id: str
    source: str
    service: str
    instance: Optional[str] = None
    severity: SeverityEnum
    message: str
    labels: Dict[str, str] = Field(default_factory=dict)
    timestamp: float  # Unix timestamp
    arrival_time: float
    trace_id: Optional[str] = None
    host: Optional[str] = None
    region: Optional[str] = "us-east-1"
    fingerprint: Optional[str] = None
    dedup_status: DedupStatusEnum = DedupStatusEnum.UNIQUE
    incident_id: Optional[str] = None
    latency_ms: Optional[float] = None
    error_rate: Optional[float] = None

class ServiceNode(BaseModel):
    id: str
    name: str
    type: str  # service, database, cache, gateway, message_queue
    status: str = "healthy"  # healthy, degraded, critical
    region: str = "us-east-1"
    owner_team: str = "Core SRE"
    metrics: Dict[str, Any] = Field(default_factory=dict)

class Dependency(BaseModel):
    source: str
    target: str
    type: str = "http"  # http, gRPC, db_connection, queue
    inferred_from: str = "trace"

class EvidenceItem(BaseModel):
    factor: str  # temporal_precedence, topology_upstream, deployment_correlation, trace_parent
    weight: float
    score: float
    explanation: str
    details: Dict[str, Any] = Field(default_factory=dict)

class CompetingHypothesis(BaseModel):
    title: str
    probability: float
    explanation: str

class BlastRadius(BaseModel):
    affected_services: List[str]
    affected_users_est: int
    revenue_impact_per_hr: float
    regions: List[str]
    sla_breach_risk_pct: float

class Incident(BaseModel):
    id: str
    title: str
    status: IncidentStatusEnum = IncidentStatusEnum.ACTIVE
    severity: SeverityEnum
    created_at: float
    resolved_at: Optional[float] = None
    root_cause: str
    confidence: float
    evidence: List[EvidenceItem] = Field(default_factory=list)
    competing_hypotheses: List[CompetingHypothesis] = Field(default_factory=list)
    events: List[NexusEvent] = Field(default_factory=list)
    blast_radius: Optional[BlastRadius] = None
    narrative: str
    assigned_to: Optional[str] = None

class SuppressedAlert(BaseModel):
    id: str
    event: NexusEvent
    reason: str
    rule_id: str
    suppressed_at: float
    reinstated: bool = False
    audit_actor: str = "System"

class SuppressionRule(BaseModel):
    id: str
    name: str
    priority: int
    condition: str
    action: str
    enabled: bool = True
    confidence: float = 0.99

class AuditEvent(BaseModel):
    id: str
    timestamp: float
    actor: str
    action: str
    target: str
    reason: str
    result: str = "success"
    confidence: Optional[float] = None

class SimulationState(BaseModel):
    simulation_id: str
    scenario: str  # DATABASE_FAILURE, REDIS_EVICTION, NETWORK_PARTITION
    status: str    # idle, running, completed
    raw_alerts_count: int = 0
    after_dedup_count: int = 0
    correlated_count: int = 0
    incidents_count: int = 0
    root_causes_count: int = 0
    noise_reduction_pct: float = 0.0
