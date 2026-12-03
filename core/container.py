"""
core/container.py
Composition root: builds use cases from concrete adapters. Controllers receive them with
FastAPI's Depends(...); tests build the same use cases with in-memory fakes instead.
"""
import uuid
from application.usecases.admin.console import ConfirmPayment, GetAdminOverview, RejectPayment, SetUserTier
from application.usecases.auth.account import DeleteAccount, GetReferralSummary, RevokeSessions
from application.usecases.auth.login import Login
from application.usecases.auth.onboarding import OnboardNewAccount
from application.usecases.auth.password_reset import RequestPasswordReset, ResetPassword
from application.usecases.auth.register import Register
from application.usecases.auth.extension_link import LinkExtension
from application.usecases.auth.session_issuer import SessionIssuer
from application.usecases.billing.activate_trial import ActivateTrial
from application.usecases.billing.create_payment_order import CreatePaymentOrder
from application.usecases.billing.list_payments import ListPayments
from application.usecases.bot.bot import (
    ClearBotLogs,
    GetBotStatus,
    GetRecentLogs,
    GetSafety,
    RunBotWorker,
    StartBot,
    StopBot,
    UpdateSafety,
    VerifyPortalTrial,
)
from application.usecases.health import CheckReadiness
from application.usecases.forms.apply_assist import AutofillFromLink, DraftApplicationEmail, DraftCoverLetter, RecordEmailApplication
from application.usecases.forms.cv import (
    ActivateCvVariant,
    DeleteCvVariant,
    ExportCvPdf,
    LatestCvPdf,
    ListCvVariants,
    QuickTailorPdf,
    TailorCv,
    UpsertCvVariant,
)
from application.usecases.forms.pdf_publisher import PublishPdf
from application.usecases.forms.files import DownloadForm, FillExcelForm, FillSampleForm, ListForms
from application.usecases.forms.interview import EvaluateInterviewAnswer, GenerateInterviewPrep
from application.usecases.forms.jobs import DiscoverJobs, ScoreJobMatch
from application.usecases.profile.import_cv import ImportCv
from application.usecases.profile.profile import (
    DescribeActiveProfile,
    GetAiSettings,
    GetProfile,
    LockVault,
    SaveProfile,
    UnlockVault,
)
from application.usecases.tracker.ai import DraftAnswer, SyncHrMessage
from application.usecases.tracker.applications import (
    CheckJobApplied,
    CreateApplication,
    DeleteApplication,
    GetFollowupTemplates,
    ListAllApplications,
    ListApplications,
    UpdateApplicationDetails,
    UpdateApplicationStatus,
)
from application.usecases.tracker.qa_bank import (
    AnswerPendingQuestion,
    CreateQuestion,
    DeleteQuestion,
    ListPendingQuestions,
    ListQuestions,
    UpdateQuestion,
)
from core.authz import normalize_tier
from core.auth import calculate_unique_code, generate_invoice_no, generate_session_token
from core.database import BASE_DIR, db
from core.deps import CONFIG_PATH, MAX_EXCEL_UPLOAD_BYTES, OUTPUT_DIR, UPLOAD_DIR, _profile_store, add_log, bot_lock, bot_state, unlocked_vault_keys
from infrastructure.adapters.admin import SqlAdminPayments, SqlAdminUsers
from infrastructure.adapters.auth import (
    CandidateProfileInitializer,
    InMemoryLoginThrottle,
    Pbkdf2PasswordHasher,
    SmtpResetLinkSender,
    SqlReferralRepository,
    SqlSessionRepository,
    SqlStarterAnswers,
    SqlUserRepository,
)
from infrastructure.adapters.bot import (
    InMemoryBotSession,
    JobStreetFeed,
    SqlActivityReader,
    SqlBotApplications,
    SqlPortalTrials,
    ThreadRunner,
)
from infrastructure.adapters.forms import (
    AiCoverLetterWriter,
    AtsCvEngine,
    AtsLinkAutofill,
    ChromiumPdfRenderer,
    ConfigOrEnvKeys,
    DiskFormFiles,
    ExcelBiodataFiller,
    GmailEmailDrafter,
    JsonCvVariants,
    KeywordJobMatchEngine,
    MiddlewareRateLimiter,
    SqlGeneratedForms,
    StarInterviewEngine,
    StoredOrVaultedProfiles,
)
from infrastructure.adapters.profile import (
    AuthVaultCrypto,
    CvParserDocuments,
    DictKeyring,
    JsonConfigStore,
    OutputDirFiles,
    PlaywrightAtsCvPdf,
    SqlCandidateRecords,
)
from infrastructure.adapters.tracker import (
    DecryptingCandidateProfiles,
    FollowupTemplateGenerator,
    GeminiAnswerDrafter,
    HrMessageServices,
    SqlApplications,
    SqlQABank,
)
from infrastructure.adapters.billing import SqlActivityLog, SqlPaymentRepository, SqlTrialRepository


