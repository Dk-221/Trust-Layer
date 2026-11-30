import io
import csv
from typing import Generator
from sqlalchemy.orm import Session
from app.models.customer import Customer
from app.models.case import Case
from app.models.screening import ScreeningRecord
from app.models.audit import AuditLog


def generate_customers_csv(db: Session) -> str:
    output = io.StringIO()
    writer = csv.writer(output)
    writer.writerow(["ID", "Name", "Email", "Type", "Company", "Country", "Risk Level", "Risk Score", "Status", "Created"])
    for c in db.query(Customer).all():
        writer.writerow([c.id, c.name, c.email, c.type, c.company or "", c.country, c.risk, c.score, c.status, c.created_str or ""])
    return output.getvalue()


def generate_cases_csv(db: Session) -> str:
    output = io.StringIO()
    writer = csv.writer(output)
    writer.writerow(["Case ID", "Customer", "Risk", "Analyst", "Priority", "Status", "Created"])
    for case in db.query(Case).all():
        writer.writerow([case.id, case.customer_name, case.risk, case.analyst_name, case.priority, case.status, case.created_str])
    return output.getvalue()


def generate_screenings_csv(db: Session) -> str:
    output = io.StringIO()
    writer = csv.writer(output)
    writer.writerow(["Screening ID", "Subject", "Category", "Matched Entity", "Source", "Confidence", "Status", "Risk", "Date"])
    for s in db.query(ScreeningRecord).all():
        writer.writerow([s.id, s.subject, s.category, s.matched_entity, s.source, s.confidence, s.status, s.risk, s.date_str])
    return output.getvalue()


def generate_audit_csv(db: Session) -> str:
    output = io.StringIO()
    writer = csv.writer(output)
    writer.writerow(["User", "Action", "Resource", "Time", "IP", "Detail"])
    for a in db.query(AuditLog).all():
        writer.writerow([a.user_name, a.action, a.resource, a.time_str, a.ip, a.detail])
    return output.getvalue()


class ReportService:
    @staticmethod
    def export_customers(db: Session) -> str:
        return generate_customers_csv(db)

    @staticmethod
    def export_cases(db: Session) -> str:
        return generate_cases_csv(db)

    @staticmethod
    def export_screenings(db: Session) -> str:
        return generate_screenings_csv(db)

    @staticmethod
    def export_audit(db: Session) -> str:
        return generate_audit_csv(db)


report_service = ReportService()
