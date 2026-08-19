from fastapi import FastAPI, HTTPException, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware
from typing import List, Dict, Any, Optional
import time
import json

from .models import (
    NexusEvent, Incident, ServiceNode, Dependency, BlastRadius,
    EvidenceItem, CompetingHypothesis, SuppressedAlert, SuppressionRule,
    AuditEvent, SimulationState, SeverityEnum, IncidentStatusEnum, DedupStatusEnum
)
from .causal_engine import CausalEngine
from .simulator import ScenarioSimulator
from .database import init_db, seed_initial_data, get_audit_logs, add_audit_log

from fastapi.staticfiles import StaticFiles

app = FastAPI(
    title="NEXUS Incident Intelligence Engine API",
    version="2.0.0",
    description="Causal Correlation & Root-Cause Intelligence Operating System"
)

# Enable CORS for local dev and production frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize engines
causal_engine = CausalEngine()
simulator = ScenarioSimulator()

# Initialize DB on startup
@app.on_event("startup")
def startup_event():
    init_db()
    seed_initial_data()

@app.get("/")
def read_root():
    return {
        "system": "NEXUS Node-aware Explainable X-correlation Unification System",
        "status": "active",
        "version": "2.0.0",
        "engine": "Shapley Bayesian Causal Inference (0.35 Temporal, 0.30 Topology, 0.20 Deploy, 0.15 Trace)"
    }

# --- Incident Endpoints ---
@app.get("/v1/incidents")
def get_incidents():
    demo_events = simulator.generate_demo_events()
    root_cause, confidence, evidence, hypotheses = causal_engine.evaluate_causal_candidate(demo_events)
    blast = causal_engine.calculate_blast_radius(root_cause)

    inc001 = Incident(
        id="INC-001",
        title="Postgres-Primary Degradation",
        status=IncidentStatusEnum.ACTIVE,
        severity=SeverityEnum.CRITICAL,
        created_at=time.time() - 900,
        root_cause=root_cause,
        confidence=confidence,
        evidence=evidence,
        competing_hypotheses=hypotheses,
        events=demo_events,
        blast_radius=blast,
        narrative="IOPS saturation on postgres-primary connection pool predates payment-service 504 timeouts by 14.2 seconds.",
        assigned_to="Alex K. (SRE)"
    )

    return [inc001]

@app.get("/v1/incidents/{incident_id}")
def get_incident(incident_id: str):
    incidents = get_incidents()
    for inc in incidents:
        if inc.id == incident_id:
            return inc
    raise HTTPException(status_code=404, detail="Incident not found")

@app.post("/v1/incidents/{incident_id}/acknowledge")
def acknowledge_incident(incident_id: str, actor: str = "Alex K. (SRE)"):
    audit = AuditEvent(
        id=f"evt-{int(time.time()*1000)}",
        timestamp=time.time(),
        actor=actor,
        action="Incident Acknowledged",
        target=incident_id,
        reason="Operator acknowledged incident triage"
    )
    add_audit_log(audit)
    return {"status": "acknowledged", "incident_id": incident_id, "audit_id": audit.id}

@app.post("/v1/incidents/{incident_id}/assign")
def assign_incident(incident_id: str, assignee: str = "Marcus Chen"):
    audit = AuditEvent(
        id=f"evt-{int(time.time()*1000)}",
        timestamp=time.time(),
        actor="System Router",
        action="Incident Assigned",
        target=f"{incident_id} → {assignee}",
        reason="Assigned to primary incident commander"
    )
    add_audit_log(audit)
    return {"status": "assigned", "assignee": assignee, "audit_id": audit.id}

@app.post("/v1/incidents/{incident_id}/resolve")
def resolve_incident(incident_id: str, actor: str = "Alex K. (SRE)"):
    audit = AuditEvent(
        id=f"evt-{int(time.time()*1000)}",
        timestamp=time.time(),
        actor=actor,
        action="Incident Resolved",
        target=incident_id,
        reason="DB Connection pool failover & query flush complete."
    )
    add_audit_log(audit)
    return {"status": "resolved", "incident_id": incident_id, "audit_id": audit.id}

@app.post("/v1/incidents/{incident_id}/override")
def override_rca(incident_id: str, new_root_cause: str, reason: str, actor: str = "Maria J. (Lead)"):
    audit = AuditEvent(
        id=f"evt-{int(time.time()*1000)}",
        timestamp=time.time(),
        actor=actor,
        action="RC Overridden",
        target=incident_id,
        reason=f"Override root cause to `{new_root_cause}`: {reason}",
        confidence=0.15
    )
    add_audit_log(audit)
    return {"status": "overridden", "new_root_cause": new_root_cause, "audit_id": audit.id}