# ---- billing ----------------------------------------------------------------------------------
def _file_token() -> str:
    """Random part of every generated file name, so two people acting in the same second never share a path."""
    return uuid.uuid4().hex[:12]


def create_payment_order_usecase() -> CreatePaymentOrder:
    return CreatePaymentOrder(
        payments=SqlPaymentRepository(db.payments),
        activity=SqlActivityLog(db.activity),
        new_invoice_no=generate_invoice_no,
        new_unique_code=calculate_unique_code,
    )


def list_payments_usecase() -> ListPayments:
    return ListPayments(SqlPaymentRepository(db.payments))


def activate_trial_usecase() -> ActivateTrial:
    return ActivateTrial(SqlTrialRepository(db.users), SqlActivityLog(db.activity))


# ---- authentication ---------------------------------------------------------------------------
def _session_issuer() -> SessionIssuer:
    return SessionIssuer(SqlSessionRepository(db.sessions), generate_session_token)


def login_usecase() -> Login:
    return Login(SqlUserRepository(db.users), Pbkdf2PasswordHasher(), InMemoryLoginThrottle(), _session_issuer(),
                 SqlActivityLog(db.activity))


def register_usecase() -> Register:
    onboarding = OnboardNewAccount(CandidateProfileInitializer(), SqlStarterAnswers(db.qa), SqlReferralRepository(db.referrals))
    return Register(SqlUserRepository(db.users), Pbkdf2PasswordHasher(), onboarding, _session_issuer(), SqlActivityLog(db.activity))


def link_extension_usecase() -> LinkExtension:
    activity = SqlActivityLog(db.activity)
    return LinkExtension(_session_issuer(), lambda uid, msg: activity.record("extension", "EXTENSION_LINKED", msg, user_id=uid))


def revoke_sessions_usecase() -> RevokeSessions:
    return RevokeSessions(SqlSessionRepository(db.sessions))


def delete_account_usecase() -> DeleteAccount:
    return DeleteAccount(SqlUserRepository(db.users), Pbkdf2PasswordHasher(), SqlActivityLog(db.activity))


def referral_summary_usecase() -> GetReferralSummary:
    return GetReferralSummary(SqlReferralRepository(db.referrals))


def request_password_reset_usecase() -> RequestPasswordReset:
    return RequestPasswordReset(
        SqlUserRepository(db.users), SqlSessionRepository(db.sessions), SmtpResetLinkSender(), generate_session_token
    )


def reset_password_usecase() -> ResetPassword:
    return ResetPassword(SqlSessionRepository(db.sessions), Pbkdf2PasswordHasher())


# ---- tracker ----------------------------------------------------------------------------------
def _qa() -> SqlQABank:
    return SqlQABank(db.qa)


def _applications() -> SqlApplications:
    return SqlApplications(db.applications)


def _activity() -> SqlActivityLog:
    return SqlActivityLog(db.activity)


def _profiles() -> DecryptingCandidateProfiles:
    return DecryptingCandidateProfiles(db.profiles)


def list_questions_usecase() -> ListQuestions:
    return ListQuestions(_qa())


def create_question_usecase() -> CreateQuestion:
    return CreateQuestion(_qa(), _activity())


def update_question_usecase() -> UpdateQuestion:
    return UpdateQuestion(_qa(), _activity())


def delete_question_usecase() -> DeleteQuestion:
    return DeleteQuestion(_qa())


def list_pending_questions_usecase() -> ListPendingQuestions:
    return ListPendingQuestions(_qa())


def answer_pending_question_usecase() -> AnswerPendingQuestion:
    return AnswerPendingQuestion(_qa(), _activity())


