"""TASAFMIS business-role catalogue → openIMIS right codes.

Version-controlled source for the ``seed_tasaf_roles`` management command. Each entry becomes a
``core.Role`` (``tblRole``, ``is_system = 0`` so it stays UI-editable) with one ``core.RoleRight``
(``tblRoleRight``) per right code.

Right codes are the verified ones harvested from each module's ``apps.py`` ``DEFAULT_CONFIG`` — see
``docs/pssn/Roles/ROLE_RIGHTS_MAPPING.md`` (the source of truth). Codes still marked ``(confirm)`` in
that doc are deliberately excluded here until Phase 1 closes them.

Right-code convention: 6-digit ``MMEEAA`` = module(2) · entity(2) · action(2); action ``01`` search,
``02`` create, ``03`` update, ``04`` delete, ``10+`` special (approve / dispatch / import / run).

``group`` tags the PSSN III core user group (UG01–UG08) purely for traceability to the Guideline;
openIMIS itself has no group concept — the person's workstream lives in FreeIPA/Keycloak upstream.
``pilot`` marks the first-wave subset seeded by default (``--all`` seeds everything).
"""

COUNTRYWIDE_ROLE_NAME = 'Country-wide access (HQ)'

# ── Named right codes ──────────────
# Core / administration
R_USER_SEARCH, R_USER_CREATE, R_USER_DELETE = 121701, 121702, 121704
R_ROLE_SEARCH, R_ROLE_CREATE, R_ROLE_UPDATE, R_ROLE_DELETE = 122001, 122002, 122003, 122004
R_LOC = [121901, 121902, 121903, 121904, 121905, 121906]
R_SCHEMA = [171001, 171002, 171003, 171004]
R_DEDUP = [172001, 172002]
R_FLOW = [240101, 240102, 240103, 240104]
R_VIEW_MASKED = 900101

# Access requests (module 23)
R_AR_SEARCH, R_AR_VIEW = 230101, 230102
R_AR_MANAGER_APPROVE, R_AR_ICT_APPROVE = 230201, 230202
R_AR_PROFILE_MANAGE = 230301  # job-title profiles + section managers

# Individual & household registry
R_INDIV_SEARCH, R_INDIV_CREATE, R_INDIV_UPDATE = 159001, 159002, 159003
R_LEGACY_INDIV_SEARCH, R_LEGACY_GROUP_SEARCH = 260001, 260011
R_RM4_INDIV_SEARCH, R_RM4_GROUP_SEARCH = 260051, 260061  # RM4 archive, read only
R_GROUP_SEARCH, R_GROUP_CREATE = 180001, 180002
R_TARGETING_FORM_VIEW, R_TARGETING_FORM_UPLOAD, R_TARGETING_FORM_DELETE = 180008, 180009, 180010
R_REGISTRY_REPORTS = 180011

# Social protection (benefit plan / enrolment / project)
R_BP_SEARCH, R_BP_CREATE, R_BP_UPDATE = 160001, 160002, 160003
R_ENROL_SEARCH, R_ENROL_CREATE, R_ENROL_UPDATE = 170001, 170002, 170003
R_PROJECT_SEARCH = 209001
R_INDIV_UPDATE_ = 159003 
R_GROUP_UPDATE = 180003
R_GRM_RESOLVE = 127006

# Payment cycle / payroll / reconciliation
R_CYCLE_SEARCH, R_CYCLE_CREATE, R_CYCLE_UPDATE = 200001, 200002, 200003
R_PAYMENT_PLAN_MANAGE = [157102, 157103]
R_PAYROLL_SEARCH, R_PAYROLL_CREATE = 202001, 202002
R_RECON_SEARCH, R_RECON_CREATE = 206001, 206002
R_PAYMENT_PLAN_SEARCH, R_PAYMENT_POINT_SEARCH, R_CONTRIBUTION_PLAN_SEARCH = 157101, 201001, 151201
# Everything the payroll lists load.
R_PAYROLL_READ = [R_PAYROLL_SEARCH, R_PAYMENT_PLAN_SEARCH, R_PAYMENT_POINT_SEARCH, R_BP_SEARCH,
                  R_CONTRIBUTION_PLAN_SEARCH]

