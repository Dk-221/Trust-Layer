# TrustLayer API Integration Mapping Document

This document maps all pages, views, and components in the TrustLayer frontend to the corresponding backend REST API endpoints, HTTP methods, request payloads, response payloads, and database tables involved.

---

## 1. Authentication & User Management

### 1.1 Login
- **Frontend Page / Component**: `/login`, `AuthScreen(mode='login')`, `Modal(kind='auth')`
- **Frontend Service**: `authService.login({ email, password })`
- **Backend Endpoint**: `POST /api/v1/auth/login`
- **HTTP Method**: `POST`
- **Request Structure**:
```json
{
  "email": "sarah.mitchell@northstar.com",
  "password": "Password123!"
}
```
- **Response Structure**:
```json
{
  "access_token": "eyJhbGciOi...",
  "token_type": "bearer",
  "user": {
    "id": "usr_01h...",
    "name": "Sarah Mitchell",
    "email": "sarah.mitchell@northstar.com",
    "role": "Compliance Analyst",
    "initials": "SM",
    "created_at": "2026-11-28T09:00:00Z"
  }
}
```
- **Database Tables Involved**: `users`, `roles`, `audit_logs`

---

### 1.2 User Registration
- **Frontend Page / Component**: `/register`, `AuthScreen(mode='register')`
- **Frontend Service**: `authService.register({ name, email, password })`
- **Backend Endpoint**: `POST /api/v1/auth/register`
- **HTTP Method**: `POST`
- **Request Structure**:
```json
{
  "name": "Sarah Mitchell",
  "email": "sarah.mitchell@northstar.com",
  "password": "Password123!",
  "role": "Compliance Analyst"
}
```
- **Response Structure**:
```json
{
  "access_token": "eyJhbGciOi...",
  "token_type": "bearer",
  "user": {
    "id": "usr_01h...",
    "name": "Sarah Mitchell",
    "email": "sarah.mitchell@northstar.com",
    "role": "Compliance Analyst",
    "initials": "SM"
  }
}
```
- **Database Tables Involved**: `users`, `roles`, `audit_logs`

---

### 1.3 Current User Info
- **Frontend Page / Component**: All pages (TopBar profile, Sidebar avatar, Header)
- **Frontend Service**: `authService.me()`
- **Backend Endpoint**: `GET /api/v1/auth/me`
- **HTTP Method**: `GET`
- **Headers**: `Authorization: Bearer <token>`
- **Response Structure**:
```json
{
  "id": "usr_01h...",
  "name": "Sarah Mitchell",
  "email": "sarah.mitchell@northstar.com",
  "role": "Compliance Analyst",
  "initials": "SM"
}
```
- **Database Tables Involved**: `users`, `roles`

---

### 1.4 Password Recovery
- **Frontend Page / Component**: `/forgot-password`, `AuthScreen(mode='forgot')`
- **Frontend Service**: `authService.forgotPassword(email)`
- **Backend Endpoint**: `POST /api/v1/auth/forgot-password`
- **HTTP Method**: `POST`
- **Request Structure**:
```json
{
  "email": "sarah.mitchell@northstar.com"
}
```
- **Response Structure**:
```json
{
  "message": "If the email is registered, password reset instructions have been sent."
}
```
- **Database Tables Involved**: `users`, `audit_logs`

---

## 2. Customers Management

### 2.1 List Customers (with search, filter, sorting, pagination)
- **Frontend Page / Component**: `CustomersView`, `TrustLayerApp`
- **Frontend Service**: `customerService.list(params)`
- **Backend Endpoint**: `GET /api/v1/customers`
- **HTTP Method**: `GET`
- **Query Parameters**:
  - `query`: string (search by name, email, ID, company)
  - `status`: string (`Verified`, `In review`, `Pending`, `Rejected`)
  - `risk`: string (`Low`, `Medium`, `High`, `Critical`)
  - `customer_type`: string (`Individual`, `Business`)
  - `sort_by`: string (`name`, `risk`, `created`)
  - `sort_dir`: string (`asc`, `desc`)
  - `page`: integer (default 1)
  - `limit`: integer (default 50)
- **Response Structure**:
```json
{
  "items": [
    {
      "id": "CUS-28491",
      "name": "Olivia Chen",
      "email": "olivia.chen@northstar.co",
      "type": "Business",
      "company": "Northstar Capital LLC",
      "country": "United States",
      "risk": "Low",
      "score": 18,
      "status": "Verified",
      "created": "Nov 28, 2026",
      "initials": "OC"
    }
  ],
  "total": 12,
  "page": 1,
  "pages": 2,
  "summary": {
    "verified": 7,
    "pending": 2,
    "in_review": 3,
    "elevated_risk": 4
  }
}
```
- **Database Tables Involved**: `customers`, `business_entities`, `risk_assessments`