def list_applications_usecase() -> ListApplications:
    return ListApplications(_applications())


def list_all_applications_usecase() -> ListAllApplications:
    return ListAllApplications(_applications())


def check_job_applied_usecase() -> CheckJobApplied:
    return CheckJobApplied(_applications())


def create_application_usecase() -> CreateApplication:
    return CreateApplication(_applications(), _activity())


def update_application_details_usecase() -> UpdateApplicationDetails:
    return UpdateApplicationDetails(_applications(), _activity())


def delete_application_usecase() -> DeleteApplication:
    return DeleteApplication(_applications(), _activity())


def update_application_status_usecase() -> UpdateApplicationStatus:
    return UpdateApplicationStatus(_applications())


def followup_templates_usecase() -> GetFollowupTemplates:
    return GetFollowupTemplates(_applications(), _profiles(), FollowupTemplateGenerator())


def draft_answer_usecase() -> DraftAnswer:
    return DraftAnswer(_profiles(), GeminiAnswerDrafter())


def sync_hr_message_usecase() -> SyncHrMessage:
    return SyncHrMessage(_applications(), _qa(), _profiles(), HrMessageServices(), _activity())


# ---- admin ------------------------------------------------------------------------------------
def admin_overview_usecase() -> GetAdminOverview:
    return GetAdminOverview(SqlAdminPayments(db.payments), SqlAdminUsers(db.users), normalize_tier)


def confirm_payment_usecase() -> ConfirmPayment:
    return ConfirmPayment(SqlAdminPayments(db.payments), SqlActivityLog(db.activity))


def reject_payment_usecase() -> RejectPayment:
    return RejectPayment(SqlAdminPayments(db.payments), SqlActivityLog(db.activity))


def set_user_tier_usecase() -> SetUserTier:
    return SetUserTier(SqlAdminUsers(db.users), SqlActivityLog(db.activity), normalize_tier)


# ---- profile ----------------------------------------------------------------------------------
def get_profile_usecase() -> GetProfile:
    return GetProfile(_profile_store)


def save_profile_usecase() -> SaveProfile:
    return SaveProfile(_profile_store, DictKeyring(unlocked_vault_keys), JsonConfigStore(CONFIG_PATH), SqlActivityLog(db.activity))


def unlock_vault_usecase() -> UnlockVault:
    return UnlockVault(_profile_store, DictKeyring(unlocked_vault_keys), SqlCandidateRecords(db.profiles),
                       AuthVaultCrypto(), SqlActivityLog(db.activity))


def lock_vault_usecase() -> LockVault:
    return LockVault(_profile_store, DictKeyring(unlocked_vault_keys))


def active_profile_usecase() -> DescribeActiveProfile:
    return DescribeActiveProfile(_profile_store)


def ai_settings_usecase() -> GetAiSettings:
    return GetAiSettings(JsonConfigStore(CONFIG_PATH))


def import_cv_usecase() -> ImportCv:
    return ImportCv(_profile_store, CvParserDocuments(), PlaywrightAtsCvPdf(),
                    OutputDirFiles(OUTPUT_DIR, db.generated_forms), SqlActivityLog(db.activity), new_token=_file_token)


# ---- bot --------------------------------------------------------------------------------------
def _bot_session() -> InMemoryBotSession:
    return InMemoryBotSession(bot_state, bot_lock, add_log)


def start_bot_usecase() -> StartBot:
    apps, profiles = SqlBotApplications(db.applications), _profiles()
    worker = RunBotWorker(_bot_session(), profiles, apps, JobStreetFeed())
    return StartBot(_bot_session(), ThreadRunner(), worker, apps, profiles)


def stop_bot_usecase() -> StopBot:
    return StopBot(_bot_session())


def clear_bot_logs_usecase() -> ClearBotLogs:
    return ClearBotLogs(_bot_session(), SqlActivityReader(db.activity))


def bot_status_usecase() -> GetBotStatus:
    return GetBotStatus(_bot_session(), SqlActivityReader(db.activity), SqlBotApplications(db.applications))


def recent_logs_usecase() -> GetRecentLogs:
    return GetRecentLogs(SqlActivityReader(db.activity))


def safety_usecase() -> GetSafety:
    return GetSafety(SqlBotApplications(db.applications))


