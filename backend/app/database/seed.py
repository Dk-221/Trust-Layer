from typing import Optional
from sqlalchemy.orm import Session
from app.core.security import get_password_hash
from app.models.user import User
from app.models.customer import Customer, CustomerDocument
from app.models.business import BusinessEntity, VerificationRecord
from app.models.screening import ScreeningRecord, ScreeningNote
from app.models.risk import RiskAssessment, RiskFactor
from app.models.investigation import Investigation, InvestigationTimeline, InvestigationEvidence
from app.models.case import Case, CaseNote, CaseTransaction
from app.models.audit import AuditLog
from app.database.session import SessionLocal


def seed_database(db: Optional[Session] = None) -> None:
    should_close = False
    if db is None:
        db = SessionLocal()
        should_close = True

    try:
        # Check if already seeded
        if db.query(User).first() is not None:
            return

        print("Seeding TrustLayer demo database...")

        # 1. Seed Users (Roles: Admin, Compliance Manager, Compliance Analyst, Viewer)
        users_data = [
            {
                "name": "Sarah Mitchell",
                "email": "sarah.mitchell@northstar.com",
                "password": "Password123!",
                "role": "Compliance Analyst",
                "title": "Senior analyst",
                "initials": "SM",
            },
            {
                "name": "Alex Vance",
                "email": "admin@trustlayer.com",
                "password": "AdminPassword123!",
                "role": "Admin",
                "title": "Chief Compliance Officer",
                "initials": "AV",
            },
            {
                "name": "Marcus Vance",
                "email": "compliance.manager@northstar.com",
                "password": "ManagerPassword123!",
                "role": "Compliance Manager",
                "title": "VP of Compliance",
                "initials": "MV",
            },
            {
                "name": "Elena Rostova",
                "email": "auditor@trustlayer.com",
                "password": "ViewerPassword123!",
                "role": "Viewer",
                "title": "Internal Auditor",
                "initials": "ER",
            },
        ]

        for u in users_data:
            user = User(
                name=u["name"],
                email=u["email"],
                hashed_password=get_password_hash(u["password"]),
                role=u["role"],
                title=u["title"],
                initials=u["initials"],
                is_active=True,
            )
            db.add(user)

        # 2. Seed Customers
        customers_data = [
            {"id": "CUS-28491", "name": "Olivia Chen", "email": "olivia.chen@northstar.co", "type": "Business", "company": "Northstar Capital LLC", "country": "United States", "risk": "Low", "score": 18, "status": "Verified", "created_str": "Nov 28, 2026", "initials": "OC"},
            {"id": "CUS-28490", "name": "Marcus Williams", "email": "marcus.w@protonmail.com", "type": "Individual", "company": None, "country": "United Kingdom", "risk": "High", "score": 78, "status": "In review", "created_str": "Nov 28, 2026", "initials": "MW"},
            {"id": "CUS-28489", "name": "Amina Al-Farsi", "email": "amina@meridian.ae", "type": "Business", "company": "Meridian Trading FZE", "country": "United Arab Emirates", "risk": "Medium", "score": 52, "status": "Pending", "created_str": "Nov 27, 2026", "initials": "AA"},
            {"id": "CUS-28488", "name": "Daniel Ferreira", "email": "daniel.f@outlook.com", "type": "Individual", "company": None, "country": "Brazil", "risk": "Medium", "score": 46, "status": "Verified", "created_str": "Nov 27, 2026", "initials": "DF"},
            {"id": "CUS-28487", "name": "Helena Petrova", "email": "h.petrova@baltic.io", "type": "Business", "company": "Baltic Ventures OÜ", "country": "Estonia", "risk": "Critical", "score": 94, "status": "In review", "created_str": "Nov 26, 2026", "initials": "HP"},
            {"id": "CUS-28486", "name": "James Okafor", "email": "james.okafor@mail.com", "type": "Individual", "company": None, "country": "Nigeria", "risk": "Low", "score": 22, "status": "Verified", "created_str": "Nov 26, 2026", "initials": "JO"},
            {"id": "CUS-28485", "name": "Sofia Laurent", "email": "sofia@atelier-l.com", "type": "Business", "company": "Atelier Laurent SAS", "country": "France", "risk": "Low", "score": 16, "status": "Verified", "created_str": "Nov 25, 2026", "initials": "SL"},
            {"id": "CUS-28484", "name": "Ethan Park", "email": "ethan.park@gmail.com", "type": "Individual", "company": None, "country": "South Korea", "risk": "High", "score": 71, "status": "Pending", "created_str": "Nov 25, 2026", "initials": "EP"},
            {"id": "CUS-28483", "name": "Priya Nair", "email": "priya@verdant.in", "type": "Business", "company": "Verdant Foods Pvt Ltd", "country": "India", "risk": "Medium", "score": 44, "status": "Verified", "created_str": "Nov 24, 2026", "initials": "PN"},
            {"id": "CUS-28482", "name": "Noah Fischer", "email": "noah.fischer@hey.com", "type": "Individual", "company": None, "country": "Germany", "risk": "Low", "score": 12, "status": "Verified", "created_str": "Nov 24, 2026", "initials": "NF"},
            {"id": "CUS-28481", "name": "Isabella Rossi", "email": "i.rossi@novabank.it", "type": "Business", "company": "Nova Bank Partners", "country": "Italy", "risk": "High", "score": 82, "status": "In review", "created_str": "Nov 23, 2026", "initials": "IR"},
            {"id": "CUS-28480", "name": "Liam O’Connor", "email": "liam.oconnor@mail.com", "type": "Individual", "company": None, "country": "Ireland", "risk": "Low", "score": 20, "status": "Verified", "created_str": "Nov 22, 2026", "initials": "LO"},
        ]

        for c in customers_data:
            customer = Customer(
                id=c["id"],
                name=c["name"],
                email=c["email"],
                type=c["type"],
                company=c["company"],
                country=c["country"],
                risk=c["risk"],
                score=c["score"],
                status=c["status"],
                created_str=c["created_str"],
                initials=c["initials"],
                phone="+1 (555) 019-2834",
                address=f"100 Financial Way, {c['country']}",
                date_of_birth="1988-04-12",
            )
            db.add(customer)

        # 3. Seed Documents for Marcus Williams
        marcus_docs = [
            CustomerDocument(customer_id="CUS-28490", title="Government ID", doc_type="Identity document", status="Verified", detail="Passport · Verified · Nov 28"),
            CustomerDocument(customer_id="CUS-28490", title="Proof of address", doc_type="Utility statement", status="Verified", detail="Utility statement · Verified · Nov 28"),
            CustomerDocument(customer_id="CUS-28490", title="Source of funds", doc_type="Supporting evidence", status="In review", detail="Bank statement · In review"),
        ]
        db.add_all(marcus_docs)

        # 4. Seed Business Entities
        biz1 = BusinessEntity(
            customer_id="CUS-28491",
            company_name="Northstar Capital LLC",
            registration_number="DE-892184-C",
            jurisdiction="United States",
            entity_type="LLC",
            tax_id="US-9912849",
            stage="Completed",
            stage_detail="All 4 verification checks passed",
            status="Verified",
            ubo_info="Olivia Chen (100% beneficial ownership)",
        )
        biz2 = BusinessEntity(
            customer_id="CUS-28489",
            company_name="Meridian Trading FZE",
            registration_number="UAE-DXB-4921",
            jurisdiction="United Arab Emirates",
            entity_type="Free Zone Entity",
            tax_id="AE-772194",
            stage="Document review",
            stage_detail="2 of 4 steps completed",
            status="Pending",
            ubo_info="Amina Al-Farsi (75%), Tariq Mansoor (25%)",
        )
        biz3 = BusinessEntity(
            customer_id="CUS-28487",
            company_name="Baltic Ventures OÜ",
            registration_number="EE-14920491",
            jurisdiction="Estonia",
            entity_type="Private Limited Company",
            tax_id="EE-1029410",
            stage="Enhanced due diligence",
            stage_detail="Awaiting analyst review",
            status="In review",
            ubo_info="Helena Petrova (60%), Dmitri Volkov (40%)",
        )
        db.add_all([biz1, biz2, biz3])

        # 5. Seed Verification Records
        v1 = VerificationRecord(
            customer_id="CUS-28489",
            business_id=2,
            verification_type="KYB",
            stage="Document review",
            status="Pending",
            checks_completed=2,
            checks_total=4,
            review_notes="Trade license and memorandum under analyst inspection.",
            reviewer_name="Sarah Mitchell",
        )
        v2 = VerificationRecord(
            customer_id="CUS-28487",
            business_id=3,
            verification_type="KYB",
            stage="Enhanced due diligence",
            status="In review",
            checks_completed=3,
            checks_total=4,
            review_notes="Escalated due to high-risk non-resident ownership structure.",
            reviewer_name="James Wilson",
        )
        db.add_all([v1, v2])

        # 6. Seed Screening Records
        screenings_data = [
            {
                "id": "SCR-90812",
                "customer_id": "CUS-28490",
                "subject": "Marcus Williams",
                "category": "PEP",
                "matched_entity": "Marcus A. Williams",
                "source": "Dow Jones Watchlist",
                "confidence": 96,
                "status": "Needs review",
                "risk": "High",
                "date_str": "Today, 09:40",
                "explanation": "The screened subject has a similar name to a record in Dow Jones Watchlist. Names alone do not establish identity. Corroborate date of birth, jurisdiction and other identifiers before making a decision.",
                "name_match_score": 98,
                "dob_match": "Unverified",
                "nationality_match": "Needs review",
                "source_reliability": "High",
            },
            {
                "id": "SCR-90811",
                "customer_id": "CUS-28487",
                "subject": "Helena Petrova",
                "category": "Sanctions",
                "matched_entity": "Elena Petrova",
                "source": "OFAC SDN",
                "confidence": 89,
                "status": "Escalated",
                "risk": "Critical",
                "date_str": "Today, 08:15",
                "explanation": "High-confidence phonetic correspondence with designated entity affiliate. Immediate freeze on outward transactional facilities recommended.",
                "name_match_score": 91,
                "dob_match": "Match probable",
                "nationality_match": "Needs review",
                "source_reliability": "High",
            },
            {
                "id": "SCR-90810",
                "customer_id": "CUS-28489",
                "subject": "Amina Al-Farsi",
                "category": "Adverse Media",
                "matched_entity": "A. Al Farsi",
                "source": "Global News Index",
                "confidence": 62,
                "status": "Needs review",
                "risk": "Medium",
                "date_str": "Yesterday, 16:29",
                "explanation": "Commercial news mention in maritime freight dispute. Corroborate company tax registration.",
                "name_match_score": 65,
                "dob_match": "Low similarity",
                "nationality_match": "Clear",
                "source_reliability": "Medium",
            },
            {
                "id": "SCR-90809",
                "customer_id": "CUS-28481",
                "subject": "Isabella Rossi",
                "category": "Watchlist",
                "matched_entity": "Isabella M. Rossi",
                "source": "EU Consolidated List",
                "confidence": 78,
                "status": "Needs review",
                "risk": "High",
                "date_str": "Yesterday, 14:06",
                "explanation": "State enterprise executive board association match in synthetic testing catalogue.",
                "name_match_score": 80,
                "dob_match": "Unverified",
                "nationality_match": "Needs review",
                "source_reliability": "High",
            },
            {
                "id": "SCR-90808",
                "customer_id": "CUS-28488",
                "subject": "Daniel Ferreira",
                "category": "Sanctions",
                "matched_entity": "No likely matches",
                "source": "Global Screening Network",
                "confidence": 8,
                "status": "Cleared",
                "risk": "Low",
                "date_str": "Nov 27, 12:02",
                "explanation": "Clean screening check across all sanctions registers. No matching records found.",
                "name_match_score": 8,
                "dob_match": "Clear",
                "nationality_match": "Clear",
                "source_reliability": "High",
            },
        ]

        for s in screenings_data:
            scr = ScreeningRecord(**s)
            db.add(scr)

        # 7. Seed Cases
        cases_data = [
            {"id": "CASE-1042", "customer_name": "Marcus Williams", "risk": "High", "analyst_name": "Sarah Mitchell", "priority": "Urgent", "status": "In progress", "created_str": "Today, 09:42"},
            {"id": "CASE-1041", "customer_name": "Helena Petrova", "risk": "Critical", "analyst_name": "James Wilson", "priority": "Urgent", "status": "Open", "created_str": "Today, 08:17"},
            {"id": "CASE-1040", "customer_name": "Amina Al-Farsi", "risk": "Medium", "analyst_name": "Sarah Mitchell", "priority": "High", "status": "Pending review", "created_str": "Yesterday, 16:31"},
            {"id": "CASE-1039", "customer_name": "Isabella Rossi", "risk": "High", "analyst_name": "Daniel Kim", "priority": "High", "status": "In progress", "created_str": "Yesterday, 14:08"},
            {"id": "CASE-1038", "customer_name": "Ethan Park", "risk": "High", "analyst_name": "Amara Okoye", "priority": "Medium", "status": "Open", "created_str": "Nov 27, 11:54"},
            {"id": "CASE-1037", "customer_name": "Daniel Ferreira", "risk": "Medium", "analyst_name": "Daniel Kim", "priority": "Low", "status": "Resolved", "created_str": "Nov 26, 13:20"},
        ]

        for c in cases_data:
            case = Case(
                id=c["id"],
                customer_name=c["customer_name"],
                risk=c["risk"],
                analyst_name=c["analyst_name"],
                priority=c["priority"],
                status=c["status"],
                created_str=c["created_str"],
            )
            db.add(case)

        # Transactions for CASE-1042
        txs = [
            CaseTransaction(case_id="CASE-1042", title="Cross-border wire transfer", detail="Inbound from Meridian Trading FZE · UAE", risk_level="High", amount_str="$84,500.00", timestamp_str="Today, 08:24"),
            CaseTransaction(case_id="CASE-1042", title="Structured debit settlement", detail="POS merchant batch settlement · London UK", risk_level="Medium", amount_str="$9,420.00", timestamp_str="Yesterday, 18:10"),
            CaseTransaction(case_id="CASE-1042", title="Direct corporate dividend", detail="Capital distribution account · Northstar", risk_level="Low", amount_str="$12,000.00", timestamp_str="Nov 26, 11:05"),
        ]
        db.add_all(txs)

        # 8. Seed Investigation
        inv = Investigation(
            id="INV-2026-0184",
            title="Marcus Williams PEP Screening Match",
            customer_name="Marcus Williams",
            customer_ref="CUS-28490",
            customer_id="CUS-28490",
            analyst_name="Sarah Mitchell",
            status="In progress",
            priority="Urgent",
            alert_trigger="High-confidence PEP match on onboarding screening",
            match_confidence=96,
            transaction_volume="$184,200 (30d)",
            signal_callout="Signal requires human disposition before customer profile can be approved.",
            notes="Customer profile requires verified source of wealth and corporate registry validation before clearing.",
        )
        db.add(inv)

        t1 = InvestigationTimeline(
            investigation_id="INV-2026-0184",
            title="Screening match triggered",
            detail="96% confidence match against PEP database",
            event_time="Today, 09:40",
            tone="rose",
            is_last=False,
        )
        t2 = InvestigationTimeline(
            investigation_id="INV-2026-0184",
            title="Case opened and assigned",
            detail="Assigned to Sarah Mitchell for EDD review",
            event_time="Today, 09:42",
            tone="blue",
            is_last=False,
        )
        t3 = InvestigationTimeline(
            investigation_id="INV-2026-0184",
            title="Identity documents requested",
            detail="Requested utility statement and source of funds verification",
            event_time="Today, 10:15",
            tone="mint",
            is_last=True,
        )
        db.add_all([t1, t2, t3])

        e1 = InvestigationEvidence(
            investigation_id="INV-2026-0184",
            title="Screening Report #SCR-90812",
            detail="Dow Jones PEP match details",
            file_type="PDF",
            file_size="2.4 MB",
        )
        e2 = InvestigationEvidence(
            investigation_id="INV-2026-0184",
            title="Passport Scan",
            detail="Verified biometric passport copy",
            file_type="PDF",
            file_size="1.1 MB",
        )
        e3 = InvestigationEvidence(
            investigation_id="INV-2026-0184",
            title="Bank Statement",
            detail="Last 3 months banking records",
            file_type="PDF",
            file_size="4.8 MB",
        )
        db.add_all([e1, e2, e3])

        # 9. Seed Audit Logs
        audit_data = [
            {"user_name": "Sarah Mitchell", "action": "Escalated screening match", "resource": "SCR-90812 · Marcus Williams", "time_str": "Today, 09:42:18", "ip": "10.24.8.116", "detail": "PEP match routed to CASE-1042 for enhanced due diligence."},
            {"user_name": "James Wilson", "action": "Updated risk assessment", "resource": "CUS-28487 · Helena Petrova", "time_str": "Today, 08:20:04", "ip": "10.24.8.102", "detail": "Risk score changed from 68 to 94 after sanctions match."},
            {"user_name": "System", "action": "Verification completed", "resource": "CUS-28491 · Olivia Chen", "time_str": "Today, 08:12:31", "ip": "—", "detail": "Business verification passed automated KYB checks."},
            {"user_name": "Daniel Kim", "action": "Case assigned", "resource": "CASE-1040 · Amina Al-Farsi", "time_str": "Yesterday, 16:33:09", "ip": "10.24.8.119", "detail": "Assigned to Sarah Mitchell for secondary review."},
            {"user_name": "Amara Okoye", "action": "Customer record viewed", "resource": "CUS-28489 · Meridian Trading FZE", "time_str": "Yesterday, 15:48:42", "ip": "10.24.8.121", "detail": "Customer profile accessed from the business verification queue."},
        ]

        for a in audit_data:
            audit = AuditLog(
                user_name=a["user_name"],
                action=a["action"],
                resource=a["resource"],
                time_str=a["time_str"],
                ip=a["ip"],
                detail=a["detail"],
            )
            db.add(audit)

        db.commit()
        print("TrustLayer database initialized and demo records successfully seeded.")
    finally:
        if should_close:
            db.close()


if __name__ == "__main__":
    seed_database()
