-- ==============================================================================
-- Karivio AI SaaS - PostgreSQL 16+ Database Initialization Script
-- Initializes all 10 core tables, sequences, indexes, and default admin seed.
-- ==============================================================================

CREATE TABLE IF NOT EXISTS candidate_profile (
    id VARCHAR(100) PRIMARY KEY,
    full_name TEXT NOT NULL,
    first_name TEXT NOT NULL,
    last_name TEXT NOT NULL,
    headline TEXT,
    email TEXT,
    phone TEXT,
    city TEXT,
    country TEXT DEFAULT 'Indonesia',
    about TEXT,
    expected_salary TEXT DEFAULT '8000000',
    education_json TEXT DEFAULT '[]',
    experiences_json TEXT DEFAULT '[]',
    skills_json TEXT DEFAULT '[]',
    target_keywords_json TEXT DEFAULT '[]',
    personal_info_json TEXT DEFAULT '{}',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS qa_bank (
    id SERIAL PRIMARY KEY,
    category TEXT DEFAULT 'Umum',
    question TEXT NOT NULL,
    answer TEXT NOT NULL,
    match_type TEXT DEFAULT 'contains',
    times_used INTEGER DEFAULT 0,
    user_id TEXT DEFAULT 'usr_demo',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
CREATE INDEX IF NOT EXISTS idx_qa_category ON qa_bank(category);
CREATE INDEX IF NOT EXISTS idx_qa_user ON qa_bank(user_id);

CREATE TABLE IF NOT EXISTS applied_jobs (
    job_id VARCHAR(100) PRIMARY KEY,
    platform TEXT NOT NULL,
    title TEXT NOT NULL,
    company TEXT,
    location TEXT,
    salary_range TEXT DEFAULT '',
    url TEXT NOT NULL,
    status TEXT DEFAULT 'APPLIED',
    notes TEXT DEFAULT '',
    interview_date TEXT DEFAULT '',
    contact_person TEXT DEFAULT '',
    user_id TEXT DEFAULT 'usr_demo',
    applied_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
CREATE INDEX IF NOT EXISTS idx_applied_status ON applied_jobs(status);
CREATE INDEX IF NOT EXISTS idx_applied_platform ON applied_jobs(platform);
CREATE INDEX IF NOT EXISTS idx_applied_user ON applied_jobs(user_id);

CREATE TABLE IF NOT EXISTS pending_questions (
    id SERIAL PRIMARY KEY,
    platform TEXT,
    job_title TEXT,
    question TEXT NOT NULL,
    options_json TEXT,
    suggested_answer TEXT,
    status TEXT DEFAULT 'PENDING',
    user_id TEXT DEFAULT 'usr_demo',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS activity_logs (
    id SERIAL PRIMARY KEY,
    level TEXT DEFAULT 'INFO',
    message TEXT NOT NULL,
    platform TEXT DEFAULT 'SYSTEM',
    user_id TEXT DEFAULT 'usr_demo',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
CREATE INDEX IF NOT EXISTS idx_logs_created ON activity_logs(created_at);
CREATE INDEX IF NOT EXISTS idx_logs_user ON activity_logs(user_id);

CREATE TABLE IF NOT EXISTS app_settings (
    key VARCHAR(100) PRIMARY KEY,
    value TEXT NOT NULL,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS users (
    id VARCHAR(100) PRIMARY KEY,
    email VARCHAR(255) UNIQUE NOT NULL,
    name TEXT NOT NULL,
    password_hash TEXT NOT NULL,
    tier TEXT DEFAULT 'FREE',
    daily_quota INTEGER DEFAULT 5,
    today_applied INTEGER DEFAULT 0,
    quota_reset_date TEXT DEFAULT '',
    is_active BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
CREATE INDEX IF NOT EXISTS idx_users_email ON users(email);

CREATE TABLE IF NOT EXISTS user_sessions (
    token VARCHAR(128) PRIMARY KEY,
    user_id VARCHAR(100) NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    expires_at TIMESTAMP NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
CREATE INDEX IF NOT EXISTS idx_sessions_user ON user_sessions(user_id);

CREATE TABLE IF NOT EXISTS payments (
    id VARCHAR(100) PRIMARY KEY,
    user_id VARCHAR(100) NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    plan TEXT NOT NULL,
    amount INTEGER NOT NULL,
    status TEXT DEFAULT 'PENDING',
    payment_method TEXT DEFAULT 'QRIS',
    payment_url TEXT DEFAULT '',
    external_id TEXT DEFAULT '',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
CREATE INDEX IF NOT EXISTS idx_payments_user ON payments(user_id);
CREATE INDEX IF NOT EXISTS idx_payments_status ON payments(status);

CREATE TABLE IF NOT EXISTS generated_forms (
    id VARCHAR(100) PRIMARY KEY,
    user_id VARCHAR(100) NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    job_title TEXT NOT NULL,
    company_name TEXT NOT NULL,
    portal_type TEXT DEFAULT 'ATS',
    xlsx_path TEXT NOT NULL,
    status TEXT DEFAULT 'GENERATED',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
CREATE INDEX IF NOT EXISTS idx_forms_user ON generated_forms(user_id);

-- Default Settings Seed
INSERT INTO app_settings (key, value) VALUES
    ('daily_limit', '15'),
    ('auto_submit', 'false'),
    ('min_delay', '5'),
    ('max_delay', '12'),
    ('platforms', '["JobStreet","LinkedIn","Glints","Kalibrr"]'),
    ('keywords', '["Fullstack Developer","Backend Developer","Frontend Developer","Software Engineer"]')
ON CONFLICT (key) DO NOTHING;

-- Default User Seed (Alex Morgan - Lead Product Designer)
-- Default demo account (PBKDF2-HMAC-SHA256 hashed)
INSERT INTO users (id, email, name, password_hash, tier, daily_quota, today_applied, is_active) VALUES
    ('usr_demo', 'demo@karivio.app', 'Alex Morgan', '3e2ce477ab67f53f95e54d32095fefab28f8f2b704fb33ad1c7908b8849b8006', 'PRO', 50, 0, TRUE)
ON CONFLICT (id) DO NOTHING;

-- Default Candidate Profile Seed
INSERT INTO candidate_profile (
    id, full_name, first_name, last_name, headline, email, phone, city, country, about, expected_salary,
    education_json, experiences_json, skills_json, target_keywords_json
) VALUES (
    'usr_demo',
    'Alex Morgan',
    'Alex',
    'Morgan',
    'Senior Product & UI/UX Designer | FinTech & Enterprise Specialist',
    'demo@karivio.app',
    '+62 812-0000-0000',
    'Jakarta Selatan',
    'Indonesia',
    'Product Designer dengan pengalaman 6+ tahun mendesain produk SaaS finansial dan B2B berfokus pada conversion rate.',
    '15000000',
    '[{"degree": "S1 Desain Komunikasi Visual", "school": "Institut Teknologi Bandung", "year": "2018"}]',
    '[{"role": "Lead Product Designer", "company": "Tech Finansial Asia", "period": "2021 - Sekarang", "desc": "Memimpin tim desain 5 orang dan merancang ulang alur kredit fintech."}, {"role": "UI/UX Designer", "company": "Digital Solusi Mandiri", "period": "2018 - 2021", "desc": "Mendesain design system dan antarmuka mobile/web enterprise."}]',
    '["UI/UX Design", "Figma", "Design Systems", "User Research", "Wireframing", "Prototyping", "Information Architecture", "Usability Testing", "HTML/CSS Basic"]',
    '["Product Designer", "Lead UI/UX Designer", "Senior Product Designer", "UX Researcher", "Design Lead"]'
) ON CONFLICT (id) DO NOTHING;