def update_safety_usecase() -> UpdateSafety:
    return UpdateSafety()


def verify_portal_trial_usecase() -> VerifyPortalTrial:
    return VerifyPortalTrial(SqlPortalTrials(db.users))


# ---- forms, CV, interview, jobs, apply assist -----------------------------------------------
def _doc_profiles() -> StoredOrVaultedProfiles:
    return StoredOrVaultedProfiles(db.profiles)


def _form_files() -> DiskFormFiles:
    return DiskFormFiles(UPLOAD_DIR, OUTPUT_DIR, BASE_DIR)


def _generated_forms() -> SqlGeneratedForms:
    return SqlGeneratedForms(db.generated_forms)


def fill_excel_usecase() -> FillExcelForm:
    return FillExcelForm(_doc_profiles(), ExcelBiodataFiller(), _form_files(), _generated_forms(), _activity(), MAX_EXCEL_UPLOAD_BYTES,
                         new_token=_file_token)


def fill_sample_usecase() -> FillSampleForm:
    return FillSampleForm(_doc_profiles(), ExcelBiodataFiller(), _form_files(), _generated_forms(), _activity(), new_token=_file_token)


def list_forms_usecase() -> ListForms:
    return ListForms(_generated_forms(), _form_files())


def download_form_usecase() -> DownloadForm:
    return DownloadForm(_generated_forms(), _form_files())


def tailor_cv_usecase() -> TailorCv:
    return TailorCv(_doc_profiles(), AtsCvEngine(), ConfigOrEnvKeys())


def export_cv_pdf_usecase() -> ExportCvPdf:
    publisher = PublishPdf(ChromiumPdfRenderer(), _form_files(), _generated_forms(), new_token=_file_token)
    return ExportCvPdf(_doc_profiles(), AtsCvEngine(), publisher, MiddlewareRateLimiter())


def quick_tailor_usecase() -> QuickTailorPdf:
    return QuickTailorPdf(_doc_profiles(), AtsCvEngine(), export_cv_pdf_usecase(), _form_files())


def latest_cv_pdf_usecase() -> LatestCvPdf:
    return LatestCvPdf(_generated_forms(), _form_files(), export_cv_pdf_usecase())


def list_cv_variants_usecase() -> ListCvVariants:
    return ListCvVariants(_doc_profiles(), JsonCvVariants())


def upsert_cv_variant_usecase() -> UpsertCvVariant:
    return UpsertCvVariant(_doc_profiles(), JsonCvVariants())


def activate_cv_variant_usecase() -> ActivateCvVariant:
    return ActivateCvVariant(_doc_profiles(), JsonCvVariants())


def delete_cv_variant_usecase() -> DeleteCvVariant:
    return DeleteCvVariant(JsonCvVariants())


def interview_prep_usecase() -> GenerateInterviewPrep:
    return GenerateInterviewPrep(_doc_profiles(), StarInterviewEngine(), ConfigOrEnvKeys())


def evaluate_answer_usecase() -> EvaluateInterviewAnswer:
    return EvaluateInterviewAnswer(_doc_profiles(), StarInterviewEngine(), ConfigOrEnvKeys())


def score_job_match_usecase() -> ScoreJobMatch:
    return ScoreJobMatch(_doc_profiles(), KeywordJobMatchEngine())


def discover_jobs_usecase() -> DiscoverJobs:
    return DiscoverJobs(_doc_profiles(), KeywordJobMatchEngine(), JobStreetFeed(), _applications())


def autofill_link_usecase() -> AutofillFromLink:
    return AutofillFromLink(_doc_profiles(), AtsLinkAutofill(), ConfigOrEnvKeys(), _applications(), _activity())


def draft_email_usecase() -> DraftApplicationEmail:
    return DraftApplicationEmail(_doc_profiles(), GmailEmailDrafter(), ConfigOrEnvKeys())


def draft_cover_letter_usecase() -> DraftCoverLetter:
    return DraftCoverLetter(_doc_profiles(), AiCoverLetterWriter(), ConfigOrEnvKeys(), MiddlewareRateLimiter())


def record_email_usecase() -> RecordEmailApplication:
    return RecordEmailApplication(_applications(), _activity())


# ---- health -----------------------------------------------------------------------------------
def readiness_usecase() -> CheckReadiness:
    return CheckReadiness(db)
