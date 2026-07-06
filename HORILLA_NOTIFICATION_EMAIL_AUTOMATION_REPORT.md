# Horilla Notification, Email, and Automation Report

Source reviewed: `/home/hodorinfo1/Desktop/HRMS1/horilla-hr`

Note: Kuch apps mein duplicate/legacy files bhi mile, jaise `attendance/views.py` aur `attendance/views/views.py`, ya `recruitment/views.py` aur `recruitment/views/views.py`. Same behavior ko table mein merge karke likha gaya hai.

## Part 1 - In-app Notifications

Notification model `notifications/models.py` mein `Notification` class `AbstractNotification` ko extend karti hai. Notification send karne ke liye mostly `notifications.signals.notify.send(...)` use hua hai. Important fields: `sender`, `recipient`, `verb`, `icon`, `redirect`.

| Module | Event | Trigger type | Recipient | Channel | Message / Type | Template name |
|---|---|---|---|---|---|---|
| Attendance | Attendance validate | View | Employee | Notification | `Your attendance for the date ... is validated` | N/A |
| Attendance | Attendance revalidation request | View | Reporting manager | Notification | `{employee} requested revalidation for ... attendance` | N/A |
| Attendance | Overtime approve | View | Employee | Notification | `Your ... attendance overtime approved` | N/A |
| Attendance | Attendance update request created | View | Reporting manager | Notification | `{employee}'s attendance update request ... is created` | N/A |
| Attendance | Attendance request validated | View | Employee and manager | Notification | `Your attendance request ... is validated` / `{employee}'s attendance request ... is validated` | N/A |
| Attendance | Attendance request rejected | View | Employee | Notification | `Your attendance request ... is rejected` | N/A |
| Attendance | Attendance request comment | View | Employee / manager | Notification | `Your attendance request has received a comment` | N/A |
| Leave | Leave request created | View | Reporting manager / condition manager | Notification | `You have a new leave request to validate` | N/A |
| Leave | Leave request updated | View | Reporting manager | Notification | `Leave request updated for {employee}` | N/A |
| Leave | Leave request approved | View | Employee / next approval manager | Notification | `Your Leave request has been approved` / new validation message | N/A |
| Leave | Leave request rejected/cancelled | View | Employee | Notification | `Your leave request has been rejected` | N/A |
| Leave | Leave type assigned | View | Employee | Notification | `New leave type is assigned to you` | N/A |
| Leave | Available leave updated | View | Employee | Notification | `Your {leave_type} leave type updated` | N/A |
| Leave | Leave allocation request created/updated | View | Reporting manager | Notification | `New leave allocation request created...` / `Leave allocation request updated...` | N/A |
| Leave | Leave allocation approved/rejected | View | Employee | Notification | `Your leave allocation request has been approved/rejected` | N/A |
| Leave | Leave comments | View | Employee / manager | Notification | `... request has received a comment` | N/A |
| Employee | Document request created | View | Selected employees | Notification | `{user} requested a document` | N/A |
| Employee | Employee uploaded document | View | Reporting manager | Notification | `{employee} uploaded a document` | N/A |
| Employee | Work details updated | View | Employee | Notification | `Your work details has been updated` | N/A |
| Employee | Disciplinary action | View | Affected employee | Notification | `Disciplinary action is taken on you` | N/A |
| Payroll | Reimbursement requested | Form/View | Manager | Notification | `You have a new reimbursement request to approve for {employee}` | N/A |
| Payroll | Payslip generated | View | Employee | Notification | `Payslip has been generated for you` | N/A |
| Payroll | Reimbursement approved/rejected/deleted | View | Employee | Notification | `Your reimbursement request has been approved/rejected/deleted` | N/A |
| Payroll | Reimbursement comment | View | Employee / manager | Notification | `... reimbursement request has received a comment` | N/A |
| Recruitment | Recruitment manager added/removed | View | Recruitment manager | Notification | `You are chosen as one of recruitment manager` / removed message | N/A |
| Recruitment | Stage manager added/removed | View | Stage manager | Notification | `You are chosen as a stage manager` / removed message | N/A |
| Recruitment | Candidate moved to stage | View | Stage/recruitment managers | Notification | `New candidate arrived on stage ...` | N/A |
| Recruitment | Interview scheduled | View | Interviewers | Notification | `You are scheduled as an interviewer...` | N/A |
| Recruitment | Candidate note added | View | Related users | Notification | `{user} has added a note on the candidate...` | N/A |
| Onboarding | Stage/task manager assigned | View | Manager users | Notification | `You are chosen as onboarding stage/task manager` | N/A |
| Onboarding | Candidate task/stage updated | View | Related onboarding users | Notification | `The task/stage ... was updated` | N/A |
| Offboarding | Resignation requested | View/Form | Reporting manager | Notification | `{employee} requested for resignation` | N/A |
| Offboarding | Offboarding/stage manager assigned | View | Manager users | Notification | `You are chosen as an offboarding manager` | N/A |
| Offboarding | Employee added/removed/stage changed | View | Employee | Notification | Added/removed/stage changed message | N/A |
| Offboarding | Offboarding task assigned/status updated | Model/View | Employee / task managers | Notification | Task assigned/status changed message | N/A |
| Offboarding | Resignation status updated | View | Employee | Notification | `Resignation request has been {status}` | N/A |
| PMS / Performance | Bonus points awarded | View/Model | Employee | Notification | `You have been awarded ... bonus points` | N/A |
| PMS / Performance | OKR assigned/updated | View | Employee / objective managers | Notification | `You got an OKR` / `OKR ... updated` | N/A |
| PMS / Performance | Objective status changed | View | Employee | Notification | Objective status changed message | N/A |
| PMS / Performance | Feedback / anonymous feedback | View | Feedback participants / employee | Notification | Feedback received message | N/A |
| PMS / Performance | Key result created/updated | View | Employee | Notification | `You got an Key Result` / `Your Key Result updated` | N/A |
| PMS / Performance | Meeting created | View | Employees/managers/attendees | Notification | Added to meeting / answerable employee message | N/A |
| Helpdesk | Ticket assigned | View | Assignees | Notification | `You have been assigned to a new Ticket` | N/A |
| Helpdesk | Ticket status changed/deleted | View | Assignees | Notification | Status changed / ticket deleted | N/A |
| Helpdesk | Claim approved/rejected | View | Claimed employee / ticket owner | Notification | Claim assigned/rejected message | N/A |
| Asset | Asset request approved/rejected | View | Employee | Notification | `Your asset request has been approved/rejected` | N/A |
| Asset | Asset return requested | View | Permissioned users | Notification | `Return request for ... initiated from ...` | N/A |
| Asset | Asset/document expiry | Scheduler | Owner/employee | Notification | Expiry reminder | N/A |

