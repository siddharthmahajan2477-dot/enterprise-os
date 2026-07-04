PRAGMA foreign_keys = ON;

INSERT OR IGNORE INTO companies (
    company_id,
    company_name,
    company_code,
    business_type,
    industry,
    country,
    city,
    employee_count,
    created_by
) VALUES
    (1, 'Green Galaxy', 'GG', 'Cafe', 'Food & Beverage', 'India', 'Bengaluru', 24, NULL),
    (2, 'Global Grid', 'GG01', 'Logistics', 'Supply Chain', 'India', 'Delhi', 180, NULL),
    (3, 'OpenAI Works', 'OW', 'IT Company', 'Technology', 'India', 'Hyderabad', 92, NULL);

INSERT OR IGNORE INTO departments (department_id, company_id, department_name) VALUES
    (1, 1, 'Executive'),
    (2, 1, 'HR'),
    (3, 1, 'Finance'),
    (4, 1, 'Cafe'),
    (5, 1, 'Operations'),
    (6, 3, 'Technology');

INSERT OR IGNORE INTO roles (role_id, company_id, department_id, role_name, role_code, reports_to_role) VALUES
    (1, 1, 1, 'Owner', 'OWN', NULL),
    (2, 1, 2, 'HR Manager', 'HR', 1),
    (3, 1, 3, 'CFO', 'CFO', 1),
    (4, 1, 4, 'Cafe Manager', 'MGR', 1),
    (5, 1, 4, 'Waiter', 'EMP', 4),
    (6, 3, 6, 'Software Engineer', 'SE', NULL);

INSERT OR IGNORE INTO users (
    user_id,
    employee_id,
    company_id,
    full_name,
    email,
    phone,
    department_id,
    role_id,
    reports_to,
    status
) VALUES
    (1, 'GGOWN001', 1, 'Maya Rao', 'maya@greengalaxy.example', '+91-90000-00001', 1, 1, NULL, 'active'),
    (2, 'GGHR002', 1, 'Asha Nair', 'asha@greengalaxy.example', '+91-90000-00002', 2, 2, 1, 'active'),
    (3, 'GGCFO003', 1, 'Rohan Mehta', 'rohan@greengalaxy.example', '+91-90000-00003', 3, 3, 1, 'active'),
    (4, 'GGMGR004', 1, 'Kabir Singh', 'kabir@greengalaxy.example', '+91-90000-00004', 4, 4, 1, 'active'),
    (5, 'GGEMP000000001', 1, 'Neha Patel', 'neha@greengalaxy.example', '+91-90000-00005', 4, 5, 4, 'pending');

UPDATE companies SET created_by = 1 WHERE company_id = 1;

INSERT OR IGNORE INTO permissions (role_id, permission_name, access_level) VALUES
    (1, 'manage_company', 'admin'),
    (1, 'view_reports', 'view'),
    (1, 'agent_monitoring', 'manage'),
    (2, 'view_employees', 'view'),
    (2, 'manage_attendance', 'manage'),
    (2, 'manage_payroll', 'manage'),
    (2, 'approve_leaves', 'approve'),
    (3, 'view_finance', 'view'),
    (3, 'approve_payouts', 'approve'),
    (4, 'assign_tasks', 'manage'),
    (4, 'approve_work', 'approve'),
    (5, 'personal_access_only', 'view');

INSERT OR IGNORE INTO join_requests (
    request_id,
    user_id,
    company_id,
    requested_role,
    requested_department,
    reason,
    status,
    reviewed_by
) VALUES
    (1, 5, 1, 'Waiter', 'Cafe', 'Joining floor staff for evening shift', 'pending', NULL);

INSERT OR IGNORE INTO tasks (
    task_id,
    company_id,
    assigned_by,
    assigned_to,
    title,
    description,
    priority,
    deadline,
    status
) VALUES
    (1, 1, 4, 5, 'Prepare table service checklist', 'Complete setup checklist before evening service.', 'medium', '2026-07-03', 'assigned'),
    (2, 1, 1, 3, 'Approve June expense pack', 'Review uploaded bills and approve eligible reimbursements.', 'high', '2026-07-04', 'under_review');

INSERT OR IGNORE INTO meetings (meeting_id, company_id, created_by, title, date, participants, status) VALUES
    (1, 1, 1, 'Weekly operations review', '2026-07-05 10:00:00', '[1,2,3,4]', 'scheduled');

INSERT OR IGNORE INTO attendance (attendance_id, user_id, date, check_in, check_out, status) VALUES
    (1, 4, '2026-07-01', '09:30:00', '18:30:00', 'present'),
    (2, 5, '2026-07-01', NULL, NULL, 'absent');

