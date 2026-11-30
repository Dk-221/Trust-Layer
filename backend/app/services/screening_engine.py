import re
from datetime import datetime
from typing import List, Dict, Any, Optional
from sqlalchemy.orm import Session
from sqlalchemy import desc
from app.models.screening import ScreeningRecord, ScreeningNote
from app.models.audit import AuditLog

# Synthetic Demo Screening Datasets (Clearly labelled synthetic data)
SYNTHETIC_SANCTIONS_DATASET = [
    {"name": "Elena Petrova", "category": "Sanctions", "source": "OFAC SDN", "country": "Estonia", "reason": "Designated entity affiliate in synthetic sanctions testing catalog", "id_code": "SDN-SYNTH-8491"},
    {"name": "Dmitri Volkov", "category": "Sanctions", "source": "EU Consolidated List", "country": "Cyprus", "reason": "Targeted financial sanctions subject in test environment", "id_code": "EU-SYNTH-1029"},
    {"name": "Alexander Kozlov", "category": "Sanctions", "source": "UK HMT Sanctions", "country": "United Kingdom", "reason": "Synthetic asset freeze match", "id_code": "UK-SYNTH-4491"},
    {"name": "Chen Wei Mining Ltd", "category": "Sanctions", "source": "OFAC Non-SDN Menu-Based", "country": "China", "reason": "Dual-use trade restriction list test entry", "id_code": "OFAC-SYNTH-5512"},
]

SYNTHETIC_PEP_DATASET = [
    {"name": "Marcus A. Williams", "category": "PEP", "source": "Dow Jones Watchlist", "country": "United Kingdom", "reason": "Former senior civil servant and advisor to municipal procurement board", "id_code": "PEP-SYNTH-2041"},
    {"name": "Helena Petrova", "category": "PEP", "source": "World-Check Synthetic Catalog", "country": "Estonia", "reason": "Close associate of regional ministry official", "id_code": "PEP-SYNTH-9941"},
    {"name": "Isabella M. Rossi", "category": "Watchlist", "source": "EU Consolidated List", "country": "Italy", "reason": "State enterprise executive board member", "id_code": "PEP-SYNTH-7821"},
    {"name": "Tariq Mansoor", "category": "PEP", "source": "Middle East Regulatory PEP Index", "country": "United Arab Emirates", "reason": "Senior governmental committee member", "id_code": "PEP-SYNTH-3044"},
]

SYNTHETIC_ADVERSE_MEDIA_DATASET = [
    {"name": "A. Al Farsi", "category": "Adverse Media", "source": "Global News Index", "country": "United Arab Emirates", "reason": "Reported allegations of trade invoice discrepancy in maritime logistics", "id_code": "ADV-SYNTH-6612"},
    {"name": "Ethan Park", "category": "Adverse Media", "source": "Asia-Pacific Financial Crime Monitor", "country": "South Korea", "reason": "Synthetic adverse media regarding virtual asset trading platform probe", "id_code": "ADV-SYNTH-7890"},
    {"name": "Marcus Williams", "category": "Adverse Media", "source": "European Regulatory Press Aggregator", "country": "United Kingdom", "reason": "Mention in commercial litigation involving cross-border real estate", "id_code": "ADV-SYNTH-4432"},
]


def normalize_name(name: str) -> str:
    """Normalize names: lower-case, remove special characters, remove extra whitespace."""
    if not name:
        return ""
    cleaned = re.sub(r"[^\w\s]", "", name.lower())
    return " ".join(cleaned.split())


def calculate_similarity(name1: str, name2: str) -> int:
    """
    Deterministic name similarity scoring combining token-set matching and substring containment.
    Returns integer 0-100.
    """
    n1 = normalize_name(name1)
    n2 = normalize_name(name2)
    if not n1 or not n2:
        return 0
    if n1 == n2:
        return 100

    tokens1 = set(n1.split())
    tokens2 = set(n2.split())
    
    # Exact token overlap
    intersection = tokens1.intersection(tokens2)
    union = tokens1.union(tokens2)
    jaccard = len(intersection) / len(union) if union else 0.0

    # Substring containment
    contained = 1.0 if (n1 in n2 or n2 in n1) else 0.0

    # Character-level overlap
    chars1 = set(n1.replace(" ", ""))
    chars2 = set(n2.replace(" ", ""))
    char_jaccard = len(chars1.intersection(chars2)) / len(chars1.union(chars2)) if (chars1 or chars2) else 0.0

    # Weighted composite score
    score = (jaccard * 0.5 + contained * 0.3 + char_jaccard * 0.2) * 100
    return min(100, int(score))