# --- Alert & Shadow Log Endpoints ---
@app.get("/v1/alerts")
def get_alerts():
    return simulator.generate_demo_events()

@app.get("/v1/alerts/suppressed")
def get_suppressed_alerts():
    now = time.time()
    demo_event = NexusEvent(
        id="ALRT-992-KAFKA-LAG",
        source="Alertmanager Core",
        service="kafka-broker-02",
        severity=SeverityEnum.MEDIUM,
        message="Consumer lag exceeded 50,000 ms threshold on topic `transactions`",
        timestamp=now - 1800,
        arrival_time=now - 1800,
        dedup_status=DedupStatusEnum.SUPPRESSED
    )
    return [
        SuppressedAlert(
            id="supp-001",
            event=demo_event,
            reason="Expected lag during scheduled compaction job.",
            rule_id="RULE-EXACT-DEDUP",
            suppressed_at=now - 1800,
            reinstated=False,
            audit_actor="Alex K. (SRE)"
        )
    ]

@app.post("/v1/alerts/{alert_id}/reinstate")
def reinstate_alert(alert_id: str, actor: str = "Alex K. (SRE)"):
    audit = AuditEvent(
        id=f"evt-{int(time.time()*1000)}",
        timestamp=time.time(),
        actor=actor,
        action="Alert Reinstated",
        target=alert_id,
        reason="Manual operator reinstatement from Shadow Log"
    )
    add_audit_log(audit)
    return {"status": "reinstated", "alert_id": alert_id, "audit_id": audit.id}

# --- Topology & Analytics Endpoints ---
@app.get("/v1/topology")
def get_topology():
    return {
        "nodes": [
            {"id": "postgres-primary", "name": "postgres-primary", "type": "database", "status": "critical"},
            {"id": "user-profile-db", "name": "user-profile-db", "type": "database", "status": "healthy"},
            {"id": "redis-cache", "name": "redis-cache", "type": "cache", "status": "healthy"},
            {"id": "payment-service", "name": "payment-service", "type": "service", "status": "critical"},
            {"id": "order-service", "name": "order-service", "type": "service", "status": "degraded"},
            {"id": "auth-service", "name": "auth-service", "type": "service", "status": "healthy"},
            {"id": "checkout-api", "name": "checkout-api", "type": "gateway", "status": "degraded"},
            {"id": "api-gateway", "name": "api-gateway", "type": "gateway", "status": "healthy"}
        ],
        "edges": [
            {"source": "api-gateway", "target": "checkout-api", "status": "healthy"},
            {"source": "checkout-api", "target": "order-service", "status": "healthy"},
            {"source": "checkout-api", "target": "payment-service", "status": "error"},
            {"source": "order-service", "target": "postgres-primary", "status": "error"},
            {"source": "payment-service", "target": "postgres-primary", "status": "error"},
            {"source": "payment-service", "target": "redis-cache", "status": "healthy"},
            {"source": "auth-service", "target": "user-profile-db", "status": "healthy"},
            {"source": "checkout-api", "target": "auth-service", "status": "healthy"}
        ]
    }

@app.get("/v1/analytics/noise")
def get_noise_analytics():
    return {
        "global_compression_rate": 98.6,
        "raw_alerts": 1247,
        "after_dedup": 743,
        "correlated_events": 143,
        "incident_candidates": 17,
        "root_causes": 3,
        "alerts_suppressed": 1230,
        "false_negative_risk_pct": 0.02,
        "mttg_ms": 412,
        "mtti_sec": 1.2,
        "incident_compression_ratio": "1:74"
    }

@app.get("/v1/audit")
def get_audits():
    return get_audit_logs()

# --- Simulation Endpoint ---
@app.post("/v1/simulation/start")
def start_simulation(scenario: str = "DATABASE_FAILURE"):
    state = simulator.start_scenario(scenario)
    audit = AuditEvent(
        id=f"evt-{int(time.time()*1000)}",
        timestamp=time.time(),
        actor="Operator",
        action="Simulation Started",
        target=scenario,
        reason=f"Run Incident Simulation: {scenario}"
    )
    add_audit_log(audit)
    return state

# Mount static files from frontend directory at root (index.html, command-center.html, nexus-core.js, etc.)
app.mount("/", StaticFiles(directory="frontend", html=True), name="static")