INSERT OR IGNORE INTO leaves (leave_id, user_id, leave_type, start_date, end_date, reason, status, approved_by) VALUES
    (1, 5, 'Casual', '2026-07-08', '2026-07-09', 'Family event', 'pending', NULL);

INSERT OR IGNORE INTO payroll (payroll_id, user_id, salary, bonus, deductions, final_salary, payment_status, payment_date) VALUES
    (1, 4, 65000, 5000, 2000, 68000, 'pending', NULL),
    (2, 5, 28000, 0, 500, 27500, 'pending', NULL);

INSERT OR IGNORE INTO finance (finance_id, company_id, type, category, amount, description, created_by, proof_file, approval_status) VALUES
    (1, 1, 'revenue', 'Daily Sales', 142000, 'Cafe daily revenue', 4, 'invoices/july-01.pdf', 'manager_approved'),
    (2, 1, 'expense', 'Supplies', 18000, 'Coffee beans and bakery supplies', 4, 'receipts/supplies-01.png', 'pending'),
    (3, 1, 'salary', 'Payroll', 95500, 'July payroll batch', 3, 'payroll/july.xlsx', 'cfo_approved');

INSERT OR IGNORE INTO notifications (notification_id, user_id, title, message, type, status) VALUES
    (1, 2, 'New join request', 'Neha Patel requested Waiter access for Green Galaxy.', 'join_request', 'unread'),
    (2, 5, 'Task assigned', 'Prepare table service checklist was assigned to you.', 'task', 'unread');

INSERT OR IGNORE INTO agents (
    agent_id,
    company_id,
    agent_name,
    agent_type,
    description,
    status,
    health,
    last_run,
    tasks_processed,
    alerts_generated,
    last_insight,
    last_action
) VALUES
    (1, 1, 'Classification Agent', 'classification', 'Classifies incoming enterprise documents, proofs, and feedback.', 'idle', 96, '2026-07-01 09:00:00', 12, 0, 'Incoming finance documents classified for CFO review.', 'classification_complete'),
    (2, 1, 'Task Agent', 'task', 'Monitors overdue tasks, delayed approvals, and blocked work.', 'running', 91, '2026-07-01 10:00:00', 18, 2, 'Two task workflow risks detected.', 'alerted_managers'),
    (3, 1, 'HR Agent', 'hr', 'Monitors attendance, leave flow, hiring queues, and workforce risks.', 'idle', 93, '2026-07-01 10:10:00', 7, 1, 'Attendance and pending leave queues checked.', 'alerted_hr'),
    (4, 1, 'Finance Agent', 'finance', 'Monitors revenue, expenses, overspending, payroll, and profit decline.', 'warning', 78, '2026-07-01 10:15:00', 11, 3, 'Pending expense approvals require CFO attention.', 'sent_finance_alert_to_cfo'),
    (5, 1, 'Risk Agent', 'risk', 'Validates business, compliance, finance, productivity, and performance risks.', 'running', 88, '2026-07-01 10:20:00', 8, 1, 'Finance issue passed to risk validation.', 'risk_validated'),
    (6, 1, 'Security Agent', 'security', 'Monitors suspicious access, permission misuse, and security audit events.', 'idle', 94, '2026-07-01 10:25:00', 4, 0, 'No suspicious permission activity found.', 'security_clear'),
    (7, 1, 'Report Agent', 'report', 'Automates finance, employee, and productivity report generation.', 'idle', 95, '2026-07-01 10:30:00', 5, 1, 'Scheduled leadership reports prepared.', 'reports_generated'),
    (8, 1, 'Notification Agent', 'notification', 'Routes alerts to the correct role-based recipients.', 'idle', 97, '2026-07-01 10:35:00', 22, 0, 'Role-based notification routing verified.', 'notification_routes_verified');

INSERT OR IGNORE INTO reports (report_id, company_id, report_type, generated_by, file_path) VALUES
    (1, 1, 'Finance Report', 3, 'reports/finance-july.pdf'),
    (2, 1, 'Employee Report', 2, 'reports/employees-july.pdf');

INSERT OR IGNORE INTO audit_logs (log_id, company_id, user_id, action, metadata, ip_address) VALUES
    (1, 1, 1, 'company_created', '{"company_code":"GG"}', '127.0.0.1'),
    (2, 1, 2, 'join_request_received', '{"request_id":1}', '127.0.0.1'),
    (3, 1, 3, 'salary_updated', '{"payroll_id":1}', '127.0.0.1');