## Part 2 - Emails

Emails do jagah se jaati hain:

1. Hardcoded views/threading classes se.
2. `MailAutomation` rules se, jahan `HorillaMailTemplate` linked hota hai.

### Hardcoded Emails

| Module | Event | Trigger type | Recipient | Channel | Subject | Template name |
|---|---|---|---|---|---|---|
| Leave | Leave request created | Hardcoded thread/view | Reporting manager | Email | `Leave request has been requested by {owner}` | `base/mail_templates/leave_request_template.html` |
| Leave | Leave request created confirmation | Hardcoded thread/view | Employee | Email | `Leave request created successfully` | `base/mail_templates/leave_request_template.html` |
| Leave | Leave approved | Hardcoded thread/view | Employee | Email | `The Leave request has been successfully approved` | `base/mail_templates/leave_request_template.html` |
| Leave | Leave rejected | Hardcoded thread/view | Employee | Email | `The Leave request has been rejected` | `base/mail_templates/leave_request_template.html` |
| Leave | Leave cancellation | Hardcoded thread/view | Reporting manager and employee | Email | `Leave request cancellation` / cancellation confirmation | `base/mail_templates/leave_request_template.html` |
| Helpdesk | Ticket created | Hardcoded thread/view | Department manager and owner | Email | `Ticket created raised on your department` / success message | `helpdesk/mail_templates/ticket_mail.html` |
| Helpdesk | Ticket status changed | Hardcoded thread/view | Assignees, owner, department manager | Email | `The Status of the Ticket has been updated` | `helpdesk/mail_templates/ticket_mail.html` |
| Helpdesk | Ticket deleted | Hardcoded thread/view | Assignees, owner, department manager | Email | `The Ticket has been deleted` | `helpdesk/mail_templates/ticket_mail.html` |
| Helpdesk | Assignee added/removed | Hardcoded thread/view | Added/removed assignee | Email | `You have been assigned to a Ticket` / `You have been removed from a Ticket` | `helpdesk/mail_templates/ticket_mail.html` |
| Payroll | Payslip emailed | Hardcoded view/thread | Employee | Email | `Hello, {employee} Your Payslips is Ready!` | `payroll/mail_templates/default.html` |
| Onboarding | Candidate onboarding portal mail | Hardcoded view | Candidate | Email | `Hello {candidate}, Congratulations on your selection!` | `onboarding/mail_templates/default.html` |
| Onboarding | Manual onboarding mail | View/manual | Candidate | Email | Subject from form | Body from form |
| Recruitment | Candidate acknowledgement/manual mail | View/manual | Candidate | Email | Subject from form | Body from form / optional `HorillaMailTemplate` attachment |
| Employee | Not-in/out bulk/manual mail | View/manual | Employee | Email | Subject from form | Body may use `HorillaMailTemplate` |
| Base | Password reset | Form | User email | Email | Password reset subject template | Django password reset templates |
| Base | OTP | View | User email | Email | `Your OTP Code` | Inline/body |
| Base | Mail server test | View | Test recipient | Email | `Test mail from Horilla` | Inline/body |