---

### 2.2 Get Customer Details (Profile, Risk, Documents, Timeline, History)
- **Frontend Page / Component**: `CustomerProfile`
- **Frontend Service**: `customerService.get(id)`
- **Backend Endpoint**: `GET /api/v1/customers/{customer_id}`
- **HTTP Method**: `GET`
- **Response Structure**:
```json
{
  "id": "CUS-28491",
  "name": "Olivia Chen",
  "email": "olivia.chen@northstar.co",
  "type": "Business",
  "company": "Northstar Capital LLC",
  "country": "United States",
  "risk": "Low",
  "score": 18,
  "status": "Verified",
  "created": "Nov 28, 2026",
  "initials": "OC",
  "factors": [
    { "label": "Geographic exposure", "score": 28 },
    { "label": "Identity & verification", "score": 18 },
    { "label": "Screening results", "score": 12 },
    { "label": "Transaction behavior", "score": 34 }
  ],
  "documents": [
    { "id": "doc_1", "title": "Government ID", "detail": "Identity document · Verified · Nov 28", "status": "Verified" },
    { "id": "doc_2", "title": "Proof of address", "detail": "Utility statement · Verified · Nov 28", "status": "Verified" },
    { "id": "doc_3", "title": "Source of funds", "detail": "Supporting evidence · In review", "status": "In review" }
  ],
  "screenings": [
    { "id": "SCR-90812", "category": "PEP", "source": "Dow Jones Watchlist", "date": "Today, 09:40", "risk": "High", "status": "Needs review" }
  ],
  "timeline": [
    { "title": "Ongoing screening completed", "detail": "Global sanctions, PEP and adverse media checks", "time": "Today, 09:40", "tone": "mint" },
    { "title": "Risk profile refreshed", "detail": "Risk score assessed at 18 · Low risk", "time": "Today, 09:39", "tone": "blue" },
    { "title": "Customer record created", "detail": "Onboarding workflow initiated", "time": "Nov 28, 2026", "tone": "slate", "last": true }
  ],
  "related_cases": [
    { "id": "CASE-1042", "title": "Enhanced due diligence", "status": "In progress" }
  ]
}
```
- **Database Tables Involved**: `customers`, `business_entities`, `customer_documents`, `screening_records`, `risk_assessments`, `risk_factors`, `cases`, `audit_logs`

---

### 2.3 Create Customer
- **Frontend Page / Component**: `Modal(kind='customer')`, Topbar "Add customer" button
- **Frontend Service**: `customerService.create(data)`
- **Backend Endpoint**: `POST /api/v1/customers`
- **HTTP Method**: `POST`
- **Request Structure**:
```json
{
  "name": "Alexander Hayes",
  "email": "alex.hayes@example.com",
  "type": "Individual",
  "country": "Canada",
  "company": null
}
```
- **Response Structure**:
```json
{
  "id": "CUS-28492",
  "name": "Alexander Hayes",
  "email": "alex.hayes@example.com",
  "type": "Individual",
  "company": null,
  "country": "Canada",
  "risk": "Low",
  "score": 14,
  "status": "Pending",
  "created": "Today",
  "initials": "AH"
}
```
- **Database Tables Involved**: `customers`, `business_entities`, `risk_assessments`, `verification_records`, `audit_logs`

---

### 2.4 Update Customer
- **Frontend Page / Component**: `CustomerProfile`, actions menu
- **Frontend Service**: `customerService.update(id, data)`
- **Backend Endpoint**: `PATCH /api/v1/customers/{customer_id}`
- **HTTP Method**: `PATCH`
- **Request Structure**:
```json
{
  "status": "Verified",
  "risk": "Low",
  "score": 18
}
```
- **Response Structure**:
```json
{
  "id": "CUS-28491",
  "status": "Verified",
  "risk": "Low",
  "score": 18,
  ...
}
```
- **Database Tables Involved**: `customers`, `audit_logs`

---

## 3. Business Verification (KYB)