class ScreeningService:
    @staticmethod
    def list(
        db: Session,
        subject: Optional[str] = None,
        category: Optional[str] = None,
        status: Optional[str] = None,
        limit: int = 50,
        skip: int = 0,
    ) -> List[ScreeningRecord]:
        query = db.query(ScreeningRecord)
        if subject:
            query = query.filter(ScreeningRecord.subject.ilike(f"%{subject}%"))
        if category and category != "All categories":
            query = query.filter(ScreeningRecord.category == category)
        if status and status != "All statuses":
            query = query.filter(ScreeningRecord.status == status)
        return query.order_by(desc(ScreeningRecord.created_at)).offset(skip).limit(limit).all()

    @staticmethod
    def get_by_id(db: Session, screening_id: str) -> Optional[ScreeningRecord]:
        return db.query(ScreeningRecord).filter(ScreeningRecord.id == screening_id).first()

    @staticmethod
    def run_screening(
        db: Session,
        subject: str,
        category: str = "All categories",
        threshold: int = 50,
        customer_id: Optional[str] = None,
        analyst_name: str = "Sarah Mitchell"
    ) -> List[ScreeningRecord]:
        all_datasets = []
        if category in ("All categories", "Sanctions"):
            all_datasets.extend(SYNTHETIC_SANCTIONS_DATASET)
        if category in ("All categories", "PEP", "Watchlist"):
            all_datasets.extend(SYNTHETIC_PEP_DATASET)
        if category in ("All categories", "Adverse Media"):
            all_datasets.extend(SYNTHETIC_ADVERSE_MEDIA_DATASET)

        created_records = []
        now_str = datetime.utcnow().strftime("Today, %H:%M")
        
        matches = []
        for item in all_datasets:
            confidence = calculate_similarity(subject, item["name"])
            if confidence >= threshold:
                matches.append((item, confidence))

        if not matches:
            # Create a cleared record
            rec_id = f"SCR-{int(datetime.utcnow().timestamp()) % 100000}"
            rec = ScreeningRecord(
                id=rec_id,
                customer_id=customer_id,
                subject=subject,
                category=category if category != "All categories" else "Sanctions",
                matched_entity="No likely matches",
                source="Global Screening Network",
                confidence=8,
                status="Cleared",
                risk="Low",
                date_str=now_str,
                explanation="No high-confidence matches found across connected synthetic screening lists.",
                name_match_score=8,
                dob_match="Low similarity",
                nationality_match="Needs review",
                source_reliability="High",
            )
            db.add(rec)
            db.commit()
            db.refresh(rec)
            created_records.append(rec)
        else:
            for item, confidence in matches:
                rec_id = f"SCR-{int(datetime.utcnow().timestamp()) % 100000 + len(created_records)}"
                risk = "Critical" if confidence >= 85 and item["category"] == "Sanctions" else \
                       "High" if confidence >= 70 or item["category"] == "Sanctions" else \
                       "Medium" if confidence >= 50 else "Low"

                explanation = (
                    f"The screened subject '{subject}' matches '{item['name']}' in synthetic dataset '{item['source']}' "
                    f"with a confidence score of {confidence}%. "
                    f"Trigger context: {item['reason']}. "
                    "Notice: This is synthetic test data. Official compliance verification requires independent document review."
                )

                rec = ScreeningRecord(
                    id=rec_id,
                    customer_id=customer_id,
                    subject=subject,
                    category=item["category"],
                    matched_entity=item["name"],
                    source=item["source"],
                    confidence=confidence,
                    status="Needs review" if confidence >= 50 else "Cleared",
                    risk=risk,
                    date_str=now_str,
                    explanation=explanation,
                    name_match_score=min(99, confidence + 2),
                    dob_match="Unverified" if confidence > 70 else "Low similarity",
                    nationality_match="Needs review",
                    source_reliability="High",
                )
                db.add(rec)
                created_records.append(rec)

            db.commit()
            for r in created_records:
                db.refresh(r)

        # Audit log
        AuditLog_entry = AuditLog(
            user_name=analyst_name,
            action="Executed screening run",
            resource=f"Subject: {subject}",
            time_str="Just now",
            ip="10.24.8.116",
            detail=f"Screening query executed for '{subject}' in category '{category}'. {len(created_records)} record(s) logged."
        )
        db.add(AuditLog_entry)
        db.commit()

        return created_records

    @staticmethod
    def review_record(
        db: Session,
        screening_id: str,
        decision: str,
        notes: Optional[str] = None,
        analyst_name: str = "Sarah Mitchell",
        ip: str = "10.24.8.116",
    ) -> Optional[ScreeningRecord]:
        record = db.query(ScreeningRecord).filter(ScreeningRecord.id == screening_id).first()
        if not record:
            return None

        record.status = decision
        if notes:
            new_note = ScreeningNote(
                screening_record_id=screening_id,
                author_name=analyst_name,
                note=notes,
            )
            db.add(new_note)

        # Log audit
        audit = AuditLog(
            user_name=analyst_name,
            action=f"Screening review: {decision}",
            resource=f"{screening_id} · {record.subject}",
            time_str="Just now",
            ip=ip,
            detail=f"Screening disposition set to '{decision}'. Notes: {notes or 'None'}",
        )
        db.add(audit)
        db.commit()
        db.refresh(record)
        return record

    @staticmethod
    def add_note(
        db: Session,
        screening_id: str,
        note: str,
        author_name: str = "Sarah Mitchell"
    ) -> ScreeningNote:
        screening_note = ScreeningNote(
            screening_record_id=screening_id,
            author_name=author_name,
            note=note
        )
        db.add(screening_note)
        db.commit()
        db.refresh(screening_note)
        return screening_note


