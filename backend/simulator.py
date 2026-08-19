import time
import random
import asyncio
from typing import List, Dict, Any
from .models import (
    NexusEvent, SeverityEnum, DedupStatusEnum, SimulationState
)

class ScenarioSimulator:
    def __init__(self):
        self.active_simulations: Dict[str, SimulationState] = {}

    def start_scenario(self, scenario: str = "DATABASE_FAILURE") -> SimulationState:
        sim_id = f"sim-{int(time.time())}"
        state = SimulationState(
            simulation_id=sim_id,
            scenario=scenario,
            status="running",
            raw_alerts_count=1247,
            after_dedup_count=743,
            correlated_count=143,
            incidents_count=17,
            root_causes_count=3,
            noise_reduction_pct=98.6
        )
        self.active_simulations[sim_id] = state
        return state

    def generate_demo_events(self) -> List[NexusEvent]:
        now = time.time()
        events = []
        
        # Root Cause Event
        events.append(NexusEvent(
            id="evt-pg-001",
            source="Datadog APM",
            service="postgres-primary",
            severity=SeverityEnum.CRITICAL,
            message="FATAL: remaining connection slots are reserved for non-replication superuser connections",
            timestamp=now - 300,
            arrival_time=now - 300,
            region="us-east-1",
            dedup_status=DedupStatusEnum.CORRELATED,
            incident_id="INC-001"
        ))

        # Payment Service Symptoms
        events.append(NexusEvent(
            id="evt-pay-002",
            source="Prometheus EU",
            service="payment-service",
            severity=SeverityEnum.HIGH,
            message="504 Gateway Timeout connecting to db-cluster-eu-west:5432",
            timestamp=now - 280,
            arrival_time=now - 280,
            region="us-east-1",
            dedup_status=DedupStatusEnum.CORRELATED,
            incident_id="INC-001"
        ))

        # Checkout API Symptoms
        events.append(NexusEvent(
            id="evt-chk-003",
            source="Sentry Frontend",
            service="checkout-api",
            severity=SeverityEnum.MEDIUM,
            message="HTTP 500 Internal Error on POST /v2/checkout/process",
            timestamp=now - 260,
            arrival_time=now - 260,
            region="us-east-1",
            dedup_status=DedupStatusEnum.CORRELATED,
            incident_id="INC-001"
        ))

        return events
