export type RiskLevel = 'Low' | 'Medium' | 'High' | 'Critical'
export type VerificationStatus = 'Verified' | 'In review' | 'Pending' | 'Rejected'
export type Customer = { id: string; name: string; email: string; type: 'Individual' | 'Business'; country: string; risk: RiskLevel; score: number; status: VerificationStatus; created: string; initials: string; company?: string }
export type CaseRecord = { id: string; customer: string; risk: RiskLevel; analyst: string; priority: 'Low' | 'Medium' | 'High' | 'Urgent'; status: 'Open' | 'In progress' | 'Pending review' | 'Resolved'; created: string }
export type ScreeningRecord = { id: string; subject: string; category: string; matchedEntity: string; source: string; confidence: number; status: 'Needs review' | 'Cleared' | 'Escalated'; risk: RiskLevel; date: string }
export type AuditEvent = { user: string; action: string; resource: string; time: string; ip: string; detail: string }
export type NavKey = 'Overview' | 'Customers' | 'Business Verification' | 'Screening' | 'Risk Intelligence' | 'Investigations' | 'Cases' | 'Reports' | 'Audit Trail' | 'Settings'