### MailAutomation Emails / Notifications

These rules are loaded from `load_data/mail_automations.json` and use templates from `load_data/mail_templates.json`.

| Module | Event | Trigger type | Recipient | Channel | Subject / Title | Template name |
|---|---|---|---|---|---|---|
| Leave | Leave request created | Automation `on_create` | Reporting manager | Email | `Review Leave Request - {{ instance.employee_id }} ({{ instance.requested_days }} Days)` | `Leave Request Template` |
| Leave | Leave allocation request created | Automation `on_create` | Reporting manager | Email | `Review Leave Allocation Request - {{ instance.employee_id }}` | `Leave Allocation Request Template` |
| Recruitment | Candidate created | Automation `on_create` | Recruitment managers / stage managers | Email | `New Candidate Automation` | `Candidate Added Template` |
| Recruitment | Interview scheduled | Automation `on_create` | Reporting-manager relation | Email | `Interview Automation` | `Interview Template` |
| Recruitment | Recruitment manager assigned | Automation `on_create` | Recruitment managers | Notification | `Recruitment Manager Automation` | `Add As Recruitment Manager Template` |
| Recruitment | Stage manager assigned | Automation `on_create` | Stage managers | Both | `Stage Manager Automation` | `Add As Stage Manager Template` |
| Recruitment | Candidate hired | Automation `on_update` | Candidate | Email | `Offer of Employment at {{instance.get_company}}` | `Offer letter Automation` |
| Recruitment | Candidate hired notification | Automation `on_update` | Recruitment managers | Notification | `Candidate {{instance.get_full_name}} is Hired.` | `Candidate Hired Notification Automation` |
| Recruitment | Application received | Automation `on_create` | Candidate | Email | `Application Received for {{ instance.get_job_position}} - {{ instance.get_company }}` | `Application Received Template` |
| PMS / Performance | OKR updated | Automation `on_update` | Objective managers | Notification | `OKR for {{instance.employee_id}} has been updated by {{self.get_full_name}}` | `OKR Updated Automation` |
| Employee | Employee created | Automation `on_create` | Employee | Email | `Access your HRMS Portal` | `Employee Portal Access Template` |
| Recruitment | Candidate tracking portal | Automation `on_update` | Candidate | Email | `Track your recruitment progress at {{instance.get_company}}` | `Candidate Self Tracking Portal Automation` |
| Base | Work type request created | Automation `on_create` | Reporting manager | Email | `Review Work Type Request - {{instance.employee_id}}` | `Work Type Request Template` |
| Base | Shift request created | Automation `on_create` | Reporting manager | Email | `Review Shift Request - {{instance.employee_id}}` | `Shift Request Template` |
| Recruitment | Candidate rejected | Automation `on_create` | Candidate | Email | `Application Status Update - {{ instance.job_position_id }}` | `Application Status - Not Selected` |
| Attendance | Late come created | Automation `on_create` | Employee and reporting manager | Email | `Late Come Notification {{ instance.employee_id }}` | `Late Come Notification` |
| Helpdesk | Ticket created | Automation `on_create` | Ticket owner | Email | `New Ticket Assigned to You: {{ instance.title }}` | `Ticket Mail Template` |
| Helpdesk | Ticket comment created | Automation `on_create` | Ticket owner | Email | `Ticket Comment Notification {{instance.ticket.title}}` | `Ticket Comment Mail Template` |
| Payroll | Reimbursement approved | Automation `on_update` | Employee | Email | `Reimbursement Approved {{ instance.title }}` | `Reimbursement Mail Template` |

## Part 3 - HorillaAutomation Engine Configured Triggers