### 3.1 Verification Queue & KPIs
- **Frontend Page / Component**: `VerificationView`
- **Frontend Service**: `customerService.verificationQueue()`
- **Backend Endpoint**: `GET /api/v1/businesses/verification-queue`
- **HTTP Method**: `GET`
- **Response Structure**:
```json
{
  "kpis": [
    { "label": "Awaiting review", "value": "128", "color": "amber" },
    { "label": "In progress", "value": "42", "color": "blue" },
    { "label": "Completed today", "value": "316", "color": "mint" },
    { "label": "Average review time", "value": "4.2h", "color": "violet" }
  ],
  "queue": [
    {
      "id": "CUS-28490",
      "name": "Marcus Williams",
      "company": null,
      "type": "Individual",
      "status": "In review",
      "risk": "High",
      "score": 78,
      "created": "Nov 28, 2026",
      "initials": "MW",
      "stage": "Enhanced due diligence",
      "stage_detail": "Awaiting analyst review"
    }
  ]
}
```
- **Database Tables Involved**: `customers`, `business_entities`, `verification_records`

---

### 3.2 Business Entity Details & Create
- **Backend Endpoint**: `GET /api/v1/businesses/{business_id}`, `POST /api/v1/businesses`
- **Database Tables Involved**: `business_entities`, `customers`, `audit_logs`

---

## 4. Screening Engine

### 4.1 List Screening Records
- **Frontend Page / Component**: `ScreeningView`
- **Frontend Service**: `screeningService.list(params)`
- **Backend Endpoint**: `GET /api/v1/screening`
- **HTTP Method**: `GET`
- **Query Parameters**: `category`, `subject`, `status`
- **Response Structure**:
```json
[
  {
    "id": "SCR-90812",
    "subject": "Marcus Williams",
    "category": "PEP",
    "matchedEntity": "Marcus A. Williams",
    "source": "Dow Jones Watchlist",
    "confidence": 96,
    "status": "Needs review",
    "risk": "High",
    "date": "Today, 09:40"
  }
]
```
- **Database Tables Involved**: `screening_records`, `screening_matches`

---

### 4.2 Run Subject Screening
- **Frontend Page / Component**: `ScreeningView` (controls & modal), `trustlayer-app.tsx` (`handleScreening`)
- **Frontend Service**: `screeningService.run(subject, category)`
- **Backend Endpoint**: `POST /api/v1/screening/run`
- **HTTP Method**: `POST`
- **Request Structure**:
```json
{
  "subject": "Marcus Williams",
  "category": "All categories"
}
```
- **Response Structure**:
```json
{
  "record_id": "SCR-90813",
  "subject": "Marcus Williams",
  "category": "PEP",
  "matchedEntity": "Marcus A. Williams",
  "source": "Dow Jones Watchlist",
  "confidence": 96,
  "status": "Needs review",
  "risk": "High",
  "date": "Today, 09:40",
  "explanation": "Subject name closely matches Marcus A. Williams in the Dow Jones Watchlist PEP database.",
  "matches": [
    {
      "matched_entity": "Marcus A. Williams",
      "source": "Dow Jones Watchlist",
      "category": "PEP",
      "confidence": 96,
      "details": "Former state secretary, jurisdictional overlap."
    }
  ]
}
```
- **Database Tables Involved**: `screening_records`, `screening_matches`, `audit_logs`

---

### 4.3 Review Screening Match / Disposition & Analyst Notes
- **Frontend Page / Component**: `ScreeningDetail`
- **Frontend Service**: `screeningService.review(id, { decision, notes })`
- **Backend Endpoint**: `POST /api/v1/screening/{screening_id}/review`
- **HTTP Method**: `POST`
- **Request Structure**:
```json
{
  "decision": "Cleared", // or "Escalated", "Confirmed"
  "notes": "Verified date of birth and passport; not the individual listed on the sanctions list."
}
```
- **Response Structure**:
```json
{
  "id": "SCR-90812",
  "status": "Cleared",
  "decision": "Cleared",
  "notes": "Verified date of birth and passport; not the individual listed on the sanctions list.",
  "updated_at": "2026-11-30T10:00:00Z"
}
```
- **Database Tables Involved**: `screening_records`, `audit_logs`

---

## 5. Risk Intelligence & Scoring Engine

