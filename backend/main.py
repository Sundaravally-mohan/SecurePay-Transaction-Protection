from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from typing import Optional, Literal
from datetime import datetime, timedelta
import sqlite3
import json
import math
import os
import uuid
import hashlib
import secrets


# =========================================================
# CONFIGURATION
# =========================================================

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.join(BASE_DIR, "data")
DB_PATH = os.path.join(DATA_DIR, "transactions.db")

os.makedirs(DATA_DIR, exist_ok=True)

VERIFY_THRESHOLD = 30
HOLD_THRESHOLD = 60
BLOCK_THRESHOLD = 80

NETWORK_WINDOW_MINUTES = 30

MODEL_VERSION = "EXPLAINABLE-RISK-V1"


# =========================================================
# APPLICATION
# =========================================================

app = FastAPI(
    title="SecurePay Transaction Security",
    description="Explainable Risk-Adaptive Transaction Protection Platform",
    version="2.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# =========================================================
# STARTUP
# =========================================================

@app.on_event("startup")
def startup():
    init_database()

    print()
    print("=" * 65)
    print("SecurePay Transaction Security")
    print("=" * 65)
    print("Single-file security backend")
    print("Authentication: DISABLED")
    print("Transaction monitoring: ENABLED")
    print("Risk scoring: ENABLED")
    print("Explainable analysis: ENABLED")
    print("Adaptive decisions: ENABLED")
    print("Temporal analysis: ENABLED")
    print("Network analysis: ENABLED")
    print("Human investigation: ENABLED")
    print("Transaction lifecycle: ENABLED")
    print("Customer verification simulation: ENABLED")
    print("Security case routing: ENABLED")
    print("Analyst resolution workflow: ENABLED")
    print("Recovery workflow: ENABLED")
    print("=" * 65)
    print()


# =========================================================
# DATABASE
# =========================================================

def get_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_database():
    conn = get_connection()

    conn.execute("""
        CREATE TABLE IF NOT EXISTS transactions (
            id TEXT PRIMARY KEY,
            sender_id TEXT,
            receiver_id TEXT,
            amount REAL NOT NULL,
            device_id TEXT,
            location TEXT,
            timestamp TEXT NOT NULL,

            new_device INTEGER DEFAULT 0,
            new_beneficiary INTEGER DEFAULT 0,
            frequency INTEGER DEFAULT 1,

            account_age_days INTEGER DEFAULT 365,
            unique_recipients_24h INTEGER DEFAULT 1,
            unique_senders_24h INTEGER DEFAULT 1,

            risk_score INTEGER NOT NULL,
            ml_probability REAL DEFAULT 0,
            rule_risk INTEGER DEFAULT 0,
            behaviour_risk INTEGER DEFAULT 0,
            network_risk INTEGER DEFAULT 0,
            temporal_risk INTEGER DEFAULT 0,

            risk_level TEXT NOT NULL,
            action TEXT NOT NULL,

            reasons TEXT,
            model_version TEXT,

            created_at TEXT NOT NULL
        )
    """)

    conn.execute("""
        CREATE TABLE IF NOT EXISTS activity (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            transaction_id TEXT,
            action TEXT,
            message TEXT,
            timestamp TEXT NOT NULL
        )
    """)

    # -----------------------------------------------------
    # HUMAN INVESTIGATION
    # -----------------------------------------------------

    conn.execute("""
        CREATE TABLE IF NOT EXISTS investigations (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            transaction_id TEXT NOT NULL,
            human_decision TEXT NOT NULL,
            analyst TEXT DEFAULT 'Security Analyst',
            notes TEXT DEFAULT '',
            timestamp TEXT NOT NULL
        )
    """)

    # -----------------------------------------------------
    # RECOVERY WORKFLOW
    # -----------------------------------------------------

    conn.execute("""
        CREATE TABLE IF NOT EXISTS recoveries (
            transaction_id TEXT PRIMARY KEY,
            eligible INTEGER DEFAULT 0,
            status TEXT DEFAULT 'NOT_ELIGIBLE',
            amount REAL DEFAULT 0,
            initiated_at TEXT,
            completed_at TEXT,
            updated_at TEXT NOT NULL
        )
    """)

    # -----------------------------------------------------
    # TRANSACTION CONTROL / SECURITY CASES
    # Kept separate from the immutable AI risk assessment.
    # -----------------------------------------------------

    conn.execute("""
        CREATE TABLE IF NOT EXISTS transaction_controls (
            transaction_id TEXT PRIMARY KEY,
            transaction_status TEXT NOT NULL,
            verification_status TEXT DEFAULT 'NOT_REQUIRED',
            verification_attempts INTEGER DEFAULT 0,
            analyst_action TEXT,
            analyst_action_by TEXT,
            analyst_notes TEXT DEFAULT '',
            updated_at TEXT NOT NULL
        )
    """)

    conn.execute("""
        CREATE TABLE IF NOT EXISTS security_cases (
            id TEXT PRIMARY KEY,
            transaction_id TEXT NOT NULL UNIQUE,
            priority TEXT NOT NULL,
            status TEXT NOT NULL DEFAULT 'OPEN',
            assigned_to TEXT DEFAULT 'Security Operations',
            resolution TEXT,
            created_at TEXT NOT NULL,
            updated_at TEXT NOT NULL
        )
    """)

    conn.execute("""
        CREATE TABLE IF NOT EXISTS verification_challenges (
            transaction_id TEXT PRIMARY KEY,
            code_hash TEXT NOT NULL,
            expires_at TEXT NOT NULL,
            attempts INTEGER DEFAULT 0,
            used INTEGER DEFAULT 0,
            created_at TEXT NOT NULL
        )
    """)

    conn.execute("""
        CREATE TABLE IF NOT EXISTS customer_security_prompts (
            id TEXT PRIMARY KEY,
            transaction_id TEXT NOT NULL,
            sender_id TEXT NOT NULL,
            amount REAL NOT NULL,
            customer_message TEXT NOT NULL,
            status TEXT NOT NULL DEFAULT 'PENDING',
            created_at TEXT NOT NULL,
            acknowledged_at TEXT
        )
    """)

    # Backfill lifecycle records for transactions created by older versions.
    legacy_rows = conn.execute("""
        SELECT id, action, created_at FROM transactions
    """).fetchall()
    for legacy in legacy_rows:
        legacy_action = legacy["action"]
        if legacy_action == "ALLOW":
            legacy_status, legacy_verification = "APPROVED", "NOT_REQUIRED"
        elif legacy_action == "VERIFY":
            legacy_status, legacy_verification = "LEGACY_REQUIRES_REANALYSIS", "LEGACY"
        elif legacy_action == "HOLD":
            legacy_status, legacy_verification = "ON_HOLD", "NOT_REQUIRED"
        else:
            legacy_status, legacy_verification = "BLOCKED", "NOT_REQUIRED"

        legacy_timestamp = legacy["created_at"] or datetime.utcnow().isoformat(timespec="seconds")
        conn.execute("""
            INSERT OR IGNORE INTO transaction_controls (
                transaction_id, transaction_status,
                verification_status, verification_attempts, updated_at
            )
            VALUES (?, ?, ?, 0, ?)
        """, (
            legacy["id"], legacy_status,
            legacy_verification, legacy_timestamp
        ))

        if legacy_action in ("HOLD", "BLOCK"):
            priority = "CRITICAL" if legacy_action == "BLOCK" else "HIGH"
            legacy_case_status = "PRIORITY_ESCALATION" if legacy_action == "BLOCK" else "OPEN"
            conn.execute("""
                INSERT OR IGNORE INTO security_cases (
                    id, transaction_id, priority, status,
                    assigned_to, created_at, updated_at
                )
                VALUES (?, ?, ?, ?, 'Security Operations', ?, ?)
            """, (
                f"CASE-LEGACY-{legacy['id']}", legacy["id"],
                priority, legacy_case_status,
                legacy_timestamp, legacy_timestamp
            ))

    conn.commit()
    conn.close()


# =========================================================
# SCHEMAS
# =========================================================

class TransactionRequest(BaseModel):
    id: Optional[str] = None
    amount: float = Field(gt=0)

    sender_id: Optional[str] = "USER-001"
    receiver_id: Optional[str] = "RECIPIENT-001"

    device_id: Optional[str] = "DEVICE-001"
    location: Optional[str] = "Unknown"

    new_device: bool = False
    new_beneficiary: bool = False

    frequency: int = Field(default=1, ge=1)

    account_age_days: int = Field(
        default=365,
        ge=0
    )

    unique_recipients_24h: int = Field(
        default=1,
        ge=0
    )

    unique_senders_24h: int = Field(
        default=1,
        ge=0
    )


class InvestigationFeedback(BaseModel):
    human_decision: Literal[
        "GENUINE",
        "MULE NETWORK",
        "FRAUD NETWORK",
        "UNCERTAIN"
    ]

    notes: str = Field(
        default="",
        max_length=5000
    )

    analyst: str = Field(
        default="Security Analyst",
        max_length=200
    )


class RecoveryRequest(BaseModel):
    action: Literal[
        "INITIATE",
        "COMPLETE"
    ]


class VerificationRequest(BaseModel):
    verification_code: str = Field(min_length=6, max_length=6)


class AnalystResolution(BaseModel):
    action: Literal["RELEASE", "REJECT", "ESCALATE"]
    analyst: str = Field(default="Security Analyst", max_length=200)
    notes: str = Field(default="", max_length=5000)


class CustomerSecurityPromptRequest(BaseModel):
    transaction_id: str = Field(min_length=1, max_length=200)
    customer_message: str = Field(default="Our security team needs you to confirm this payment request.", max_length=1000)


class CustomerPromptAcknowledgement(BaseModel):
    acknowledged: bool = True


# =========================================================
# UTILITY
# =========================================================

def utc_now():
    return datetime.utcnow().isoformat(timespec="seconds")


def clamp(value, minimum, maximum):
    return max(minimum, min(value, maximum))


def amount_risk(amount):
    if amount < 5000:
        return 0

    if amount < 10000:
        return 8

    if amount < 25000:
        return 15

    if amount < 50000:
        return 25

    if amount < 100000:
        return 35

    if amount < 250000:
        return 45

    return 55


# =========================================================
# TEMPORAL / NETWORK ANALYSIS
# =========================================================

def analyze_network(transaction):
    """
    Analyses recent historical transactions.

    The prototype identifies:
    - fan-in
    - fan-out
    - shared device activity
    - rapid transaction chains
    - connected accounts
    """

    conn = get_connection()

    cutoff = (
        datetime.utcnow()
        - timedelta(minutes=NETWORK_WINDOW_MINUTES)
    ).isoformat(timespec="seconds")

    rows = conn.execute("""
        SELECT *
        FROM transactions
        WHERE created_at >= ?
        ORDER BY created_at DESC
    """, (cutoff,)).fetchall()

    conn.close()

    sender = transaction.sender_id
    receiver = transaction.receiver_id
    device = transaction.device_id

    fan_out = 0
    fan_in = 0
    shared_device_accounts = 0
    rapid_chain = False

    for row in rows:

        if row["sender_id"] == sender:
            fan_out += 1

        if row["receiver_id"] == receiver:
            fan_in += 1

        if (
            device
            and row["device_id"]
            and row["device_id"] == device
        ):
            shared_device_accounts += 1

        if row["sender_id"] == sender:

            previous_time = datetime.fromisoformat(
                row["created_at"]
            )

            current_time = datetime.utcnow()

            difference = (
                current_time - previous_time
            ).total_seconds()

            if (
                0 <= difference <= 300
                and row["id"] != transaction.id
            ):
                rapid_chain = True

    network_risk = 0
    reasons = []

    if fan_in >= 3:
        network_risk += 20

        reasons.append(
            "Multiple recent transactions are associated with the same receiving endpoint."
        )

    if fan_out >= 3:
        network_risk += 20

        reasons.append(
            "The account shows unusually frequent outgoing transaction activity."
        )

    if shared_device_accounts >= 2:
        network_risk += 15

        reasons.append(
            "The transaction is associated with a device seen across multiple recent accounts."
        )

    if rapid_chain:
        network_risk += 30

        reasons.append(
            "A rapid transaction chain pattern was detected within the recent activity window."
        )

    network_risk = clamp(
        network_risk,
        0,
        100
    )

    return {
        "fan_in": fan_in,
        "fan_out": fan_out,
        "shared_device_accounts": shared_device_accounts,
        "rapid_chain": rapid_chain,
        "network_risk": network_risk,
        "reasons": reasons,
    }


# =========================================================
# BEHAVIOURAL ANALYSIS
# =========================================================

def calculate_behaviour_risk(transaction):

    score = 0
    reasons = []

    if transaction.new_device:

        score += 20

        reasons.append(
            "Transaction originated from a new or previously unseen device."
        )

    if transaction.new_beneficiary:

        score += 20

        reasons.append(
            "Transaction is being sent to a new beneficiary."
        )

    if transaction.frequency >= 4:

        score += 20

        reasons.append(
            "Transaction frequency is higher than the normal baseline."
        )

    if transaction.frequency >= 6:

        score += 10

        reasons.append(
            "Multiple transactions were attempted within a short period."
        )

    if transaction.unique_recipients_24h >= 4:

        score += 15

        reasons.append(
            "Multiple unique recipients were observed within 24 hours."
        )

    if transaction.unique_senders_24h >= 4:

        score += 15

        reasons.append(
            "Multiple unique senders were associated with the account within 24 hours."
        )

    return clamp(score, 0, 100), reasons


# =========================================================
# RULE ENGINE
# =========================================================

def calculate_rule_risk(transaction):

    score = 0
    reasons = []

    amount_score = amount_risk(
        transaction.amount
    )

    if amount_score > 0:

        score += amount_score

        if transaction.amount >= 50000:

            reasons.append(
                "Transaction amount is significantly higher than a typical low-risk payment."
            )

        elif transaction.amount >= 25000:

            reasons.append(
                "Transaction amount is elevated and requires additional risk consideration."
            )

    if transaction.new_device:
        score += 10

    if transaction.new_beneficiary:
        score += 10

    if (
        transaction.new_device
        and transaction.new_beneficiary
    ):

        score += 10

        reasons.append(
            "New device and new beneficiary occur together."
        )

    if (
        transaction.account_age_days < 30
        and transaction.amount >= 25000
    ):

        score += 20

        reasons.append(
            "Large transaction detected on a relatively new account."
        )

    return clamp(score, 0, 100), reasons


# =========================================================
# TEMPORAL RISK
# =========================================================

def calculate_temporal_risk(transaction):

    score = 0
    reasons = []

    now = datetime.utcnow()
    hour = now.hour

    if hour >= 23 or hour < 5:

        score += 10

        reasons.append(
            "Transaction occurred during a low-activity time window."
        )

    if transaction.frequency >= 5:

        score += 20

        reasons.append(
            "High transaction velocity increases temporal risk."
        )

    return clamp(score, 0, 100), reasons


# =========================================================
# ML-STYLE PROBABILITY MODEL
# =========================================================

def sigmoid(x):

    try:
        return 1 / (1 + math.exp(-x))

    except OverflowError:

        return 1.0 if x > 0 else 0.0


def calculate_model_probability(
    transaction,
    rule_risk,
    behaviour_risk,
    network_risk,
    temporal_risk,
):

    """
    Lightweight deterministic prototype model.

    This is a prototype risk model, not a production-trained
    machine-learning model.
    """

    x = -3.2

    x += 0.018 * rule_risk
    x += 0.020 * behaviour_risk
    x += 0.025 * network_risk
    x += 0.015 * temporal_risk

    if transaction.amount >= 50000:
        x += 0.45

    if transaction.new_device:
        x += 0.35

    if transaction.new_beneficiary:
        x += 0.35

    if transaction.frequency >= 4:
        x += 0.40

    if (
        transaction.new_device
        and transaction.new_beneficiary
    ):
        x += 0.40

    probability = sigmoid(x)

    return round(
        probability,
        4
    )


# =========================================================
# RISK ENGINE
# =========================================================

def analyze_transaction(transaction):

    network = analyze_network(
        transaction
    )

    rule_risk, rule_reasons = (
        calculate_rule_risk(transaction)
    )

    behaviour_risk, behaviour_reasons = (
        calculate_behaviour_risk(transaction)
    )

    temporal_risk, temporal_reasons = (
        calculate_temporal_risk(transaction)
    )

    network_risk = network["network_risk"]

    ml_probability = calculate_model_probability(
        transaction,
        rule_risk,
        behaviour_risk,
        network_risk,
        temporal_risk,
    )

    evidence_score = (
        0.30 * rule_risk
        + 0.25 * behaviour_risk
        + 0.25 * network_risk
        + 0.20 * temporal_risk
    )

    final_score = (
        0.45 * (ml_probability * 100)
        + 0.55 * evidence_score
    )

    if network["rapid_chain"]:
        final_score = max(
            final_score,
            80
        )

    if (
        network["fan_in"] >= 3
        and network["fan_out"] >= 2
    ):
        final_score = max(
            final_score,
            72
        )

    final_score = int(
        round(
            clamp(
                final_score,
                0,
                100
            )
        )
    )

    reasons = []

    reasons.extend(
        rule_reasons
    )

    reasons.extend(
        behaviour_reasons
    )

    reasons.extend(
        temporal_reasons
    )

    reasons.extend(
        network["reasons"]
    )

    unique_reasons = []

    for reason in reasons:

        if reason not in unique_reasons:
            unique_reasons.append(reason)

    if final_score < VERIFY_THRESHOLD:

        risk_level = "LOW"
        action = "ALLOW"

    elif final_score < HOLD_THRESHOLD:

        risk_level = "MEDIUM"
        action = "VERIFY"

    elif final_score < BLOCK_THRESHOLD:

        risk_level = "HIGH"
        action = "HOLD"

    else:

        risk_level = "CRITICAL"
        action = "BLOCK"

    if not unique_reasons:

        unique_reasons.append(
            "No significant abnormal transaction signals were detected."
        )

    return {
        "risk_score": final_score,
        "ml_probability": ml_probability,
        "rule_score": rule_risk,
        "behaviour_score": behaviour_risk,
        "network_score": network_risk,
        "temporal_score": temporal_risk,
        "risk_level": risk_level,
        "action": action,
        "reasons": unique_reasons,
        "network": network,
        "model_version": MODEL_VERSION,
    }


# =========================================================
# TRANSACTION LIFECYCLE / CASE MANAGEMENT
# =========================================================

def _verification_hash(code):
    return hashlib.sha256(code.encode("utf-8")).hexdigest()


def initialize_transaction_control(transaction_id, risk_level, action, amount):
    timestamp = utc_now()

    status_by_action = {
        "ALLOW": "APPROVED",
        "VERIFY": "VERIFICATION_REQUIRED",
        "HOLD": "ON_HOLD",
        "BLOCK": "BLOCKED",
    }
    transaction_status = status_by_action.get(action, "PENDING")
    verification_status = (
        "REQUIRED" if action == "VERIFY" else "NOT_REQUIRED"
    )

    demo_code = None
    conn = get_connection()

    conn.execute("""
        INSERT OR REPLACE INTO transaction_controls (
            transaction_id, transaction_status,
            verification_status, verification_attempts,
            analyst_action, analyst_action_by, analyst_notes, updated_at
        )
        VALUES (?, ?, ?, 0, NULL, NULL, '', ?)
    """, (
        transaction_id, transaction_status,
        verification_status, timestamp
    ))

    if action == "VERIFY":
        # Prototype-only challenge. The code is returned to the demo UI;
        # production must deliver it through an independent trusted channel.
        demo_code = f"{secrets.randbelow(1000000):06d}"
        expires_at = (
            datetime.utcnow() + timedelta(minutes=5)
        ).isoformat(timespec="seconds")

        conn.execute("""
            INSERT OR REPLACE INTO verification_challenges (
                transaction_id, code_hash, expires_at,
                attempts, used, created_at
            )
            VALUES (?, ?, ?, 0, 0, ?)
        """, (
            transaction_id, _verification_hash(demo_code),
            expires_at, timestamp
        ))

        conn.execute("""
            INSERT INTO activity (transaction_id, action, message, timestamp)
            VALUES (?, ?, ?, ?)
        """, (
            transaction_id, "VERIFICATION_REQUIRED",
            "Medium-risk transaction requires additional customer verification.",
            timestamp
        ))

    elif action == "HOLD" or action == "BLOCK":
        priority = "CRITICAL" if action == "BLOCK" else "HIGH"
        case_id = f"CASE-{uuid.uuid4().hex[:10].upper()}"
        case_status = "OPEN" if action == "HOLD" else "PRIORITY_ESCALATION"

        conn.execute("""
            INSERT OR IGNORE INTO security_cases (
                id, transaction_id, priority, status,
                assigned_to, created_at, updated_at
            )
            VALUES (?, ?, ?, ?, 'Security Operations', ?, ?)
        """, (
            case_id, transaction_id, priority, case_status,
            timestamp, timestamp
        ))

        conn.execute("""
            INSERT INTO activity (transaction_id, action, message, timestamp)
            VALUES (?, ?, ?, ?)
        """, (
            transaction_id,
            "SECURITY_CASE_CREATED",
            (
                f"{priority} security case created and routed to the "
                f"company security console. Transaction remains {transaction_status}."
            ),
            timestamp
        ))

    else:
        conn.execute("""
            INSERT INTO activity (transaction_id, action, message, timestamp)
            VALUES (?, ?, ?, ?)
        """, (
            transaction_id, "TRANSACTION_APPROVED",
            "Low-risk transaction passed security checks in prototype simulation.",
            timestamp
        ))

    conn.commit()
    conn.close()
    return demo_code


def get_transaction_control(transaction_id):
    conn = get_connection()

    control = conn.execute("""
        SELECT * FROM transaction_controls WHERE transaction_id = ?
    """, (transaction_id,)).fetchone()

    case = conn.execute("""
        SELECT * FROM security_cases WHERE transaction_id = ?
    """, (transaction_id,)).fetchone()

    conn.close()

    return {
        "transaction_status": control["transaction_status"] if control else "PENDING",
        "verification_status": control["verification_status"] if control else "NOT_REQUIRED",
        "verification_attempts": control["verification_attempts"] if control else 0,
        "analyst_action": control["analyst_action"] if control else None,
        "analyst_action_by": control["analyst_action_by"] if control else None,
        "analyst_notes": control["analyst_notes"] if control else "",
        "control_updated_at": control["updated_at"] if control else None,
        "security_case": dict(case) if case else None,
    }


# =========================================================
# SAVE TRANSACTION
# =========================================================

def save_transaction(
    transaction,
    analysis
):

    transaction_id = (
        transaction.id
        or f"TXN-{uuid.uuid4().hex[:10].upper()}"
    )

    created_at = utc_now()

    conn = get_connection()

    conn.execute("""
        INSERT INTO transactions (
            id,
            sender_id,
            receiver_id,
            amount,
            device_id,
            location,
            timestamp,
            new_device,
            new_beneficiary,
            frequency,
            account_age_days,
            unique_recipients_24h,
            unique_senders_24h,
            risk_score,
            ml_probability,
            rule_risk,
            behaviour_risk,
            network_risk,
            temporal_risk,
            risk_level,
            action,
            reasons,
            model_version,
            created_at
        )
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, (
        transaction_id,
        transaction.sender_id,
        transaction.receiver_id,
        transaction.amount,
        transaction.device_id,
        transaction.location,
        created_at,
        int(transaction.new_device),
        int(transaction.new_beneficiary),
        transaction.frequency,
        transaction.account_age_days,
        transaction.unique_recipients_24h,
        transaction.unique_senders_24h,
        analysis["risk_score"],
        analysis["ml_probability"],
        analysis["rule_score"],
        analysis["behaviour_score"],
        analysis["network_score"],
        analysis["temporal_score"],
        analysis["risk_level"],
        analysis["action"],
        json.dumps(
            analysis["reasons"]
        ),
        analysis["model_version"],
        created_at,
    ))

    conn.execute("""
        INSERT INTO activity (
            transaction_id,
            action,
            message,
            timestamp
        )
        VALUES (?, ?, ?, ?)
    """, (
        transaction_id,
        analysis["action"],
        (
            f"{analysis['risk_level']} risk transaction "
            f"classified as {analysis['action']}."
        ),
        created_at,
    ))

    conn.commit()
    conn.close()

    return transaction_id


# =========================================================
# FORMAT TRANSACTION
# =========================================================

def format_transaction(row):

    data = dict(row)

    try:

        data["reasons"] = json.loads(
            data.get("reasons") or "[]"
        )

    except Exception:

        data["reasons"] = []

    data["new_device"] = bool(
        data["new_device"]
    )

    data["new_beneficiary"] = bool(
        data["new_beneficiary"]
    )

    data["timestamp"] = data["created_at"]
    data.update(get_transaction_control(data["id"]))

    return data


# =========================================================
# INVESTIGATION: TEMPORAL ANALYSIS
# =========================================================

def build_temporal_pattern(
    transaction
):

    transaction_time = datetime.fromisoformat(
        transaction["created_at"]
    )

    start_time = (
        transaction_time
        - timedelta(
            minutes=NETWORK_WINDOW_MINUTES
        )
    ).isoformat(timespec="seconds")

    conn = get_connection()

    rows = conn.execute("""
        SELECT *
        FROM transactions
        WHERE created_at >= ?
        AND created_at <= ?
        ORDER BY created_at ASC
    """, (
        start_time,
        transaction["created_at"],
    )).fetchall()

    conn.close()

    intervals = []

    previous_time = None

    for row in rows:

        current_time = datetime.fromisoformat(
            row["created_at"]
        )

        if previous_time is not None:

            difference = (
                current_time - previous_time
            ).total_seconds()

            intervals.append(
                int(difference)
            )

        previous_time = current_time

    rapid_transactions = sum(
        1
        for value in intervals
        if value <= 300
    )

    return {
        "window_minutes": NETWORK_WINDOW_MINUTES,
        "transactions_in_window": len(rows),
        "rapid_transactions": rapid_transactions,
        "intervals_seconds": intervals,
        "rapid_pattern": rapid_transactions >= 2,
        "description": (
            "Rapid transaction activity detected."
            if rapid_transactions >= 2
            else
            "No significant rapid transaction sequence detected."
        ),
    }


# =========================================================
# INVESTIGATION: NETWORK GRAPH
# =========================================================

def build_network_graph(
    transaction
):

    transaction_time = datetime.fromisoformat(
        transaction["created_at"]
    )

    start_time = (
        transaction_time
        - timedelta(
            minutes=NETWORK_WINDOW_MINUTES
        )
    ).isoformat(timespec="seconds")

    conn = get_connection()

    rows = conn.execute("""
        SELECT *
        FROM transactions
        WHERE created_at >= ?
        AND created_at <= ?
        ORDER BY created_at ASC
    """, (
        start_time,
        transaction["created_at"],
    )).fetchall()

    conn.close()

    nodes = {}
    edges = []

    def add_account(
        account_id,
        risk_score=0,
        transaction_count=0
    ):

        if not account_id:
            return

        if account_id not in nodes:

            nodes[account_id] = {
                "id": account_id,
                "type": "account",
                "risk_score": risk_score,
                "transaction_count": transaction_count,
            }

        else:

            nodes[account_id]["risk_score"] = max(
                nodes[account_id]["risk_score"],
                risk_score
            )

            nodes[account_id]["transaction_count"] += (
                transaction_count
            )

    for row in rows:

        sender = row["sender_id"]
        receiver = row["receiver_id"]

        add_account(
            sender,
            row["risk_score"],
            1
        )

        add_account(
            receiver,
            row["risk_score"],
            1
        )

        edges.append({
            "id": row["id"],
            "source": sender,
            "target": receiver,
            "amount": row["amount"],
            "timestamp": row["created_at"],
            "risk_score": row["risk_score"],
            "risk_level": row["risk_level"],
            "is_target": (
                row["id"] == transaction["id"]
            ),
        })

    # Always make sure the investigated transaction appears.
    add_account(
        transaction["sender_id"],
        transaction["risk_score"],
        1
    )

    add_account(
        transaction["receiver_id"],
        transaction["risk_score"],
        1
    )

    target_node_ids = {
        transaction["sender_id"],
        transaction["receiver_id"],
    }

    for node_id in target_node_ids:

        if node_id in nodes:

            nodes[node_id]["is_target"] = True

    return {
        "nodes": list(
            nodes.values()
        ),
        "edges": edges,
        "node_count": len(nodes),
        "edge_count": len(edges),
    }


# =========================================================
# INVESTIGATION: AI RECOMMENDATION
# =========================================================

def build_ai_recommendation(
    transaction,
    temporal,
    network
):

    risk_score = transaction["risk_score"]
    action = transaction["action"]
    risk_level = transaction["risk_level"]

    if risk_level == "CRITICAL":

        recommendation = (
            "BLOCK / SECURITY INVESTIGATION"
        )

    elif risk_level == "HIGH":

        recommendation = (
            "HOLD / SECURITY INVESTIGATION"
        )

    elif risk_level == "MEDIUM":

        recommendation = (
            "VERIFY CUSTOMER / CONTINUE MONITORING"
        )

    else:

        recommendation = (
            "ALLOW / CONTINUE MONITORING"
        )

    evidence = []

    if network["node_count"] >= 3:

        evidence.append(
            "Multiple connected account entities are present in the investigation window."
        )

    if temporal["rapid_pattern"]:

        evidence.append(
            "Rapid transaction timing increases investigation priority."
        )

    if transaction["network_risk"] >= 50:

        evidence.append(
            "Elevated network risk indicates suspicious transaction connectivity."
        )

    if transaction["behaviour_risk"] >= 50:

        evidence.append(
            "Behavioural deviation is materially elevated."
        )

    if not evidence:

        evidence.append(
            "No strong network or temporal escalation evidence was identified."
        )

    return {
        "risk_score": risk_score,
        "risk_level": risk_level,
        "action": action,
        "recommendation": recommendation,
        "evidence": evidence,
        "model_version": transaction["model_version"],
        "note": (
            "AI identifies and prioritizes suspicious patterns. "
            "It does not independently establish that an account is fraudulent."
        ),
    }


# =========================================================
# INVESTIGATION HELPERS
# =========================================================

def get_transaction_row(
    transaction_id
):

    conn = get_connection()

    row = conn.execute("""
        SELECT *
        FROM transactions
        WHERE id = ?
    """, (
        transaction_id,
    )).fetchone()

    conn.close()

    return row


def get_latest_feedback(
    transaction_id
):

    conn = get_connection()

    row = conn.execute("""
        SELECT *
        FROM investigations
        WHERE transaction_id = ?
        ORDER BY timestamp DESC
        LIMIT 1
    """, (
        transaction_id,
    )).fetchone()

    conn.close()

    if not row:
        return None

    return dict(row)


def get_recovery(
    transaction_id
):

    conn = get_connection()

    row = conn.execute("""
        SELECT *
        FROM recoveries
        WHERE transaction_id = ?
    """, (
        transaction_id,
    )).fetchone()

    conn.close()

    if not row:
        return None

    data = dict(row)

    data["eligible"] = bool(
        data["eligible"]
    )

    return data


# =========================================================
# API ROUTES
# =========================================================

@app.get("/")
def root():

    return {
        "name": "SecurePay Transaction Security",
        "status": "operational",
        "authentication": False,
        "architecture": "single-file",
        "version": "2.0.0",
    }


@app.get("/health")
def health():

    return {
        "status": "ok",
        "service": "transaction-security",
        "authentication": "disabled",
    }


# =========================================================
# TRANSACTION ANALYSIS
# =========================================================

@app.post("/analyze")
def analyze(
    transaction: TransactionRequest
):

    analysis = analyze_transaction(
        transaction
    )

    transaction_id = save_transaction(
        transaction,
        analysis
    )

    demo_verification_code = initialize_transaction_control(
        transaction_id,
        analysis["risk_level"],
        analysis["action"],
        transaction.amount
    )
    control = get_transaction_control(transaction_id)

    return {
        "id": transaction_id,
        "amount": transaction.amount,
        "risk_score": analysis["risk_score"],
        "ml_probability": analysis["ml_probability"],
        "rule_score": analysis["rule_score"],
        "behaviour_score": analysis["behaviour_score"],
        "network_score": analysis["network_score"],
        "temporal_score": analysis["temporal_score"],
        "risk_level": analysis["risk_level"],
        "action": analysis["action"],
        "reasons": analysis["reasons"],
        "network": analysis["network"],
        "model_version": analysis["model_version"],
        "transaction_status": control["transaction_status"],
        "verification_status": control["verification_status"],
        "security_case": control["security_case"],
        "verification_demo_code": demo_verification_code,
        "prototype_notice": (
            "Transaction decisions are simulated. Actual payment "
            "authorisation requires an authorised payment integration."
        ),
    }


# =========================================================
# TRANSACTION MONITORING
# =========================================================

@app.get("/transactions")
def transactions(
    limit: int = 100
):

    limit = clamp(
        int(limit),
        1,
        500
    )

    conn = get_connection()

    rows = conn.execute("""
        SELECT *
        FROM transactions
        ORDER BY created_at DESC
        LIMIT ?
    """, (
        limit,
    )).fetchall()

    conn.close()

    return [
        format_transaction(row)
        for row in rows
    ]


@app.get("/transactions/{transaction_id}")
def transaction_detail(
    transaction_id: str
):

    row = get_transaction_row(
        transaction_id
    )

    if not row:

        raise HTTPException(
            status_code=404,
            detail="Transaction not found"
        )

    return format_transaction(row)


# =========================================================
# CUSTOMER VERIFICATION
# =========================================================

@app.post("/transactions/{transaction_id}/verify")
def verify_transaction(
    transaction_id: str,
    request: VerificationRequest
):
    transaction = get_transaction_row(transaction_id)
    if not transaction:
        raise HTTPException(status_code=404, detail="Transaction not found")

    control = get_transaction_control(transaction_id)
    if control["transaction_status"] != "VERIFICATION_REQUIRED":
        raise HTTPException(
            status_code=409,
            detail="This transaction is not awaiting verification."
        )

    conn = get_connection()
    challenge = conn.execute("""
        SELECT * FROM verification_challenges WHERE transaction_id = ?
    """, (transaction_id,)).fetchone()

    if not challenge or challenge["used"]:
        conn.close()
        raise HTTPException(status_code=409, detail="Verification challenge is unavailable.")

    now = datetime.utcnow()
    expiry = datetime.fromisoformat(challenge["expires_at"])
    if now > expiry:
        conn.execute("""
            UPDATE transaction_controls
            SET transaction_status = 'VERIFICATION_FAILED',
                verification_status = 'EXPIRED', updated_at = ?
            WHERE transaction_id = ?
        """, (utc_now(), transaction_id))
        conn.execute("""
            UPDATE verification_challenges SET used = 1 WHERE transaction_id = ?
        """, (transaction_id,))
        conn.execute("""
            INSERT INTO activity (transaction_id, action, message, timestamp)
            VALUES (?, 'VERIFICATION_EXPIRED', 'Customer verification expired; transaction was not authorised.', ?)
        """, (transaction_id, utc_now()))
        conn.commit()
        conn.close()
        raise HTTPException(status_code=410, detail="Verification code expired. Start a new transaction.")

    attempts = int(challenge["attempts"])
    if attempts >= 3:
        conn.close()
        raise HTTPException(status_code=429, detail="Maximum verification attempts reached.")

    valid = secrets.compare_digest(
        _verification_hash(request.verification_code),
        challenge["code_hash"]
    )

    timestamp = utc_now()
    if valid:
        conn.execute("""
            UPDATE transaction_controls
            SET transaction_status = 'VERIFIED',
                verification_status = 'VERIFIED',
                verification_attempts = ?,
                updated_at = ?
            WHERE transaction_id = ?
        """, (attempts + 1, timestamp, transaction_id))
        conn.execute("""
            UPDATE verification_challenges
            SET attempts = ?, used = 1
            WHERE transaction_id = ?
        """, (attempts + 1, transaction_id))
        event_action = "CUSTOMER_VERIFIED"
        message = "Customer verification passed. Transaction is authorised to continue in prototype simulation."
        status = "VERIFIED"
    else:
        attempts += 1
        failed = attempts >= 3
        conn.execute("""
            UPDATE transaction_controls
            SET transaction_status = ?,
                verification_status = ?,
                verification_attempts = ?,
                updated_at = ?
            WHERE transaction_id = ?
        """, (
            "REJECTED" if failed else "VERIFICATION_REQUIRED",
            "FAILED" if failed else "RETRY_REQUIRED",
            attempts, timestamp, transaction_id
        ))
        conn.execute("""
            UPDATE verification_challenges
            SET attempts = ?, used = ?
            WHERE transaction_id = ?
        """, (attempts, 1 if failed else 0, transaction_id))
        event_action = "VERIFICATION_FAILED"
        message = (
            "Verification failed three times. Transaction rejected."
            if failed else
            f"Verification code incorrect. {3 - attempts} attempt(s) remain."
        )
        status = "REJECTED" if failed else "VERIFICATION_REQUIRED"

    conn.execute("""
        INSERT INTO activity (transaction_id, action, message, timestamp)
        VALUES (?, ?, ?, ?)
    """, (transaction_id, event_action, message, timestamp))
    conn.commit()
    conn.close()

    updated = get_transaction_control(transaction_id)
    return {
        "transaction_id": transaction_id,
        "status": status,
        "transaction_status": updated["transaction_status"],
        "verification_status": updated["verification_status"],
        "attempts_remaining": max(0, 3 - attempts),
        "message": message,
        "simulation": True,
    }


# =========================================================
# COMPANY SECURITY CASE INBOX
# =========================================================

@app.get("/cases")
def security_cases(limit: int = 100):
    limit = clamp(int(limit), 1, 500)
    conn = get_connection()
    rows = conn.execute("""
        SELECT
            c.id AS case_id,
            c.transaction_id,
            c.priority,
            c.status AS case_status,
            c.assigned_to,
            c.resolution,
            c.created_at,
            c.updated_at,
            t.amount,
            t.risk_level,
            t.risk_score,
            t.action,
            t.reasons
        FROM security_cases c
        JOIN transactions t ON t.id = c.transaction_id
        ORDER BY
            CASE c.priority WHEN 'CRITICAL' THEN 0 ELSE 1 END,
            c.created_at DESC
        LIMIT ?
    """, (limit,)).fetchall()
    conn.close()

    results = []
    for row in rows:
        item = dict(row)
        try:
            item["reasons"] = json.loads(item.get("reasons") or "[]")
        except Exception:
            item["reasons"] = []
        item.update(get_transaction_control(item["transaction_id"]))
        results.append(item)
    return results


# =========================================================
# ANALYST OPERATIONAL RESOLUTION
# =========================================================

@app.post("/investigations/{transaction_id}/resolution")
def resolve_transaction(
    transaction_id: str,
    request: AnalystResolution
):
    transaction = get_transaction_row(transaction_id)
    if not transaction:
        raise HTTPException(status_code=404, detail="Transaction not found")

    if transaction["risk_level"] != "HIGH":
        raise HTTPException(
            status_code=409,
            detail="This operational release workflow is reserved for HIGH-risk held transactions. Critical transactions remain blocked."
        )

    control = get_transaction_control(transaction_id)
    if control["transaction_status"] != "ON_HOLD":
        raise HTTPException(
            status_code=409,
            detail=f"Transaction is not on hold (current status: {control['transaction_status']})."
        )

    feedback = get_latest_feedback(transaction_id)
    if not feedback:
        raise HTTPException(
            status_code=400,
            detail="Record the analyst's investigation classification before resolving the transaction."
        )

    if request.action == "RELEASE" and feedback["human_decision"] != "GENUINE":
        raise HTTPException(
            status_code=400,
            detail="Release requires a GENUINE analyst classification."
        )

    status_map = {
        "RELEASE": "RELEASED",
        "REJECT": "REJECTED",
        "ESCALATE": "ESCALATED",
    }
    new_status = status_map[request.action]
    timestamp = utc_now()

    conn = get_connection()
    conn.execute("""
        UPDATE transaction_controls
        SET transaction_status = ?,
            analyst_action = ?,
            analyst_action_by = ?,
            analyst_notes = ?,
            updated_at = ?
        WHERE transaction_id = ?
    """, (
        new_status, request.action, request.analyst,
        request.notes, timestamp, transaction_id
    ))

    case_status = {
        "RELEASE": "RESOLVED_RELEASED",
        "REJECT": "RESOLVED_REJECTED",
        "ESCALATE": "ESCALATED",
    }[request.action]
    conn.execute("""
        UPDATE security_cases
        SET status = ?, resolution = ?, updated_at = ?
        WHERE transaction_id = ?
    """, (case_status, request.action, timestamp, transaction_id))

    conn.execute("""
        INSERT INTO activity (transaction_id, action, message, timestamp)
        VALUES (?, ?, ?, ?)
    """, (
        transaction_id,
        f"ANALYST_{request.action}",
        f"Analyst {request.analyst} set transaction control to {new_status}. {request.notes}".strip(),
        timestamp
    ))
    conn.commit()
    conn.close()

    return {
        "transaction_id": transaction_id,
        "analyst_action": request.action,
        "transaction_status": new_status,
        "case_status": case_status,
        "message": (
            "Transaction released in prototype simulation."
            if request.action == "RELEASE"
            else f"Transaction control updated to {new_status} in prototype simulation."
        ),
        "simulation": True,
    }


# =========================================================
# FULL INVESTIGATION WORKSPACE DATA
# =========================================================

@app.get(
    "/transactions/{transaction_id}/investigation"
)
def transaction_investigation(
    transaction_id: str
):

    row = get_transaction_row(
        transaction_id
    )

    if not row:

        raise HTTPException(
            status_code=404,
            detail="Transaction not found"
        )

    transaction = format_transaction(
        row
    )

    temporal = build_temporal_pattern(
        transaction
    )

    network = build_network_graph(
        transaction
    )

    ai_recommendation = (
        build_ai_recommendation(
            transaction,
            temporal,
            network
        )
    )

    feedback = get_latest_feedback(
        transaction_id
    )

    recovery = get_recovery(
        transaction_id
    )

    return {
        "transaction": transaction,

        "risk": {
            "risk_score": transaction["risk_score"],
            "risk_level": transaction["risk_level"],
            "action": transaction["action"],
            "ml_probability": transaction["ml_probability"],
            "rule_risk": transaction["rule_risk"],
            "behaviour_risk": transaction["behaviour_risk"],
            "network_risk": transaction["network_risk"],
            "temporal_risk": transaction["temporal_risk"],
        },

        "reasons": transaction["reasons"],

        "network": network,

        "temporal_pattern": temporal,

        "ai_recommendation": ai_recommendation,

        "human_assessment": feedback,

        "recovery": recovery,

        "transaction_control": {
            "transaction_status": transaction["transaction_status"],
            "verification_status": transaction["verification_status"],
            "analyst_action": transaction["analyst_action"],
            "analyst_action_by": transaction["analyst_action_by"],
            "analyst_notes": transaction["analyst_notes"],
        },

        "security_case": transaction["security_case"],

        "investigation_status": (
            "REVIEW_COMPLETED"
            if feedback
            else "PENDING_REVIEW"
        ),
    }


# =========================================================
# HUMAN ANALYST FEEDBACK
# =========================================================

@app.post(
    "/investigations/{transaction_id}/feedback"
)
def submit_investigation_feedback(
    transaction_id: str,
    feedback: InvestigationFeedback
):

    transaction = get_transaction_row(
        transaction_id
    )

    if not transaction:

        raise HTTPException(
            status_code=404,
            detail="Transaction not found"
        )

    timestamp = utc_now()

    conn = get_connection()

    conn.execute("""
        INSERT INTO investigations (
            transaction_id,
            human_decision,
            analyst,
            notes,
            timestamp
        )
        VALUES (?, ?, ?, ?, ?)
    """, (
        transaction_id,
        feedback.human_decision,
        feedback.analyst,
        feedback.notes,
        timestamp,
    ))

    # Add audit activity.
    conn.execute("""
        INSERT INTO activity (
            transaction_id,
            action,
            message,
            timestamp
        )
        VALUES (?, ?, ?, ?)
    """, (
        transaction_id,
        "HUMAN_REVIEW",
        (
            f"Human assessment recorded: "
            f"{feedback.human_decision}"
        ),
        timestamp,
    ))

    # Determine recovery eligibility.
    eligible = (
        feedback.human_decision
        in [
            "FRAUD NETWORK",
            "MULE NETWORK"
        ]
    )

    existing_recovery = conn.execute("""
        SELECT *
        FROM recoveries
        WHERE transaction_id = ?
    """, (
        transaction_id,
    )).fetchone()

    if eligible:

        if not existing_recovery:

            conn.execute("""
                INSERT INTO recoveries (
                    transaction_id,
                    eligible,
                    status,
                    amount,
                    updated_at
                )
                VALUES (?, ?, ?, ?, ?)
            """, (
                transaction_id,
                1,
                "ELIGIBLE",
                transaction["amount"],
                timestamp,
            ))

        else:

            conn.execute("""
                UPDATE recoveries
                SET eligible = 1,
                    status = CASE
                        WHEN status = 'RECOVERED'
                        THEN status
                        ELSE 'ELIGIBLE'
                    END,
                    amount = ?,
                    updated_at = ?
                WHERE transaction_id = ?
            """, (
                transaction["amount"],
                timestamp,
                transaction_id,
            ))

    else:

        if not existing_recovery:

            conn.execute("""
                INSERT INTO recoveries (
                    transaction_id,
                    eligible,
                    status,
                    amount,
                    updated_at
                )
                VALUES (?, ?, ?, ?, ?)
            """, (
                transaction_id,
                0,
                "NOT_ELIGIBLE",
                transaction["amount"],
                timestamp,
            ))

    conn.commit()
    conn.close()

    return {
        "status": "recorded",
        "transaction_id": transaction_id,
        "human_assessment": {
            "decision": feedback.human_decision,
            "analyst": feedback.analyst,
            "notes": feedback.notes,
            "timestamp": timestamp,
        },
        "recovery": {
            "eligible": eligible,
            "status": (
                "ELIGIBLE"
                if eligible
                else "NOT_ELIGIBLE"
            ),
        },
    }


# =========================================================
# RECOVERY WORKFLOW
# =========================================================

@app.post(
    "/investigations/{transaction_id}/recovery"
)
def recovery_action(
    transaction_id: str,
    request: RecoveryRequest
):

    transaction = get_transaction_row(
        transaction_id
    )

    if not transaction:

        raise HTTPException(
            status_code=404,
            detail="Transaction not found"
        )

    feedback = get_latest_feedback(
        transaction_id
    )

    if not feedback:

        raise HTTPException(
            status_code=400,
            detail=(
                "Human investigation must be completed "
                "before recovery."
            )
        )

    if feedback["human_decision"] not in [
        "FRAUD NETWORK",
        "MULE NETWORK"
    ]:

        raise HTTPException(
            status_code=400,
            detail=(
                "Recovery is only eligible for "
                "confirmed fraud or mule-network assessments."
            )
        )

    current = get_recovery(
        transaction_id
    )

    timestamp = utc_now()

    conn = get_connection()

    if request.action == "INITIATE":

        if current and current["status"] == "RECOVERED":

            raise HTTPException(
                status_code=400,
                detail="Transaction is already recovered."
            )

        conn.execute("""
            INSERT INTO recoveries (
                transaction_id,
                eligible,
                status,
                amount,
                initiated_at,
                updated_at
            )
            VALUES (?, ?, ?, ?, ?, ?)
            ON CONFLICT(transaction_id)
            DO UPDATE SET
                eligible = 1,
                status = 'RECOVERY_INITIATED',
                amount = excluded.amount,
                initiated_at = excluded.initiated_at,
                updated_at = excluded.updated_at
        """, (
            transaction_id,
            1,
            "RECOVERY_INITIATED",
            transaction["amount"],
            timestamp,
            timestamp,
        ))

        conn.execute("""
            INSERT INTO activity (
                transaction_id,
                action,
                message,
                timestamp
            )
            VALUES (?, ?, ?, ?)
        """, (
            transaction_id,
            "RECOVERY_INITIATED",
            (
                f"Recovery initiated for "
                f"₹{transaction['amount']:.2f}."
            ),
            timestamp,
        ))

        conn.commit()
        conn.close()

        return {
            "status": "RECOVERY_INITIATED",
            "transaction_id": transaction_id,
            "amount": transaction["amount"],
            "message": (
                "Recovery workflow initiated. "
                "Actual financial reversal requires "
                "authorised payment/banking integration."
            ),
        }

    # -----------------------------------------------------
    # COMPLETE RECOVERY
    # -----------------------------------------------------

    if request.action == "COMPLETE":

        if not current:

            raise HTTPException(
                status_code=400,
                detail="Recovery has not been initiated."
            )

        if current["status"] != "RECOVERY_INITIATED":

            raise HTTPException(
                status_code=400,
                detail=(
                    f"Recovery cannot be completed from "
                    f"status {current['status']}."
                )
            )

        conn.execute("""
            UPDATE recoveries
            SET status = 'RECOVERED',
                completed_at = ?,
                updated_at = ?
            WHERE transaction_id = ?
        """, (
            timestamp,
            timestamp,
            transaction_id,
        ))

        conn.execute("""
            INSERT INTO activity (
                transaction_id,
                action,
                message,
                timestamp
            )
            VALUES (?, ?, ?, ?)
        """, (
            transaction_id,
            "RECOVERED",
            (
                f"₹{transaction['amount']:.2f} "
                f"marked as recovered."
            ),
            timestamp,
        ))

        conn.commit()
        conn.close()

        return {
            "status": "RECOVERED",
            "transaction_id": transaction_id,
            "amount": transaction["amount"],
            "customer_notification": "READY",
            "message": (
                "Prototype recovery completed. "
                "In production this status would be confirmed "
                "by the authorised financial recovery system."
            ),
        }


# =========================================================
# SECURITY ACTIVITY
# =========================================================

@app.get("/activity")
def activity(
    limit: int = 100
):

    limit = clamp(
        int(limit),
        1,
        500
    )

    conn = get_connection()

    rows = conn.execute("""
        SELECT *
        FROM activity
        ORDER BY timestamp DESC
        LIMIT ?
    """, (
        limit,
    )).fetchall()

    conn.close()

    return [
        dict(row)
        for row in rows
    ]


# =========================================================
# SECURITY ENGINE INFORMATION
# =========================================================

@app.get("/security/status")
def security_status():

    return {
        "monitoring": "ACTIVE",
        "risk_scoring": "ACTIVE",
        "explainability": "ACTIVE",
        "adaptive_decision": "ACTIVE",
        "temporal_analysis": "ACTIVE",
        "network_analysis": "ACTIVE",
        "human_investigation": "ACTIVE",
        "recovery_workflow": "ACTIVE",
        "transaction_lifecycle": "ACTIVE",
        "customer_verification_simulation": "ACTIVE",
        "security_case_routing": "ACTIVE",
        "analyst_resolution": "ACTIVE",
        "authentication": "DISABLED",
        "model_version": MODEL_VERSION,
    }


# =========================================================
# END
# =========================================================

# =========================================================
# HUMAN-INITIATED CUSTOMER SECURITY PROMPTS (PROTOTYPE)
# =========================================================

@app.post("/customer-security-prompts")
def create_customer_security_prompt(request: CustomerSecurityPromptRequest):
    transaction = get_transaction_row(request.transaction_id)
    if not transaction:
        raise HTTPException(status_code=404, detail="Transaction not found")

    prompt_id = "CSP-" + uuid.uuid4().hex[:12].upper()
    timestamp = utc_now()
    conn = get_connection()
    conn.execute("""
        INSERT INTO customer_security_prompts (
            id, transaction_id, sender_id, amount, customer_message,
            status, created_at
        ) VALUES (?, ?, ?, ?, ?, 'PENDING', ?)
    """, (
        prompt_id,
        request.transaction_id,
        transaction["sender_id"] or "USER-001",
        transaction["amount"],
        request.customer_message,
        timestamp,
    ))
    conn.commit()
    conn.close()
    return {"id": prompt_id, "transaction_id": request.transaction_id, "status": "PENDING", "message": "Customer security check request created by analyst."}


@app.get("/customer-security-prompts/{sender_id}")
def list_customer_security_prompts(sender_id: str):
    conn = get_connection()
    rows = conn.execute("""
        SELECT id, transaction_id, amount, customer_message, status, created_at
        FROM customer_security_prompts
        WHERE sender_id = ?
        ORDER BY created_at DESC
        LIMIT 20
    """, (sender_id,)).fetchall()
    conn.close()
    return [dict(row) for row in rows]


@app.post("/customer-security-prompts/{prompt_id}/acknowledge")
def acknowledge_customer_security_prompt(
    prompt_id: str,
    request: CustomerPromptAcknowledgement,
):
    conn = get_connection()
    row = conn.execute("SELECT id FROM customer_security_prompts WHERE id = ?", (prompt_id,)).fetchone()
    if not row:
        conn.close()
        raise HTTPException(status_code=404, detail="Security prompt not found")
    conn.execute("""
        UPDATE customer_security_prompts
        SET status = 'ACKNOWLEDGED', acknowledged_at = ?
        WHERE id = ?
    """, (utc_now(), prompt_id))
    conn.commit()
    conn.close()
    return {"id": prompt_id, "status": "ACKNOWLEDGED", "acknowledged": request.acknowledged}

from ai_copilot import ask_securepay

@app.post("/ai/copilot")
def securepay_copilot(payload: dict):
    question = str(payload.get("question", "")).strip()

    if not question or len(question) > 1000:
        raise HTTPException(status_code=400, detail="Invalid question")

    context = payload.get("transaction_context", {})
    return ask_securepay(question, context)