# TASAF payment (paylist)
R_PAYLIST_SEARCH, R_PAYLIST_GENERATE, R_PAYLIST_APPROVE, R_PAYLIST_SUBMIT = 270301, 270302, 270303, 270304
R_DISBURSEMENT_SIGN = 270305
R_DISBURSEMENT_RELEASE = 270306
R_PCT_CREATION_APPROVE = 270311  # approve a programme, payment plan or window a PCT Officer made
R_ACCOUNT_SEARCH, R_MUSE_VERIFICATION_SEARCH = 270001, 270601
R_PRE_AUDIT_RUN, R_PRE_AUDIT_VIEW = 270201, 270202
R_PRE_AUDIT_SEND, R_PRE_AUDIT_ANSWER = 270203, 270204
R_ACCOUNT_CHECK = 270104
R_ACCOUNT_DECIDE = 270102
R_RUN_VERIFICATION = 270101  # send accounts for verification (own districts)
R_CLOSURE_VIEW, R_CLOSURE_REQUEST, R_CLOSURE_APPROVE = 271101, 271102, 271103
R_PAA_REVIEW_VIEW, R_PAA_REVIEW_CONFIRM, R_PAA_REVIEW_OVERRIDE = 271001, 271002, 271003
PAYMENT_VIEW = [R_ACCOUNT_SEARCH, R_MUSE_VERIFICATION_SEARCH, R_PAYLIST_SEARCH, R_CYCLE_SEARCH, *R_PAYROLL_READ]
R_PAY_FEEDBACK_SEARCH = 270401
R_SETTINGS_SEARCH, R_SETTINGS_APPROVE = 270901, 270903
R_CHARGES = [270701, 270702]  # see FSP withdrawal charges; propose a change
R_UNAPPLIED_DECIDE, R_UNAPPLIED_OVERRIDE = 270402, 270403
R_PAY_DASHBOARD = 270501
R_PAY_REPORTS = 270801
R_AUDIT_REPORTS = 270802

# Data imports — api_etl (module 95) and legacy_individual (module 26)
R_ETL_RULE_SEARCH, R_ETL_RULE_EXECUTE = 953001, 953002
R_SURVEY_DASHBOARD = 953101
R_LEGACY_IMPORT, R_LEGACY_MATCH_REVIEW, R_LEGACY_PROMOTE = 260021, 260031, 260041
# Registry imports (CSV upload, Survey Solutions pull, PSSN legacy import): PCT Officer and PCT Manager only.
DATA_IMPORT = [R_INDIV_CREATE, R_ETL_RULE_SEARCH, R_ETL_RULE_EXECUTE, R_SURVEY_DASHBOARD,
               R_LEGACY_IMPORT, R_LEGACY_MATCH_REVIEW, R_LEGACY_PROMOTE]

# Grievance
R_GRM = [127000, 127001, 127002, 127003, 127004, 127005, 127006]
R_GRM_INTAKE = [127000, 127001]
R_GRM_SENSITIVE_CLOSE = 127007  # close Critical/High grievances; never the assigned officer
R_GRM_DELETE, R_GRM_COMMENTS_READ = 127003, 127004

R_TRAINING_REPORT = 211301
R_TRAINING_AREA_SEARCH = 210201          # Training Area (programme area) picker
R_TRAINING_PARTICIPANT_CATEGORY_SEARCH = 211001
R_TRAINING_JOB_TITLE_SEARCH = 211101
R_TRAINING_LEVEL_SEARCH = 211401
R_TRAINING_DASHBOARD = 210601
R_TRAINING_TOPIC_SEARCH = 211501
R_TRAINING_QUESTIONS = [211601, 211701, 211702, 211704]  # question sets (read), recorded answers
R_TRAINING_SETUP = [211502, 211503, 211504, 211602, 211603, 211604]  # topics and question sets, kept by HQ
R_TRAINING_RUN = [
    210101, 210102, 210103,                  # trainings
    R_TRAINING_AREA_SEARCH,
    210301, 210302, 210303,                  # trainer profiles
    210401, 210402, 210403, 210404,          # trainer / staff assignments
    210501, 210502, 210504,                  # materials
    R_TRAINING_DASHBOARD,                    # dashboard + calendar
    210701, 210702, 210703, 210704,          # participants / attendance
    210801, 210802, 210804,                  # evidence
    210901, 210902, 210903, 210904,          # sessions + QR check-in
    R_TRAINING_PARTICIPANT_CATEGORY_SEARCH, R_TRAINING_JOB_TITLE_SEARCH, R_TRAINING_LEVEL_SEARCH,
    211201,                                  # staff user groups (staff picker)
    R_TRAINING_TOPIC_SEARCH, *R_TRAINING_QUESTIONS,
    R_TRAINING_REPORT,
]
R_TRAINING_APPROVE = 210110
R_TRAINING_SEARCH = 210101
R_TRAINING_DELETE = 210104
TRAINING_READ = [
    210101, R_TRAINING_AREA_SEARCH, 210301, 210401, 210501, R_TRAINING_DASHBOARD, 210701, 210801, 210901,
    R_TRAINING_PARTICIPANT_CATEGORY_SEARCH, R_TRAINING_JOB_TITLE_SEARCH, R_TRAINING_LEVEL_SEARCH, 211201,
    R_TRAINING_TOPIC_SEARCH, R_TRAINING_REPORT,
]

# Community sessions (module 31)
R_SESSION_VIEW, R_SESSION_MANAGE, R_SESSION_RECORD = 310101, 310102, 310201
R_SESSION_REVIEW, R_SESSION_REPORT = 310301, 310701
R_SESSION_RUN = [R_SESSION_VIEW, R_SESSION_RECORD, R_SESSION_REPORT]