### 5.1 Risk Distribution & Breakdown
- **Frontend Page / Component**: `Overview`, `RiskView`
- **Frontend Service**: `riskService.distribution()`, `riskService.activity()`
- **Backend Endpoint**: `GET /api/v1/risk/overview`
- **HTTP Method**: `GET`
- **Response Structure**:
```json
{
  "portfolio_health_score": 82,
  "total_customers": 24891,
  "growth_rate": "12.8%",
  "distribution": [
    { "name": "Low", "value": 62, "color": "#10B981" },
    { "name": "Medium", "value": 24, "color": "#F5B84B" },
    { "name": "High", "value": 11, "color": "#F47B55" },
    { "name": "Critical", "value": 3, "color": "#E85D75" }
  ],
  "factors": [
    { "name": "Geographic exposure", "count": "184 elevated", "score": 38 },
    { "name": "Business activity", "count": "92 elevated", "score": 24 },
    { "name": "Screening matches", "count": "41 unresolved", "score": 76 },
    { "name": "Transaction behavior", "count": "25 flagged", "score": 54 }
  ],
  "history": [
    { "day": "Nov 01", "risk": 48 },
    { "day": "Nov 05", "risk": 44 },
    { "day": "Nov 09", "risk": 47 },
    { "day": "Nov 13", "risk": 39 },
    { "day": "Nov 17", "risk": 42 },
    { "day": "Nov 21", "risk": 36 },
    { "day": "Nov 25", "risk": 40 },
    { "day": "Nov 30", "risk": 34 }
  ]
}
```
- **Database Tables Involved**: `customers`, `risk_assessments`, `risk_factors`

---

### 5.2 Assess Customer Risk
- **Frontend Page / Component**: `CustomerProfile`, `RiskView`
- **Backend Endpoint**: `POST /api/v1/risk/assess`
- **HTTP Method**: `POST`
- **Request Structure**:
```json
{
  "customer_id": "CUS-28490"
}
```
- **Response Structure**:
```json
{
  "customer_id": "CUS-28490",
  "risk_score": 78,
  "risk_level": "High",
  "factors": [
    { "label": "Geographic exposure", "score": 74 },
    { "label": "Identity & verification", "score": 52 },
    { "label": "Screening results", "score": 73 },
    { "label": "Transaction behavior", "score": 34 }
  ],
  "explanation": "High risk driven by PEP watchlist match and cross-border transactions."
}
```
- **Database Tables Involved**: `customers`, `risk_assessments`, `risk_factors`, `audit_logs`

---

## 6. Cases & Investigations

### 6.1 List Cases
- **Frontend Page / Component**: `CasesView`, `Overview`
- **Frontend Service**: `caseService.list(params)`
- **Backend Endpoint**: `GET /api/v1/cases`
- **HTTP Method**: `GET`
- **Query Parameters**: `query`, `status`, `priority`, `risk`
- **Response Structure**:
```json
[
  {
    "id": "CASE-1042",
    "customer": "Marcus Williams",
    "risk": "High",
    "analyst": "Sarah Mitchell",
    "priority": "Urgent",
    "status": "In progress",
    "created": "Today, 09:42"
  }
]
```
- **Database Tables Involved**: `cases`, `customers`, `users`

---

### 6.2 Update Case (Status, Priority, Analyst, Notes)
- **Frontend Page / Component**: `CasesView`, `CaseDetailModal`
- **Frontend Service**: `caseService.update(id, changes)`
- **Backend Endpoint**: `PATCH /api/v1/cases/{case_id}`
- **HTTP Method**: `PATCH`
- **Request Structure**:
```json
{
  "status": "Resolved",
  "analyst": "Sarah Mitchell",
  "priority": "Urgent",
  "resolution_notes": "Reviewed identity documents and cleared match."
}
```
- **Response Structure**:
```json
{
  "id": "CASE-1042",
  "customer": "Marcus Williams",
  "risk": "High",
  "analyst": "Sarah Mitchell",
  "priority": "Urgent",
  "status": "Resolved",
  "created": "Today, 09:42"
}
```
- **Database Tables Involved**: `cases`, `case_notes`, `audit_logs`

---

### 6.3 Investigation Details & AI Assistant
- **Frontend Page / Component**: `InvestigationView`
- **Frontend Service**: `investigationService.assistant(prompt, investigationId)`
- **Backend Endpoint**: `POST /api/v1/investigations/assistant`
- **HTTP Method**: `POST`
- **Request Structure**:
```json
{
  "prompt": "Generate a concise case summary",
  "investigation_id": "INV-2026-0184"
}
```
- **Response Structure**:
```json
{
  "prompt": "Generate a concise case summary",
  "suggestion": "Case INV-2026-0184 involves Marcus Williams (CUS-28490). Trigger: 96% confidence PEP match. Recommended next step: Request secondary identity corroboration and evaluate cross-border flow origin before resolving.",
  "model_used": "deterministic-compliance-ruleset (or gemini-pro if configured)",
  "disclaimer": "Do not use AI output as a final compliance decision."
}
```
- **Database Tables Involved**: `investigations`, `cases`, `customers`, `audit_logs`

---

## 7. Analytics & Dashboard