`MailAutomation` model file: `horilla_automations/models.py`

| Config area | Supported values / behavior |
|---|---|
| Trigger field | `trigger` |
| Trigger choices | `on_create`, `on_update`, `on_delete` |
| Actual signal wiring | Engine connects `post_save`, custom `post_bulk_update`, `pre_save`, and `pre_bulk_update` for previous-instance tracking |
| Implemented behavior | `on_create` works on created object. `on_update` works when tracked fields/conditions match changed data. `on_delete` exists as a choice, but target-model delete handling was not wired in the inspected engine. |
| Delivery channel | `email`, `notification`, `both` |
| Recipient field | `mail_to` |
| Extra recipients | `also_sent_to` employee M2M |
| Template | `mail_template` FK to `HorillaMailTemplate` |
| Attachments | `template_attachments` M2M to `HorillaMailTemplate`, rendered as PDF attachments |
| Conditions | `equal`, `notequal`, `lt`, `gt`, `le`, `ge`, `icontains` |
| Condition storage | `condition_html`, `condition_querystring`, `condition` |
| Email subject source | `MailAutomation.title`, rendered through Django template |
| Email body source | `HorillaMailTemplate.body` or `mail_details` |
| Notification body source | Rendered body converted to plain text |
| Notification icon | Hardcoded as `person-remove` in automation send path |

### Registered / Preconfigured Automation Models

| Model path | Used for |
|---|---|
| `leave.models.LeaveRequest` | Leave request review email |
| `leave.models.LeaveAllocationRequest` | Leave allocation review email |
| `recruitment.models.Candidate` | Candidate added, offer letter, application received, tracking portal |
| `recruitment.models.InterviewSchedule` | Interview automation |
| `recruitment.models.Recruitment` | Recruitment manager notification |
| `recruitment.models.Stage` | Stage manager email/notification |
| `pms.models.EmployeeKeyResult` | OKR update notification |
| `employee.models.Employee` | Employee portal access email |
| `base.models.WorkTypeRequest` | Work type request email |
| `base.models.ShiftRequest` | Shift request email |
| `recruitment.models.RejectedCandidate` | Candidate rejection email |
| `attendance.models.AttendanceLateComeEarlyOut` | Late come email |
| `helpdesk.models.Ticket` | Ticket assignment email |
| `helpdesk.models.Comment` | Ticket comment email |
| `payroll.models.models.Reimbursement` | Reimbursement approved email |

### Admin-configurable Rules

Admin panel se custom automation rule configure karne ke liye ye cheezein possible hain:

| Configurable item | Meaning |
|---|---|
| Model | Kis model par automation chalegi |
| Trigger | Create/update/delete choice |
| Condition | Field based condition, for example equal, not equal, greater than, contains |
| Recipient path | Related employee/candidate/reporting manager email |
| Delivery channel | Email, notification, or both |
| Subject/title | Template-rendered subject |
| Body template | Linked `HorillaMailTemplate` |
| Extra recipients | `also_sent_to` employees |
| Attachments | Extra `HorillaMailTemplate` PDFs |

## Part 4 - Hardcoded vs Configurable

| Type | Where found | Examples |
|---|---|---|
| Hardcoded in-app notifications | Direct `notify.send(...)` inside app views/models/schedulers | Attendance validation, leave approval/rejection, employee document upload, reimbursement status, recruitment manager/stage manager changes, onboarding/offboarding events, helpdesk ticket events, asset expiry |
| Hardcoded emails | Direct email/threading classes in app code | Leave request emails, helpdesk ticket emails, payroll payslip email, onboarding candidate email, recruitment manual acknowledgement, password reset, OTP |
| Configurable automation notifications/emails | `MailAutomation` plus `HorillaMailTemplate` plus `horilla_automations/signals.py` | Leave request email, candidate emails, OKR update notification, employee portal access email, late come email, ticket email, reimbursement approved email |
| Admin configurable | Mail automation admin/forms | Model, trigger, condition, recipient, template, channel, extra recipients, attachments |

## Summary

- In-app notifications ka major part hardcoded hai through `notify.send(...)`.
- Emails mixed hain: kuch direct hardcoded threads/views se jaati hain, aur kuch `MailAutomation` rules se configurable hain.
- `HorillaMailTemplate` mainly automation body, manual mail body, and attachment PDF rendering ke liye use hota hai.
- `MailAutomation` admin panel model-based rules support karta hai, but inspected engine mein `on_delete` choice hone ke bawajood delete trigger target models ke liye properly wired nahi dikha.
