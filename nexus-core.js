/**
 * NEXUS Enterprise Incident-Intelligence Operating System - Core Stateful Engine (v2.5 Production Master)
 * Single Source of Truth for State, Simulation, Causal Graph, and REST API Integration
 */

(function () {
    console.log("⚡ NEXUS Core Engine v2.5 Master Active...");

    // --- 1. DESIGN TOKENS INJECTION ---
    const root = document.documentElement;
    root.style.setProperty('--nexus-bg', '#f9f9f8');
    root.style.setProperty('--nexus-surface', '#edeeed');
    root.style.setProperty('--nexus-surface-secondary', '#f3f4f3');
    root.style.setProperty('--nexus-border', '#bdc9c4');
    root.style.setProperty('--nexus-text', '#191c1c');
    root.style.setProperty('--nexus-text-secondary', '#3e4945');
    root.style.setProperty('--nexus-teal', '#00614f');
    root.style.setProperty('--nexus-critical', '#ba1a1a');
    root.style.setProperty('--nexus-warning', '#d97706');
    root.style.setProperty('--nexus-success', '#059669');

    // --- 2. SINGLE SOURCE OF TRUTH INITIAL STATE ---
    const INITIAL_STATE = {
        stateMachine: 'HEALTHY', // HEALTHY, STORMING, PROCESSING, INCIDENT_ACTIVE, ACKNOWLEDGED, ESCALATED, RESOLVED, OVERRIDDEN
        simulation: {
            isRunning: false,
            scenario: 'DATABASE_FAILURE',
            counts: {
                raw: 1247,
                afterDedup: 743,
                correlated: 143,
                candidates: 17,
                rootCauses: 3,
                noiseReduction: 98.6
            }
        },
        activeIncidentId: 'INC-001',
        incidents: [
            {
                id: 'INC-001',
                title: 'Postgres-Primary Connection Saturation',
                severity: 'critical',
                status: 'active',
                confidence: 0.94,
                rootCause: 'postgres-primary',
                created_at: Date.now() - 900000,
                assignedTo: 'Alex K. (SRE)',
                evidence: [
                    { factor: 'Temporal Precedence', weight: 0.35, score: 0.95, explanation: 'IOPS saturation on `postgres-primary` predates downstream payment alerts by 14.2s.' },
                    { factor: 'Topology Upstream', weight: 0.30, score: 0.92, explanation: '100% of failing downstream services (Payment, Auth, Checkout) share dependency on `postgres-primary`.' },
                    { factor: 'Deployment Correlation', weight: 0.20, score: 0.85, explanation: 'Background auto-vacuum triggered simultaneously with query surge.' },
                    { factor: 'Trace Parent Distance', weight: 0.15, score: 0.88, explanation: 'OpenTelemetry traces identify `postgres-primary` as terminal bottleneck.' }
                ],
                competingHypotheses: [
                    { title: 'Postgres Primary IOPS Saturation', probability: 0.94, explanation: 'Simultaneous vacuum process and query surge exhausted connection pool.' },
                    { title: 'Cross-AZ Network Partition', probability: 0.04, explanation: 'VPC flow logs confirm normal 1.2ms intra-AZ latency.' },
                    { title: 'Bad Release (v2.1.4)', probability: 0.02, explanation: 'No memory leaks detected in APM for release v2.1.4.' }
                ],
                blastRadius: {
                    affectedServices: ['payment-service', 'order-service', 'checkout-api', 'api-gateway'],
                    affectedUsersEst: 12400,
                    revenueImpactPerHr: 48000,
                    regions: ['us-east-1', 'eu-west-1'],
                    slaBreachRiskPct: 85
                }
            },
            {
                id: 'INC-002',
                title: 'Redis Cache Eviction Storm',
                severity: 'high',
                status: 'active',
                confidence: 0.81,
                rootCause: 'redis-cache',
                created_at: Date.now() - 600000,
                assignedTo: 'Unassigned',
                evidence: [
                    { factor: 'Temporal Precedence', weight: 0.35, score: 0.88, explanation: 'Maxmemory policy `volatile-lru` triggered 120k key evictions in 30s.' },
                    { factor: 'Topology Upstream', weight: 0.30, score: 0.82, explanation: 'Session storage cache miss spike causing auth latency.' }
                ],
                competingHypotheses: [
                    { title: 'Redis Memory Eviction Storm', probability: 0.81, explanation: 'Maxmemory limit reached due to unexpired user session tokens.' },
                    { title: 'OOM Host Termination', probability: 0.19, explanation: 'Container memory limit reached.' }
                ],
                blastRadius: {
                    affectedServices: ['auth-service', 'user-profile-db'],
                    affectedUsersEst: 3200,
                    revenueImpactPerHr: 8500,
                    regions: ['us-east-1'],
                    slaBreachRiskPct: 42
                }
            }
        ],
        alerts: [
            { id: 'ALRT-8472', service: 'postgres-primary', severity: 'critical', message: 'FATAL: remaining connection slots are reserved', timestamp: '10:42:15 UTC', dedup: 'correlated', incidentId: 'INC-001', criticalBypass: true },
            { id: 'ALRT-8473', service: 'payment-service', severity: 'high', message: '504 Gateway Timeout connecting to postgres-primary', timestamp: '10:42:29 UTC', dedup: 'correlated', incidentId: 'INC-001' },
            { id: 'ALRT-8474', service: 'checkout-api', severity: 'medium', message: 'HTTP 500 Internal Server Error on POST /v2/checkout', timestamp: '10:42:41 UTC', dedup: 'correlated', incidentId: 'INC-001' }
        ],
        shadowLog: [
            { id: 'ALRT-992-KAFKA-LAG', service: 'kafka-broker-02', reason: 'Expected lag during scheduled compaction job', suppressedAt: '10:42:15 UTC', reinstated: false, actor: 'Alex K. (SRE)' }
        ],
        auditLogs: [
            { id: 'evt-8472', timestamp: '10:42:15 UTC', actor: 'Alex K. (SRE)', action: 'Alert Suppressed', target: 'ALRT-992-KAFKA-LAG', reason: 'Expected lag during scheduled compaction job.', result: 'success' },
            { id: 'evt-8473', timestamp: '10:35:02 UTC', actor: 'Nexus Auto-Tuner', action: 'Rule Created', target: 'RULE-DYN-TH-MEM-04', reason: 'Pattern matched: High mem variance in us-east-1a', result: 'success' },
            { id: 'evt-8474', timestamp: '10:15:44 UTC', actor: 'Maria J. (Lead)', action: 'RC Overridden', target: 'INC-001', reason: 'AI misidentified DB lock; actual issue is network partition.', result: 'success' },
            { id: 'evt-8475', timestamp: '09:55:10 UTC', actor: 'PagerDuty Sync', action: 'Incident Assigned', target: 'INC-001 → Alex K.', reason: 'Escalation policy: Core-Infra-L1', result: 'success' }
        ]
    };

    function getStore() {
        try {
            const saved = localStorage.getItem('NEXUS_STATE');
            if (saved) return JSON.parse(saved);
        } catch (e) { console.error('LocalStorage read error:', e); }
        return INITIAL_STATE;
    }

    function saveStore(state) {
        try {
            localStorage.setItem('NEXUS_STATE', JSON.stringify(state));
            window.dispatchEvent(new CustomEvent('nexusStateChange', { detail: state }));
        } catch (e) { console.error('LocalStorage write error:', e); }
    }

    window.NexusState = getStore();

    // --- 3. REACTION & SIMULATION ENGINE ---
    window.NexusActions = {
        runSimulation: function (scenario = 'DATABASE_FAILURE') {
            console.log(`🚀 Starting Nexus Simulation: ${scenario}`);
            let state = getStore();
            state.stateMachine = 'STORMING';
            state.simulation.isRunning = true;
            state.simulation.scenario = scenario;
            saveStore(state);

            fetch('http://localhost:8000/v1/simulation/start', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ scenario })
            }).catch(() => {});

            let step = 0;
            const interval = setInterval(() => {
                state = getStore();
                step++;
                if (step === 1) {
                    state.stateMachine = 'PROCESSING';
                    state.simulation.counts.raw = 499;
                    state.simulation.counts.afterDedup = 312;
                } else if (step === 2) {
                    state.simulation.counts.raw = 1247;
                    state.simulation.counts.afterDedup = 743;
                    state.simulation.counts.correlated = 143;
                } else if (step === 3) {
                    state.stateMachine = 'INCIDENT_ACTIVE';
                    state.simulation.counts.candidates = 17;
                    state.simulation.counts.rootCauses = 3;
                    state.simulation.counts.noiseReduction = 98.6;
                    state.simulation.isRunning = false;
                    clearInterval(interval);
                    alert('⚡ [NEXUS ACTIVATION COMPLETE]\n\n1,247 Raw Alerts → 743 Unique → 143 Correlated → 17 Candidates → 3 Root Causes\n\nPrimary Incident: INC-001 (Postgres-Primary Saturation - 94% Confidence)');
                }
                saveStore(state);
            }, 700);
        },

        fastReveal: function () {
            let state = getStore();
            state.stateMachine = 'INCIDENT_ACTIVE';
            state.simulation.isRunning = false;
            state.simulation.counts = { raw: 1247, afterDedup: 743, correlated: 143, candidates: 17, rootCauses: 3, noiseReduction: 98.6 };
            saveStore(state);
            alert('⏩ Fast Reveal Activated! System populated with incident INC-001 (94% confidence) & INC-002 (81% confidence).');
        },

        resetSimulation: function () {
            let state = INITIAL_STATE;
            state.stateMachine = 'HEALTHY';
            state.simulation.counts = { raw: 0, afterDedup: 0, correlated: 0, candidates: 0, rootCauses: 0, noiseReduction: 98.6 };
            saveStore(state);
            alert('🔄 NEXUS System Reset! Status: ALL SYSTEMS NOMINAL (0 Active Incidents).');
        },

        acknowledgeIncident: function (incidentId) {
            let state = getStore();
            const inc = state.incidents.find(i => i.id === incidentId);
            if (inc) {
                inc.status = 'acknowledged';
                state.stateMachine = 'ACKNOWLEDGED';
                state.auditLogs.unshift({
                    id: `evt-${Date.now()}`,
                    timestamp: new Date().toLocaleTimeString() + ' UTC',
                    actor: 'Alex K. (SRE)',
                    action: 'Incident Acknowledged',
                    target: incidentId,
                    reason: 'Operator acknowledged incident triage',
                    result: 'success'
                });
                saveStore(state);
                fetch(`http://localhost:8000/v1/incidents/${incidentId}/acknowledge`, { method: 'POST' }).catch(() => {});
                alert(`✅ Incident ${incidentId} Acknowledged! State updated to ACKNOWLEDGED.`);
            }
        },

        assignIncident: function (incidentId, assignee) {
            let state = getStore();
            const inc = state.incidents.find(i => i.id === incidentId);
            if (inc) {
                inc.assignedTo = assignee;
                state.auditLogs.unshift({
                    id: `evt-${Date.now()}`,
                    timestamp: new Date().toLocaleTimeString() + ' UTC',
                    actor: 'System Router',
                    action: 'Incident Assigned',
                    target: `${incidentId} → ${assignee}`,
                    reason: 'Assigned via Incident Command Panel',
                    result: 'success'
                });
                saveStore(state);
                alert(`👤 Incident ${incidentId} assigned to ${assignee}!`);
            }
        },

        resolveIncident: function (incidentId) {
            let state = getStore();
            const inc = state.incidents.find(i => i.id === incidentId);
            if (inc) {
                inc.status = 'resolved';
                state.stateMachine = 'RESOLVED';
                state.auditLogs.unshift({
                    id: `evt-${Date.now()}`,
                    timestamp: new Date().toLocaleTimeString() + ' UTC',
                    actor: 'Alex K. (SRE)',
                    action: 'Incident Resolved',
                    target: incidentId,
                    reason: 'DB Connection pool failover & query flush complete.',
                    result: 'success'
                });
                saveStore(state);
                alert(`🎉 Incident ${incidentId} RESOLVED! System returned to healthy status.`);
            }
        },

        overrideRCA: function (incidentId, newRootCause, reason) {
            let state = getStore();
            const inc = state.incidents.find(i => i.id === incidentId);
            if (inc) {
                inc.rootCause = newRootCause;
                inc.confidence = 0.15;
                state.stateMachine = 'OVERRIDDEN';
                state.auditLogs.unshift({
                    id: `evt-${Date.now()}`,
                    timestamp: new Date().toLocaleTimeString() + ' UTC',
                    actor: 'Maria J. (Lead)',
                    action: 'RC Overridden',
                    target: incidentId,
                    reason: `Override root cause to \`${newRootCause}\`: ${reason}`,
                    result: 'success'
                });
                saveStore(state);
                alert(`⚠️ Root Cause overridden to ${newRootCause}. System audit log created.`);
            }
        },

        reinstateAlert: function (alertId) {
            let state = getStore();
            const item = state.shadowLog.find(s => s.id === alertId);
            if (item) {
                item.reinstated = true;
                state.auditLogs.unshift({
                    id: `evt-${Date.now()}`,
                    timestamp: new Date().toLocaleTimeString() + ' UTC',
                    actor: 'Alex K. (SRE)',
                    action: 'Alert Reinstated',
                    target: alertId,
                    reason: 'Manual operator reinstatement from Shadow Log',
                    result: 'success'
                });
                saveStore(state);
                alert(`🔄 Alert ${alertId} reinstated into telemetry stream! Audit log updated.`);
            }
        }
    };

    // --- 4. AUTO-WIRE SIDEBAR NAVIGATION ROUTING ---
    document.addEventListener('DOMContentLoaded', function () {
        const currentPath = window.location.pathname.split('/').pop() || 'index.html';
        const navLinks = document.querySelectorAll('aside nav a');
        navLinks.forEach(link => {
            const href = link.getAttribute('href');
            if (href && href.includes(currentPath)) {
                link.classList.add('bg-primary', 'text-on-primary', 'rounded-lg');
                link.setAttribute('aria-current', 'page');
            }
        });
    });

})();
