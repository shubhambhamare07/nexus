import sqlite3
import json
import time
from typing import List, Optional, Dict, Any
from .models import (
    Incident, NexusEvent, SuppressedAlert, SuppressionRule, AuditEvent,
    SeverityEnum, IncidentStatusEnum, DedupStatusEnum, BlastRadius
)

DB_PATH = "nexus_system.db"

def init_db():
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    # Audit Logs
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS audit_logs (
        id TEXT PRIMARY KEY,
        timestamp REAL,
        actor TEXT,
        action TEXT,
        target TEXT,
        reason TEXT,
        result TEXT,
        confidence REAL
    )
    """)

    # Suppressed Alerts (Shadow Log)
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS shadow_log (
        id TEXT PRIMARY KEY,
        event_json TEXT,
        reason TEXT,
        rule_id TEXT,
        suppressed_at REAL,
        reinstated INTEGER,
        audit_actor TEXT
    )
    """)

    # Incidents
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS incidents (
        id TEXT PRIMARY KEY,
        title TEXT,
        status TEXT,
        severity TEXT,
        created_at REAL,
        resolved_at REAL,
        root_cause TEXT,
        confidence REAL,
        narrative TEXT,
        assigned_to TEXT,
        incident_json TEXT
    )
    """)

    conn.commit()
    conn.close()

def seed_initial_data():
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    # Check if seeded
    cursor.execute("SELECT COUNT(*) FROM audit_logs")
    if cursor.fetchone()[0] == 0:
        now = time.time()
        initial_audits = [
            ("evt-8472", now - 3600, "Alex K. (SRE)", "Alert Suppressed", "ALRT-992-KAFKA-LAG", "Expected lag during scheduled compaction job.", "success", None),
            ("evt-8473", now - 2400, "Nexus Auto-Tuner", "Rule Created", "RULE-DYN-TH-MEM-04", "Pattern matched: High mem variance in us-east-1a", "success", 0.92),
            ("evt-8474", now - 1200, "Maria J. (Lead)", "RC Overridden", "INC-001", "AI misidentified DB lock; actual issue is network partition.", "success", 0.15),
            ("evt-8475", now - 600, "PagerDuty Sync", "Incident Assigned", "INC-001 → Alex K.", "Escalation policy: Core-Infra-L1", "success", None),
            ("evt-8476", now - 300, "Alex K. (SRE)", "Incident Acknowledged", "INC-001", "Investigating DB connection pool limits", "success", 0.94)
        ]
        cursor.executemany("""
        INSERT INTO audit_logs (id, timestamp, actor, action, target, reason, result, confidence)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """, initial_audits)

    conn.commit()
    conn.close()

def get_audit_logs() -> List[Dict[str, Any]]:
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute("SELECT id, timestamp, actor, action, target, reason, result, confidence FROM audit_logs ORDER BY timestamp DESC")
    rows = cursor.fetchall()
    conn.close()
    return [
        {
            "id": r[0], "timestamp": r[1], "actor": r[2], "action": r[3],
            "target": r[4], "reason": r[5], "result": r[6], "confidence": r[7]
        }
        for r in rows
    ]

def add_audit_log(audit: AuditEvent):
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute("""
    INSERT INTO audit_logs (id, timestamp, actor, action, target, reason, result, confidence)
    VALUES (?, ?, ?, ?, ?, ?, ?, ?)
    """, (audit.id, audit.timestamp, audit.actor, audit.action, audit.target, audit.reason, audit.result, audit.confidence))
    conn.commit()
    conn.close()
