import type { AuditEvent, CaseRecord, Customer, ScreeningRecord } from '@/src/types'

export const customers: Customer[] = [
  { id:'CUS-28491', name:'Olivia Chen', email:'olivia.chen@northstar.co', type:'Business', company:'Northstar Capital LLC', country:'United States', risk:'Low', score:18, status:'Verified', created:'Nov 28, 2026', initials:'OC' },
  { id:'CUS-28490', name:'Marcus Williams', email:'marcus.w@protonmail.com', type:'Individual', country:'United Kingdom', risk:'High', score:78, status:'In review', created:'Nov 28, 2026', initials:'MW' },
  { id:'CUS-28489', name:'Amina Al-Farsi', email:'amina@meridian.ae', type:'Business', company:'Meridian Trading FZE', country:'United Arab Emirates', risk:'Medium', score:52, status:'Pending', created:'Nov 27, 2026', initials:'AA' },
  { id:'CUS-28488', name:'Daniel Ferreira', email:'daniel.f@outlook.com', type:'Individual', country:'Brazil', risk:'Medium', score:46, status:'Verified', created:'Nov 27, 2026', initials:'DF' },
  { id:'CUS-28487', name:'Helena Petrova', email:'h.petrova@baltic.io', type:'Business', company:'Baltic Ventures OÜ', country:'Estonia', risk:'Critical', score:94, status:'In review', created:'Nov 26, 2026', initials:'HP' },
  { id:'CUS-28486', name:'James Okafor', email:'james.okafor@mail.com', type:'Individual', country:'Nigeria', risk:'Low', score:22, status:'Verified', created:'Nov 26, 2026', initials:'JO' },
  { id:'CUS-28485', name:'Sofia Laurent', email:'sofia@atelier-l.com', type:'Business', company:'Atelier Laurent SAS', country:'France', risk:'Low', score:16, status:'Verified', created:'Nov 25, 2026', initials:'SL' },
  { id:'CUS-28484', name:'Ethan Park', email:'ethan.park@gmail.com', type:'Individual', country:'South Korea', risk:'High', score:71, status:'Pending', created:'Nov 25, 2026', initials:'EP' },
  { id:'CUS-28483', name:'Priya Nair', email:'priya@verdant.in', type:'Business', company:'Verdant Foods Pvt Ltd', country:'India', risk:'Medium', score:44, status:'Verified', created:'Nov 24, 2026', initials:'PN' },
  { id:'CUS-28482', name:'Noah Fischer', email:'noah.fischer@hey.com', type:'Individual', country:'Germany', risk:'Low', score:12, status:'Verified', created:'Nov 24, 2026', initials:'NF' },
  { id:'CUS-28481', name:'Isabella Rossi', email:'i.rossi@novabank.it', type:'Business', company:'Nova Bank Partners', country:'Italy', risk:'High', score:82, status:'In review', created:'Nov 23, 2026', initials:'IR' },
  { id:'CUS-28480', name:'Liam O’Connor', email:'liam.oconnor@mail.com', type:'Individual', country:'Ireland', risk:'Low', score:20, status:'Verified', created:'Nov 22, 2026', initials:'LO' },
]
export const cases: CaseRecord[] = [
  { id:'CASE-1042', customer:'Marcus Williams', risk:'High', analyst:'Sarah Mitchell', priority:'Urgent', status:'In progress', created:'Today, 09:42' },
  { id:'CASE-1041', customer:'Helena Petrova', risk:'Critical', analyst:'James Wilson', priority:'Urgent', status:'Open', created:'Today, 08:17' },
  { id:'CASE-1040', customer:'Amina Al-Farsi', risk:'Medium', analyst:'Sarah Mitchell', priority:'High', status:'Pending review', created:'Yesterday, 16:31' },
  { id:'CASE-1039', customer:'Isabella Rossi', risk:'High', analyst:'Daniel Kim', priority:'High', status:'In progress', created:'Yesterday, 14:08' },
  { id:'CASE-1038', customer:'Ethan Park', risk:'High', analyst:'Amara Okoye', priority:'Medium', status:'Open', created:'Nov 27, 11:54' },
  { id:'CASE-1037', customer:'Daniel Ferreira', risk:'Medium', analyst:'Daniel Kim', priority:'Low', status:'Resolved', created:'Nov 26, 13:20' },
]
export const screenings: ScreeningRecord[] = [
  { id:'SCR-90812', subject:'Marcus Williams', category:'PEP', matchedEntity:'Marcus A. Williams', source:'Dow Jones Watchlist', confidence:96, status:'Needs review', risk:'High', date:'Today, 09:40' },
  { id:'SCR-90811', subject:'Helena Petrova', category:'Sanctions', matchedEntity:'Elena Petrova', source:'OFAC SDN', confidence:89, status:'Escalated', risk:'Critical', date:'Today, 08:15' },
  { id:'SCR-90810', subject:'Amina Al-Farsi', category:'Adverse Media', matchedEntity:'A. Al Farsi', source:'Global News Index', confidence:62, status:'Needs review', risk:'Medium', date:'Yesterday, 16:29' },
  { id:'SCR-90809', subject:'Isabella Rossi', category:'Watchlist', matchedEntity:'Isabella M. Rossi', source:'EU Consolidated List', confidence:78, status:'Needs review', risk:'High', date:'Yesterday, 14:06' },
  { id:'SCR-90808', subject:'Daniel Ferreira', category:'Sanctions', matchedEntity:'No likely matches', source:'Global Screening Network', confidence:8, status:'Cleared', risk:'Low', date:'Nov 27, 12:02' },
]
export const auditEvents: AuditEvent[] = [
  { user:'Sarah Mitchell', action:'Escalated screening match', resource:'SCR-90812 · Marcus Williams', time:'Today, 09:42:18', ip:'10.24.8.116', detail:'PEP match routed to CASE-1042 for enhanced due diligence.' },
  { user:'James Wilson', action:'Updated risk assessment', resource:'CUS-28487 · Helena Petrova', time:'Today, 08:20:04', ip:'10.24.8.102', detail:'Risk score changed from 68 to 94 after sanctions match.' },
  { user:'System', action:'Verification completed', resource:'CUS-28491 · Olivia Chen', time:'Today, 08:12:31', ip:'—', detail:'Business verification passed automated KYB checks.' },
  { user:'Daniel Kim', action:'Case assigned', resource:'CASE-1040 · Amina Al-Farsi', time:'Yesterday, 16:33:09', ip:'10.24.8.119', detail:'Assigned to Sarah Mitchell for secondary review.' },
  { user:'Amara Okoye', action:'Customer record viewed', resource:'CUS-28489 · Meridian Trading FZE', time:'Yesterday, 15:48:42', ip:'10.24.8.121', detail:'Customer profile accessed from the business verification queue.' },
]
export const screeningActivity = [
  {day:'Mon', sanctions:38, pep:24, adverse:14}, {day:'Tue', sanctions:46, pep:31, adverse:18},
  {day:'Wed', sanctions:41, pep:26, adverse:20}, {day:'Thu', sanctions:58, pep:34, adverse:16},
  {day:'Fri', sanctions:51, pep:39, adverse:24}, {day:'Sat', sanctions:33, pep:21, adverse:12}, {day:'Sun', sanctions:44, pep:29, adverse:19},
]
export const riskDistribution = [{name:'Low',value:62,color:'#10B981'},{name:'Medium',value:24,color:'#F5B84B'},{name:'High',value:11,color:'#F47B55'},{name:'Critical',value:3,color:'#E85D75'}]
export const investigationTrend = [{day:'Mon',opened:12,resolved:9},{day:'Tue',opened:17,resolved:14},{day:'Wed',opened:14,resolved:12},{day:'Thu',opened:22,resolved:16},{day:'Fri',opened:18,resolved:19},{day:'Sat',opened:9,resolved:11},{day:'Sun',opened:13,resolved:10}]