### 7.1 Overview Dashboard Stats
- **Frontend Page / Component**: `Overview`
- **Frontend Service**: `analyticsService.overview()`
- **Backend Endpoint**: `GET /api/v1/analytics/overview`
- **HTTP Method**: `GET`
- **Response Structure**:
```json
{
  "kpis": [
    { "label": "Total customers", "value": "24,891", "delta": "+12.8%", "color": "mint", "note": "vs. last month" },
    { "label": "Pending verification", "value": "128", "delta": "−8.2%", "color": "amber", "note": "vs. last month" },
    { "label": "High-risk customers", "value": "342", "delta": "+3.4%", "color": "rose", "note": "requires attention" },
    { "label": "Active investigations", "value": "18", "delta": "4 urgent", "color": "blue", "note": "across 6 analysts" }
  ],
  "screeningActivity": [
    { "day": "Mon", "sanctions": 38, "pep": 24, "adverse": 14 },
    { "day": "Tue", "sanctions": 46, "pep": 31, "adverse": 18 },
    { "day": "Wed", "sanctions": 41, "pep": 26, "adverse": 20 },
    { "day": "Thu", "sanctions": 58, "pep": 34, "adverse": 16 },
    { "day": "Fri", "sanctions": 51, "pep": 39, "adverse": 24 },
    { "day": "Sat", "sanctions": 33, "pep": 21, "adverse": 12 },
    { "day": "Sun", "sanctions": 44, "pep": 29, "adverse": 19 }
  ],
  "riskDistribution": [
    { "name": "Low", "value": 62, "color": "#10B981" },
    { "name": "Medium", "value": 24, "color": "#F5B84B" },
    { "name": "High", "value": 11, "color": "#F47B55" },
    { "name": "Critical", "value": 3, "color": "#E85D75" }
  ],
  "investigationTrend": [
    { "day": "Mon", "opened": 12, "resolved": 9 },
    { "day": "Tue", "opened": 17, "resolved": 14 },
    { "day": "Wed", "opened": 14, "resolved": 12 },
    { "day": "Thu", "opened": 22, "resolved": 16 },
    { "day": "Fri", "opened": 18, "resolved": 19 },
    { "day": "Sat", "opened": 9, "resolved": 11 },
    { "day": "Sun", "opened": 13, "resolved": 10 }
  ],
  "complianceScore": {
    "score": 98.4,
    "delta": "+2.1%",
    "cdd_identity": "99.2%",
    "ongoing_screening": "98.7%",
    "sla_adherence": "96.8%"
  }
}
```
- **Database Tables Involved**: `customers`, `screening_records`, `cases`, `investigations`

---

## 8. Audit Trail & Reports

### 8.1 Audit Log
- **Frontend Page / Component**: `AuditView`, `Overview` (recent audit activity)
- **Frontend Service**: `reportService.audit(params)`
- **Backend Endpoint**: `GET /api/v1/audit-logs`
- **HTTP Method**: `GET`
- **Query Parameters**: `query`, `limit`, `offset`
- **Response Structure**:
```json
[
  {
    "user": "Sarah Mitchell",
    "action": "Escalated screening match",
    "resource": "SCR-90812 · Marcus Williams",
    "time": "Today, 09:42:18",
    "ip": "10.24.8.116",
    "detail": "PEP match routed to CASE-1042 for enhanced due diligence."
  }
]
```
- **Database Tables Involved**: `audit_logs`

---

### 8.2 Reports & CSV Export
- **Frontend Page / Component**: `ReportsView`
- **Frontend Service**: `reportService.export(reportType)`
- **Backend Endpoint**: `GET /api/v1/reports/export?type=customers|screening|cases|audit`
- **HTTP Method**: `GET`
- **Response**: CSV stream or JSON structured records for download.
- **Database Tables Involved**: `customers`, `screening_records`, `cases`, `audit_logs`

---

## 9. Settings & Team

### 9.1 Team Members List
- **Frontend Page / Component**: `SettingsView`
- **Backend Endpoint**: `GET /api/v1/users`
- **HTTP Method**: `GET`
- **Response Structure**:
```json
[
  { "id": "usr_1", "initials": "SM", "name": "Sarah Mitchell", "title": "Senior compliance analyst", "role": "Admin" },
  { "id": "usr_2", "initials": "JW", "name": "James Wilson", "title": "Compliance analyst", "role": "Compliance Analyst" },
  { "id": "usr_3", "initials": "DK", "name": "Daniel Kim", "title": "Risk operations", "role": "Compliance Analyst" },
  { "id": "usr_4", "initials": "AO", "name": "Amara Okoye", "title": "Compliance reviewer", "role": "Viewer" }
]
```
- **Database Tables Involved**: `users`, `roles`