# Communications (module 22): entity → 01 search, 02 create, 03 update, 04 delete
R_COMMS_SEARCH = 220101
R_COMMS_DASHBOARD = 221201
COMMS_WORK_ENTITIES = [2201, 2204, 2205, 2206, 2208, 2210, 2211, 2214, 2215, 2216, 2218, 2219]
COMMS_REFERENCE_ENTITIES = [2202, 2203, 2209, 2213, 2217]
R_COMMS_ATTACHMENT = [220701, 220702]
R_COMMS_ACTIVITY_APPROVE, R_COMMS_CHANNEL_DISPATCH, R_COMMS_POST_PUBLISH = 220110, 220305, 221505
R_COMMS_SEARCH_ALL = [e * 100 + 1 for e in COMMS_WORK_ENTITIES + COMMS_REFERENCE_ENTITIES] + [220701]
R_COMMS_MAKE = [e * 100 + a for e in COMMS_WORK_ENTITIES for a in (2, 3)] + R_COMMS_ATTACHMENT
R_COMMS_DELETE = [e * 100 + 4 for e in COMMS_WORK_ENTITIES] + [220704]
R_COMMS_REFERENCE_MANAGE = [e * 100 + a for e in COMMS_REFERENCE_ENTITIES for a in (2, 3, 4)]
COMMS_READ = R_COMMS_SEARCH_ALL + [R_COMMS_DASHBOARD]

# Tasks: work your own groups' tasks; managing task groups stays with ICT.
R_TASK_SEARCH, R_TASK_UPDATE = 191001, 191003
TASK_WORK = [R_TASK_SEARCH, R_TASK_UPDATE]

# Coordination (module built in this repo; block 2511xx)
R_COORD_SEARCH, R_COORD_CREATE, R_COORD_UPDATE, R_COORD_DELETE = 251101, 251102, 251103, 251104
R_COORD_MANAGER_APPROVE, R_COORD_OFFICER_APPROVE, R_COORD_DEPT_APPROVE = 251110, 251111, 251112
R_COORD_DEPT_MANAGE, R_COORD_DASHBOARD, R_COORD_ADMIN = 251202, 251601, 251901
R_UNIFIED_CALENDAR = 251602

# Case management (module 29). Household/member edits are maker-checker: the maker holds the
# registry update rights, the checker holds R_CASE_PENDING_DECIDE, never both.
R_CASE_CONSOLE, R_CASE_VIEW = 290101, 290102
R_CASE_PAYMENT_CHANGE_SEARCH, R_CASE_ACCOUNT_CORRECTION = 290201, 290205
R_CASE_DEACTIVATION_SEARCH, R_CASE_FOLLOWUP_SEARCH = 290301, 290401
R_CASE_PENDING_SEARCH, R_CASE_PENDING_DECIDE = 290501, 290502
R_CASE_REPORTS = 290601
R_CASE_PENDING_TMU_DECIDE, R_CASE_PENDING_NOTE = 290503, 290504
R_CASE_PENDING_PAYMENT_DECIDE = 290505  # HQ approval of payment-account changes, after the TMO
CASE_READ_ALL = [R_CASE_CONSOLE, R_CASE_VIEW, R_CASE_PAYMENT_CHANGE_SEARCH, R_CASE_ACCOUNT_CORRECTION,
                 R_CASE_DEACTIVATION_SEARCH, R_CASE_FOLLOWUP_SEARCH, R_CASE_PENDING_SEARCH]
CASE_ACCOUNT_FIX = [290203, 290204]  # correct a payment account or its phone
R_CASE_MEMBER_ADD = 290206  # add a member or change the representative
CASE_FIELD_WORK = CASE_READ_ALL + CASE_ACCOUNT_FIX + [R_CASE_MEMBER_ADD, 290302, 290303, 290402, 290403]

# Read-only "search" set used by oversight roles (Auditor / M&E / ED).
READ_ACROSS = [
    R_INDIV_SEARCH, R_GROUP_SEARCH, R_BP_SEARCH, R_ENROL_SEARCH, R_PROJECT_SEARCH,
    R_CYCLE_SEARCH, *R_PAYROLL_READ, R_PAYLIST_SEARCH, R_PAY_FEEDBACK_SEARCH,
    R_GRM[0], 210101, R_COMMS_SEARCH, R_TRAINING_REPORT,
]
DASHBOARDS = [R_PAY_DASHBOARD, R_TRAINING_DASHBOARD, R_COMMS_DASHBOARD, R_COORD_DASHBOARD,
              R_UNIFIED_CALENDAR]

# PSSN I & II and RM4 archives, read-only.
LEGACY_REGISTRY_READ = [R_LEGACY_INDIV_SEARCH, R_LEGACY_GROUP_SEARCH, R_RM4_INDIV_SEARCH, R_RM4_GROUP_SEARCH]

# What a grievance officer reads to investigate a complaint.
GRM_INVESTIGATE = [R_INDIV_SEARCH, R_GROUP_SEARCH, R_BP_SEARCH, R_ENROL_SEARCH, R_PAYLIST_SEARCH, R_ACCOUNT_SEARCH,
                   R_CYCLE_SEARCH, R_PAYROLL_SEARCH, R_CASE_CONSOLE, R_CASE_ACCOUNT_CORRECTION, *LEGACY_REGISTRY_READ]