screening_service = ScreeningService()


def run_screening_engine(subject: str, category: str = "All categories", threshold: int = 50) -> List[Dict[str, Any]]:
    all_datasets = []
    if category in ("All categories", "Sanctions"):
        all_datasets.extend(SYNTHETIC_SANCTIONS_DATASET)
    if category in ("All categories", "PEP", "Watchlist"):
        all_datasets.extend(SYNTHETIC_PEP_DATASET)
    if category in ("All categories", "Adverse Media"):
        all_datasets.extend(SYNTHETIC_ADVERSE_MEDIA_DATASET)

    results = []
    for item in all_datasets:
        confidence = calculate_similarity(subject, item["name"])
        if confidence >= threshold:
            risk = "Critical" if confidence >= 85 and item["category"] == "Sanctions" else \
                   "High" if confidence >= 70 or item["category"] == "Sanctions" else \
                   "Medium" if confidence >= 50 else "Low"

            results.append({
                "subject": subject,
                "category": item["category"],
                "matched_entity": item["name"],
                "source": item["source"],
                "confidence": confidence,
                "risk": risk,
                "status": "Needs review" if confidence >= 50 else "Cleared",
                "explanation": f"Match with {item['name']} in {item['source']} (confidence {confidence}%). {item['reason']}",
                "name_match_score": min(99, confidence + 2),
                "dob_match": "Unverified" if confidence > 70 else "Low similarity",
                "nationality_match": "Needs review",
                "source_reliability": "High",
            })
    results.sort(key=lambda x: x["confidence"], reverse=True)
    return results


def record_screening_review(db: Session, screening_id: str, decision: str, notes: Optional[str] = None) -> Optional[ScreeningRecord]:
    return ScreeningService.review_record(db=db, screening_id=screening_id, decision=decision, notes=notes)



def run_screening_engine(
    subject: str,
    category: str = "All categories",
    threshold: int = 50,
) -> List[Dict[str, Any]]:
    all_datasets = []
    if category in ("All categories", "Sanctions"):
        all_datasets.extend(SYNTHETIC_SANCTIONS_DATASET)
    if category in ("All categories", "PEP", "Watchlist"):
        all_datasets.extend(SYNTHETIC_PEP_DATASET)
    if category in ("All categories", "Adverse Media"):
        all_datasets.extend(SYNTHETIC_ADVERSE_MEDIA_DATASET)

    results = []
    for item in all_datasets:
        confidence = calculate_similarity(subject, item["name"])
        if confidence >= threshold:
            risk = (
                "Critical"
                if confidence >= 85 and item["category"] == "Sanctions"
                else "High"
                if confidence >= 70 or item["category"] == "Sanctions"
                else "Medium"
                if confidence >= 50
                else "Low"
            )
            results.append({
                "subject": subject,
                "category": item["category"],
                "matched_entity": item["name"],
                "source": item["source"],
                "confidence": confidence,
                "risk": risk,
                "status": "Needs review" if confidence >= 50 else "Cleared",
                "explanation": f"Match with {item['source']} - {item['reason']}",
                "name_match_score": min(99, confidence + 2),
                "dob_match": "Unverified",
                "nationality_match": "Needs review",
                "source_reliability": "High",
            })
    results.sort(key=lambda x: x["confidence"], reverse=True)
    return results


def record_screening_review(
    db: Session,
    screening_id: str,
    decision: str,
    notes: Optional[str] = None,
    analyst_name: str = "Sarah Mitchell",
    ip: str = "10.24.8.116",
) -> Optional[ScreeningRecord]:
    return ScreeningService.review_record(
        db=db,
        screening_id=screening_id,
        decision=decision,
        notes=notes,
        analyst_name=analyst_name,
        ip=ip,
    )