# What a signer reads to judge a disbursement before signing.
SIGNER_CONTEXT = [R_PAY_DASHBOARD, R_PRE_AUDIT_VIEW, R_PAA_REVIEW_VIEW]

# The bell (see, mark read, preferences) for every role.
PERSONAL_NOTIFICATIONS = [280001, 280002, 280003]


def _role(group, description, rights, pilot=True):
    # De-dup while preserving order.
    seen, ordered = set(), []
    for r in list(rights) + PERSONAL_NOTIFICATIONS:
        if r not in seen:
            seen.add(r)
            ordered.append(int(r))
    return {'group': group, 'description': description, 'rights': ordered, 'pilot': pilot}


# ── The catalogue ──────────────────────────────────────────────────────────────────────────────
ROLE_CATALOGUE = {
    # UG03 — Finance, Disbursement & E-Payment (maker → reviewer → approver kept separate)
    'E-Payment Officer': _role(
        'UG03', 'Prepares payment cycles, payroll and reconciliation, submits released '
                'paylists to MUSE, and accepts or rejects partial name matches. Reports to the '
                'E-Payment Coordinator. Proposes FSP charge changes and approves another officer\'s '
                'settings or charge change, never their own. Reads the registry and case management and '
                'corrects payment accounts. Gives the HQ approval, after the TMO, to payment-account changes '
                'in Pending updates, never their own. Cannot approve paylists.',
        [R_CYCLE_SEARCH, R_CYCLE_CREATE, *R_PAYROLL_READ, R_PAYROLL_CREATE,
         R_RECON_SEARCH, R_RECON_CREATE, R_PAYLIST_SEARCH, R_PAYLIST_SUBMIT, R_VIEW_MASKED,
         R_ACCOUNT_DECIDE, R_CLOSURE_VIEW, R_CLOSURE_REQUEST, R_PAA_REVIEW_VIEW, R_PAY_FEEDBACK_SEARCH,
         R_PAY_REPORTS, R_PAY_DASHBOARD, R_SETTINGS_APPROVE, R_ACCOUNT_CHECK, *R_CHARGES, R_RUN_VERIFICATION,
         R_INDIV_SEARCH, R_GROUP_SEARCH] + LEGACY_REGISTRY_READ + CASE_READ_ALL + CASE_ACCOUNT_FIX
        + [R_CASE_PENDING_PAYMENT_DECIDE]),
    'E-Payment Coordinator': _role(
        'UG03', 'Leads the E-Payment Officers: reviews and reconciles payment work, approves payroll tasks '
                'and payment cycle closure. Cannot sign or submit payments.',
        [R_CYCLE_SEARCH, *R_PAYROLL_READ, R_RECON_SEARCH, R_PAYLIST_SEARCH, R_PAY_FEEDBACK_SEARCH,
         R_CLOSURE_VIEW, R_CLOSURE_APPROVE, R_VIEW_MASKED, R_PAY_DASHBOARD] + TASK_WORK),
    'Payment Approver': _role(
        'UG03', 'Signs paylists. No preparation; the E-Payment Officer submits to MUSE.',
        [R_PAYLIST_APPROVE, R_PAYLIST_SEARCH, R_INDIV_SEARCH, R_GROUP_SEARCH, R_ENROL_SEARCH, R_PAY_DASHBOARD]),

    'Disbursement Manager': _role(
        'UG03', 'Re-checks a signed disbursement and releases its batches to the E-Payment Officer; payees '
                'no longer eligible are dropped, never replaced. Reads the registry (no imports). '
                'Cannot sign or submit.',
        [R_DISBURSEMENT_RELEASE, R_PAYLIST_SEARCH, R_CYCLE_SEARCH, *R_PAYROLL_READ, R_PAY_REPORTS, R_CLOSURE_VIEW,
         R_INDIV_SEARCH, R_GROUP_SEARCH] + LEGACY_REGISTRY_READ + SIGNER_CONTEXT),
    'Disbursement Signer - Director of Programs': _role(
        'UG06', 'Signs the Director of Programs step of a disbursement.',
        [R_DISBURSEMENT_SIGN, R_PAYLIST_SEARCH, R_CYCLE_SEARCH, *R_PAYROLL_READ, R_PAY_REPORTS, R_CLOSURE_VIEW]
        + SIGNER_CONTEXT),
    'Disbursement Signer - Executive Director': _role(
        'UG01', 'Signs the Executive Director step of a disbursement.',
        [R_DISBURSEMENT_SIGN, R_PAYLIST_SEARCH, R_CYCLE_SEARCH, *R_PAYROLL_READ, R_PAY_REPORTS, R_CLOSURE_VIEW]
        + SIGNER_CONTEXT),
    'Disbursement Signer - DFA': _role(
        'UG03', 'Director of Finance and Administration: final sign-off of a disbursement before '
                'the E-Payment Officer submits it to MUSE.',
        [R_DISBURSEMENT_SIGN, R_PAYLIST_SEARCH, R_CYCLE_SEARCH, *R_PAYROLL_READ, R_PAY_REPORTS, R_CLOSURE_VIEW]
        + SIGNER_CONTEXT),

    # UG06 — Programs, PCT & Economic Inclusion
    'PCT Officer': _role(
        'UG06', 'Enrolment maker; plans and runs trainings (submits for approval); raises grievances. '
                'Gives the final HQ approval, after the TMO, to household and member changes in Pending '
                'updates, and releases a district whose PAA review is overdue. Creates programmes, payment '
                'plans and payment windows, each waiting for the PCT Manager\'s approval, and payrolls. '
                'Corrects the pre-audit findings the auditors send and answers them with evidence.',
        [R_ENROL_SEARCH, R_ENROL_CREATE, R_ENROL_UPDATE, R_INDIV_SEARCH, R_GROUP_SEARCH,
         R_BP_CREATE, R_BP_UPDATE, R_PROJECT_SEARCH, *R_PAYMENT_PLAN_MANAGE, R_CYCLE_CREATE, R_PAYROLL_CREATE,
         127000, 127001, 127002, R_ACCOUNT_CHECK, R_VIEW_MASKED] + R_TRAINING_RUN + CASE_READ_ALL
        + [R_CASE_PENDING_TMU_DECIDE, R_PAA_REVIEW_VIEW, R_PAA_REVIEW_OVERRIDE]
        + [R_CYCLE_SEARCH, *R_PAYROLL_READ, R_PRE_AUDIT_VIEW, R_PRE_AUDIT_ANSWER, *LEGACY_REGISTRY_READ,
           R_PAY_DASHBOARD, R_PAY_REPORTS, R_UNIFIED_CALENDAR, R_PAY_FEEDBACK_SEARCH, R_UNAPPLIED_DECIDE,
           R_TARGETING_FORM_VIEW, R_SESSION_VIEW, R_SESSION_REPORT, R_CASE_REPORTS, R_REGISTRY_REPORTS]
        + DATA_IMPORT),
    'PCT Manager': _role(
        'UG06', 'Reviews programme work; owns the Training module: runs and approves trainings. '
                'Opens and closes payment windows, manages payment plans, and submits each payment '
                'window for sign-off. Approves the programmes, payment plans and windows a PCT Officer creates.',
        [R_ENROL_SEARCH, R_BP_SEARCH, R_PROJECT_SEARCH, R_INDIV_SEARCH, R_GROUP_SEARCH,
         127000, R_UNIFIED_CALENDAR, R_TRAINING_APPROVE, R_TRAINING_DELETE] + R_TRAINING_RUN
        + R_TRAINING_SETUP
        + [R_CYCLE_SEARCH, R_CYCLE_CREATE, R_CYCLE_UPDATE, *R_PAYROLL_READ, *R_PAYMENT_PLAN_MANAGE,
           R_PAYLIST_SEARCH, R_PAYLIST_GENERATE, R_PAY_REPORTS, R_ACCOUNT_CHECK, R_VIEW_MASKED,
           R_PCT_CREATION_APPROVE] + TASK_WORK
        + [R_PAA_REVIEW_VIEW, R_PRE_AUDIT_VIEW, R_PAY_DASHBOARD, *LEGACY_REGISTRY_READ, R_PAY_FEEDBACK_SEARCH,
           R_UNAPPLIED_DECIDE, R_UNAPPLIED_OVERRIDE, R_CASE_REPORTS, R_REGISTRY_REPORTS,
           R_TARGETING_FORM_VIEW, R_TARGETING_FORM_DELETE] + CASE_READ_ALL + DATA_IMPORT),

    # UG07 — CSPW / Safeguards / GRM
    'GRM Intake': _role(
        'UG07', 'Registers grievances and initial info; no sensitive-case closure.',
        R_GRM_INTAKE + [R_INDIV_SEARCH, R_GROUP_SEARCH, R_ENROL_SEARCH]),
    'Grievance Officer': _role(
        'UG07', 'Registers, updates and resolves grievances; reads registry, archives, enrolment, '
                'payment and case records. Cannot delete a grievance.',
        [r for r in R_GRM if r != R_GRM_DELETE] + GRM_INVESTIGATE),
    'Grievance Manager': _role(
        'UG07', 'Grievance Officer rights plus closing sensitive (Critical/High) grievances '
                'handled by another officer, assigning grievances to staff, and deleting grievances.',
        R_GRM + [R_GRM_SENSITIVE_CLOSE, R_USER_SEARCH] + GRM_INVESTIGATE),

    # UG08 — Monitoring, Evaluation & Data (read-only across modules + reporting)
    'M&E Officer': _role(
        'UG08', 'Reads approved data across modules; dashboards. No CRUD outside M&E.',
        READ_ACROSS + DASHBOARDS + LEGACY_REGISTRY_READ + [R_SURVEY_DASHBOARD] + CASE_READ_ALL),
    'M&E Manager': _role(
        'UG08', 'Broader cross-module read + reporting/dashboards management.',
        READ_ACROSS + DASHBOARDS + LEGACY_REGISTRY_READ + [R_BP_SEARCH, R_PROJECT_SEARCH, R_SURVEY_DASHBOARD]
        + CASE_READ_ALL),

    # UG05 — ICT, Systems & Digital Delivery (config only; NO business approval)
    'System Administrator': _role(
        'UG05', 'Configures users/roles/locations/schema/flows/dedup. No business approvals.',
        [R_USER_SEARCH, R_USER_CREATE, R_USER_DELETE, R_ROLE_SEARCH, R_ROLE_CREATE, R_ROLE_UPDATE,
         R_ROLE_DELETE, R_AR_PROFILE_MANAGE] + R_LOC + R_SCHEMA + R_FLOW + R_DEDUP),

    # Access-request sign-off — kept out of System Administrator (config only, no approvals).
    'Access Request Sponsor': _role(
        'UG04', 'Department/unit manager sign-off on access requests (MANAGER step).',
        [R_AR_SEARCH, R_AR_VIEW, R_AR_MANAGER_APPROVE]),
    'ICT Access Approver': _role(
        'UG05', 'ICT sign-off on access requests (ICT step). Approval only.',
        [R_AR_SEARCH, R_AR_VIEW, R_AR_ICT_APPROVE]),

    # UG02 — Internal Audit & Assurance (read-only + masked data)
    'Internal Auditor': _role(
        'UG02', 'Reads everything (incl. masked data) and runs the pre-audit checks; sends pre-audit '
                'findings to PCT for correction and accepts, sends back or excludes them. The DIA or IAM '
                'clears the disbursement. Changes nothing else.',
        READ_ACROSS + DASHBOARDS + [R_VIEW_MASKED, R_PRE_AUDIT_VIEW, R_PRE_AUDIT_RUN, R_PRE_AUDIT_SEND,
                                    R_CLOSURE_VIEW, R_PAA_REVIEW_VIEW, R_AUDIT_REPORTS, R_ACCOUNT_SEARCH,
                                    R_PAY_REPORTS, R_SETTINGS_SEARCH, R_GRM_COMMENTS_READ, R_CASE_REPORTS,
                                    R_TARGETING_FORM_VIEW]
        + CASE_READ_ALL + LEGACY_REGISTRY_READ),
    'Disbursement Signer - DIA': _role(
        'UG02', 'Director of Internal Audit (or the Internal Audit Manager): first sign-off of a '
                'disbursement (Director of Internal Audit clearance); may hold districts or households.',
        [R_DISBURSEMENT_SIGN, R_PAYLIST_SEARCH, R_CYCLE_SEARCH, *R_PAYROLL_READ, R_PAY_REPORTS, R_CLOSURE_VIEW]
        + SIGNER_CONTEXT),

    # Field / Directorate tiers that the enrolment approval cascade routes to (Phase 3).
    'Council Coordinator': _role(
        'UG07', 'Endorses council enrolment; registry corrections; resolves council grievances.',
        [R_INDIV_SEARCH, R_INDIV_UPDATE_, R_GROUP_SEARCH, R_GROUP_UPDATE,
         R_ENROL_SEARCH, R_ENROL_UPDATE, R_GRM_RESOLVE, R_PAYLIST_SEARCH]),
    'Director of Programs': _role(
        'UG06', 'Final programme/enrolment approver; benefit-plan setup; training certification.',
        [R_ENROL_SEARCH, R_ENROL_UPDATE, R_BP_SEARCH, R_BP_CREATE, R_BP_UPDATE, R_PROJECT_SEARCH,
         R_INDIV_SEARCH, R_GROUP_SEARCH, R_GRM_RESOLVE, R_TRAINING_SEARCH, R_TRAINING_APPROVE,
         R_TRAINING_REPORT] + DASHBOARDS),

    # PAA household/member data updates: PAAF submits (mobile), TMO approves. Scope to the PAA
    # comes from the user's assigned locations, not the role.
    'PAA Facilitator': _role(
        'UG07', 'PAAF: submits household and member changes (mobile app); they wait for TMO '
                'approval. Tracks own district\'s submissions. Cannot approve.',
        [R_INDIV_SEARCH, R_INDIV_UPDATE, R_GROUP_SEARCH, R_GROUP_UPDATE, R_VIEW_MASKED, 221501]
        + CASE_FIELD_WORK + TRAINING_READ + R_SESSION_RUN + [R_TARGETING_FORM_VIEW, R_TARGETING_FORM_UPLOAD]),
    'TMO': _role(
        'UG07', 'TASAF Monitoring Officer: reviews everything the PSSN Coordinator and PAAF do in '
                'the council and approves or rejects their changes in Pending updates before a '
                'PCT Officer at HQ gives the final approval, and sends their districts\' accounts for '
                'verification. Makes no registry changes.',
        [R_INDIV_SEARCH, R_GROUP_SEARCH, R_ENROL_SEARCH, *LEGACY_REGISTRY_READ, R_GRM[0],
         R_COMMS_SEARCH, R_TRAINING_SEARCH, R_TRAINING_REPORT, *PAYMENT_VIEW, R_PAA_REVIEW_VIEW, R_PAY_REPORTS,
         R_RUN_VERIFICATION]
        + CASE_READ_ALL + [R_CASE_PENDING_DECIDE, R_CASE_PENDING_NOTE, R_VIEW_MASKED, R_TARGETING_FORM_VIEW,
                           R_SESSION_VIEW, R_SESSION_REPORT, R_TRAINING_TOPIC_SEARCH]),
    'TMU Reviewer': _role(
        'UG08', 'Retired: the PCT Officer gives the HQ approval and releases overdue PAA reviews; '
                'this role no longer holds the HQ approval. Block on servers; do not assign.',
        [R_INDIV_SEARCH, R_GROUP_SEARCH, R_ENROL_SEARCH, *LEGACY_REGISTRY_READ,
         R_PAA_REVIEW_VIEW, R_PAA_REVIEW_OVERRIDE]
        + CASE_READ_ALL + [R_VIEW_MASKED]),

    'PSSN Coordinator': _role(
        'UG07', 'Council PSSN Coordinator: updates members and households, works case management, '
                'grievances, communications and trainings in the council; views payment '
                'verification, paylists and payroll there, and confirms the district PAA review '
                'before payment. No data import; changes wait for TMO.',
        [R_INDIV_SEARCH, R_INDIV_UPDATE, R_GROUP_SEARCH, R_GROUP_UPDATE, R_ENROL_SEARCH,
         *LEGACY_REGISTRY_READ, *[r for r in R_GRM if r != R_GRM_DELETE], R_PAY_REPORTS]
        + CASE_FIELD_WORK + R_COMMS_SEARCH_ALL + R_COMMS_MAKE + [R_COMMS_DASHBOARD]
        + R_TRAINING_RUN + R_SESSION_RUN + [R_SESSION_MANAGE, R_SESSION_REVIEW]
        + PAYMENT_VIEW + [R_PAA_REVIEW_VIEW, R_PAA_REVIEW_CONFIRM, R_VIEW_MASKED,
                                              R_TARGETING_FORM_VIEW, R_TARGETING_FORM_UPLOAD]),

    # UG01 — Coordination module approval chain (submit → manager → officer → dept)
    'Coordination Officer (maker)': _role(
        'UG01', 'Creates/updates and submits coordination activities.',
        [R_COORD_SEARCH, R_COORD_CREATE, R_COORD_UPDATE, R_UNIFIED_CALENDAR]),
    'Coordination Line Manager': _role(
        'UG01', 'First approval hop: manager-approve submitted activities.',
        [R_COORD_SEARCH, R_COORD_MANAGER_APPROVE]),
    'Coordination Officer (approver)': _role(
        'UG01', 'Second approval hop: coordination-officer approve.',
        [R_COORD_SEARCH, R_COORD_OFFICER_APPROVE]),
    'Coordination Manager': _role(
        'UG01', 'Final approval hop + department admin/settings for Coordination.',
        [R_COORD_SEARCH, R_COORD_DEPT_APPROVE, R_COORD_DEPT_MANAGE, R_COORD_DASHBOARD,
         R_COORD_ADMIN, R_UNIFIED_CALENDAR]),

    # Data Import Officer retired: imports belong to PCT Officer and PCT Manager.
    # 'Data Import Officer': _role(
    # 'UG08', 'Runs ETL and legacy imports, reviews matches, promotes to the registry. No deletes.',
    # [R_ETL_RULE_SEARCH, R_ETL_RULE_EXECUTE, R_SURVEY_DASHBOARD, *LEGACY_REGISTRY_READ,
    # R_LEGACY_IMPORT, R_LEGACY_MATCH_REVIEW, R_LEGACY_PROMOTE,
    # R_INDIV_SEARCH, R_INDIV_CREATE, R_GROUP_SEARCH]),

    # UG01 — Communications maker-checker (SN 13, 14)
    'Communications Officer': _role(
        'UG01', 'Creates and updates activities, posts, registries and events. Cannot approve, '
                'publish or dispatch.',
        R_COMMS_SEARCH_ALL + R_COMMS_MAKE + [R_COMMS_DASHBOARD, R_UNIFIED_CALENDAR]),
    'Communications Manager': _role(
        'UG01', 'Approves activities, publishes posts, dispatches channels; deletes; manages '
                'reference lists.',
        R_COMMS_SEARCH_ALL + R_COMMS_DELETE + R_COMMS_REFERENCE_MANAGE
        + [R_COMMS_ACTIVITY_APPROVE, R_COMMS_CHANNEL_DISPATCH, R_COMMS_POST_PUBLISH,
           R_COMMS_DASHBOARD, R_UNIFIED_CALENDAR]),
    # Stubs, off until their module exists: uncomment, add rights and re-seed.
    # 'Procurement (stub)': _role('UG01', 'Placeholder — SN 7, 48, 49.', []),
    # 'Legal (stub)': _role('UG01', 'Placeholder — SN 36, 57.', []),
    # 'Registry and Records (stub)': _role('UG04', 'Placeholder — SN 6, 42, 50, 51, 52.', []),
    # 'Supplies, Inventory and Transport (stub)': _role('UG04', 'Placeholder — SN 8, 39, 53, 63.', []),
    # 'Corporate Administration (stub)': _role('UG04', 'Placeholder — SN 1, 5, 41.', []),
    # 'ICT Support and Development (stub)': _role('UG05', 'Placeholder — SN 9, 34, 54, 56, 59.', []),
    # 'CSPW and Field Safeguards (stub)': _role('UG07', 'Placeholder — SN 15, 16, 45, 46, 47.', []),
    # 'Targeted Infrastructure (stub)': _role('UG07', 'Placeholder — SN 60, 61.', []),

    # Directors' read-only drill-in, one per directorate (PSSN III organogram).
    'Executive Viewer': _role(
        'UG01', 'Executive Director: reads every directorate and coordination. No edits, no masked data.',
        READ_ACROSS + DASHBOARDS + LEGACY_REGISTRY_READ + R_COMMS_SEARCH_ALL
        + [R_BP_SEARCH, R_PROJECT_SEARCH, R_COORD_SEARCH, R_SURVEY_DASHBOARD]),
    'Finance and Administration Viewer': _role(
        'UG03', 'Director of Finance and Administration: reads payment work down to the household, '
                'and access requests. No edits.',
        [R_CYCLE_SEARCH, *R_PAYROLL_READ, R_RECON_SEARCH, R_PAYLIST_SEARCH, R_PAY_FEEDBACK_SEARCH,
         R_PAY_DASHBOARD, R_INDIV_SEARCH, R_GROUP_SEARCH, R_ENROL_SEARCH, R_AR_SEARCH, R_AR_VIEW]),
    'Delivery Systems Viewer': _role(
        'UG05', 'Director of IT and Delivery Systems: reads M&E scope, the TMO queue, communications '
                'and system set-up. No edits.',
        READ_ACROSS + DASHBOARDS + LEGACY_REGISTRY_READ + R_COMMS_SEARCH_ALL
        + [R_BP_SEARCH, R_PROJECT_SEARCH, R_CASE_CONSOLE, R_CASE_VIEW, R_CASE_PENDING_SEARCH,
           R_USER_SEARCH, R_ROLE_SEARCH, R_LOC[0], R_AR_SEARCH, R_AR_VIEW, R_ETL_RULE_SEARCH,
           R_SURVEY_DASHBOARD]),
    'Programs Viewer': _role(
        'UG06', 'Director of Programs: reads registry, enrolment, training, grievances and case '
                'management. No edits.',
        [R_INDIV_SEARCH, R_GROUP_SEARCH, R_BP_SEARCH, R_ENROL_SEARCH, R_PROJECT_SEARCH, 210101,
         R_TRAINING_REPORT, R_TRAINING_DASHBOARD, R_GRM[0], R_PAYLIST_SEARCH]
        + LEGACY_REGISTRY_READ + CASE_READ_ALL),

    # Any manager or director, on top of their own role.
    'Registry Viewer': _role(
        'UG01', 'Reads members and households, with the PSSN I/II and RM4 archives. No edits, no masked data.',
        [R_INDIV_SEARCH, R_GROUP_SEARCH] + LEGACY_REGISTRY_READ),
    'Reports Viewer': _role(
        'UG01', 'Opens the Reports menu: grievance, payment, case management and registry reports. No edits.',
        [R_GRM[0], R_PAY_REPORTS, R_CASE_REPORTS, R_REGISTRY_REPORTS]),

    # Marker role, no rights: holders get every district.
    COUNTRYWIDE_ROLE_NAME: _role(
        'UG05', 'Country-wide location access: the user is given every district. Grants no rights.',
        []),
}

# Field roles held by council staff; every other staff role is TASAF (TMU) staff.
FIELD_ROLE_NAMES = {'PSSN Coordinator', 'PAA Facilitator', 'Council Coordinator'}


def _add_basic_reads(catalogue):
    """Every role reads Training and Communications; TASAF (TMU) staff also get the Unified calendar."""
    for name, entry in catalogue.items():
        if name == COUNTRYWIDE_ROLE_NAME:
            continue
        basics = TRAINING_READ + COMMS_READ + ([] if name in FIELD_ROLE_NAMES else [R_UNIFIED_CALENDAR])
        entry['rights'] = _role(entry['group'], '', entry['rights'] + basics)['rights']


_add_basic_reads(ROLE_CATALOGUE)

PILOT_ROLE_NAMES = [name for name, entry in ROLE_CATALOGUE.items() if entry['pilot']]
