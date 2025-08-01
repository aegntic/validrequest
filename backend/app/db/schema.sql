-- g00gle-me Database Schema
-- Version: 2.0
-- Description: Production-ready database schema with comprehensive tables for users, searches, roles, and audit trails

-- Enable required extensions
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";
CREATE EXTENSION IF NOT EXISTS "pgcrypto";

-- Drop existing tables in correct order (if they exist)
DROP TABLE IF EXISTS audit_logs CASCADE;
DROP TABLE IF EXISTS saved_searches CASCADE;
DROP TABLE IF EXISTS search_results CASCADE;
DROP TABLE IF EXISTS searches CASCADE;
DROP TABLE IF EXISTS api_keys CASCADE;
DROP TABLE IF EXISTS user_roles CASCADE;
DROP TABLE IF EXISTS roles CASCADE;
DROP TABLE IF EXISTS users CASCADE;

-- Create custom types
CREATE TYPE search_status AS ENUM ('pending', 'processing', 'completed', 'failed', 'cached');
CREATE TYPE role_type AS ENUM ('admin', 'user', 'premium', 'moderator', 'viewer');
CREATE TYPE audit_action AS ENUM ('create', 'read', 'update', 'delete', 'login', 'logout', 'api_call');
CREATE TYPE search_result_type AS ENUM ('email', 'profile', 'host', 'ip', 'phone', 'address');

-- Users table
CREATE TABLE users (
    id SERIAL PRIMARY KEY,
    email VARCHAR(255) UNIQUE NOT NULL,
    username VARCHAR(255) UNIQUE NOT NULL,
    full_name VARCHAR(255),
    hashed_password VARCHAR(255) NOT NULL,
    is_active BOOLEAN DEFAULT TRUE,
    is_superuser BOOLEAN DEFAULT FALSE,
    is_verified BOOLEAN DEFAULT FALSE,
    
    -- Profile information
    bio TEXT,
    avatar_url VARCHAR(500),
    phone_number VARCHAR(50),
    company VARCHAR(255),
    location VARCHAR(255),
    
    -- Authentication tracking
    last_login TIMESTAMP WITH TIME ZONE,
    failed_login_attempts INTEGER DEFAULT 0,
    locked_until TIMESTAMP WITH TIME ZONE,
    email_verified_at TIMESTAMP WITH TIME ZONE,
    password_changed_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    
    -- Two-factor authentication
    two_factor_enabled BOOLEAN DEFAULT FALSE,
    two_factor_secret VARCHAR(255),
    
    -- API rate limiting
    api_calls_today INTEGER DEFAULT 0,
    last_api_call TIMESTAMP WITH TIME ZONE,
    rate_limit_tier VARCHAR(50) DEFAULT 'free',
    
    -- User preferences (JSON)
    preferences JSONB DEFAULT '{}',
    
    -- Timestamps
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    
    -- Indexes
    INDEX idx_users_email (email),
    INDEX idx_users_username (username),
    INDEX idx_users_is_active (is_active),
    INDEX idx_users_created_at (created_at)
);

-- Roles table
CREATE TABLE roles (
    id SERIAL PRIMARY KEY,
    name VARCHAR(100) UNIQUE NOT NULL,
    role_type role_type NOT NULL DEFAULT 'user',
    description TEXT,
    permissions JSONB DEFAULT '[]',
    
    -- Rate limiting specific to role
    rate_limit_multiplier INTEGER DEFAULT 1,
    max_api_keys INTEGER DEFAULT 5,
    max_searches_per_day INTEGER DEFAULT 100,
    max_bulk_searches INTEGER DEFAULT 10,
    
    -- Feature flags
    can_export BOOLEAN DEFAULT TRUE,
    can_use_api BOOLEAN DEFAULT TRUE,
    can_bulk_search BOOLEAN DEFAULT FALSE,
    requires_email_verification BOOLEAN DEFAULT TRUE,
    
    -- Timestamps
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    
    -- Indexes
    INDEX idx_roles_name (name),
    INDEX idx_roles_type (role_type)
);

-- User-Role association table
CREATE TABLE user_roles (
    id SERIAL PRIMARY KEY,
    user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    role_id INTEGER NOT NULL REFERENCES roles(id) ON DELETE CASCADE,
    
    -- Additional permissions specific to this user-role assignment
    extra_permissions JSONB DEFAULT '[]',
    
    -- Time-based role assignment
    granted_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    expires_at TIMESTAMP WITH TIME ZONE,
    granted_by INTEGER REFERENCES users(id),
    
    -- Constraints
    UNIQUE(user_id, role_id),
    
    -- Indexes
    INDEX idx_user_roles_user_id (user_id),
    INDEX idx_user_roles_role_id (role_id),
    INDEX idx_user_roles_expires_at (expires_at)
);

-- Searches table
CREATE TABLE searches (
    id SERIAL PRIMARY KEY,
    search_id VARCHAR(255) UNIQUE NOT NULL DEFAULT uuid_generate_v4()::TEXT,
    user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    
    -- Search details
    query TEXT NOT NULL,
    query_type VARCHAR(50) NOT NULL,
    status search_status DEFAULT 'pending',
    confidence_score FLOAT DEFAULT 0.0,
    
    -- Search parameters
    deep_search BOOLEAN DEFAULT FALSE,
    sources_requested JSONB DEFAULT '[]',
    filters JSONB DEFAULT '{}',
    
    -- Timing
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    started_at TIMESTAMP WITH TIME ZONE,
    completed_at TIMESTAMP WITH TIME ZONE,
    processing_time_ms INTEGER,
    
    -- Results summary
    total_emails INTEGER DEFAULT 0,
    total_profiles INTEGER DEFAULT 0,
    total_hosts INTEGER DEFAULT 0,
    total_phones INTEGER DEFAULT 0,
    sources_used JSONB DEFAULT '[]',
    
    -- Cache control
    cache_key VARCHAR(255),
    cached_until TIMESTAMP WITH TIME ZONE,
    
    -- Cost tracking
    credits_used INTEGER DEFAULT 0,
    
    -- Indexes
    INDEX idx_searches_user_id (user_id),
    INDEX idx_searches_query (query),
    INDEX idx_searches_status (status),
    INDEX idx_searches_created_at (created_at),
    INDEX idx_searches_cache_key (cache_key)
);

-- Search results table
CREATE TABLE search_results (
    id SERIAL PRIMARY KEY,
    search_id INTEGER NOT NULL REFERENCES searches(id) ON DELETE CASCADE,
    
    -- Result details
    source VARCHAR(100) NOT NULL,
    result_type search_result_type NOT NULL,
    value TEXT NOT NULL,
    display_name VARCHAR(255),
    
    -- Result metadata (JSON)
    metadata JSONB DEFAULT '{}',
    
    -- Verification
    is_verified BOOLEAN DEFAULT FALSE,
    verification_method VARCHAR(100),
    verified_at TIMESTAMP WITH TIME ZONE,
    confidence INTEGER DEFAULT 50 CHECK (confidence >= 0 AND confidence <= 100),
    
    -- Enrichment data
    enrichment_data JSONB DEFAULT '{}',
    enriched_at TIMESTAMP WITH TIME ZONE,
    
    -- Timestamps
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    
    -- Indexes
    INDEX idx_search_results_search_id (search_id),
    INDEX idx_search_results_source (source),
    INDEX idx_search_results_type (result_type),
    INDEX idx_search_results_value (value),
    INDEX idx_search_results_confidence (confidence)
);

-- Saved searches table
CREATE TABLE saved_searches (
    id SERIAL PRIMARY KEY,
    user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    search_id INTEGER REFERENCES searches(id) ON DELETE SET NULL,
    
    -- Saved search details
    name VARCHAR(255) NOT NULL,
    description TEXT,
    query TEXT NOT NULL,
    query_type VARCHAR(50) NOT NULL,
    filters JSONB DEFAULT '{}',
    
    -- Organization
    folder VARCHAR(255),
    tags JSONB DEFAULT '[]',
    is_favorite BOOLEAN DEFAULT FALSE,
    
    -- Sharing
    is_public BOOLEAN DEFAULT FALSE,
    share_token VARCHAR(255) UNIQUE,
    shared_at TIMESTAMP WITH TIME ZONE,
    
    -- Notifications
    alert_enabled BOOLEAN DEFAULT FALSE,
    alert_frequency VARCHAR(50), -- 'daily', 'weekly', 'monthly'
    last_alert_sent TIMESTAMP WITH TIME ZONE,
    
    -- Timestamps
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    last_run_at TIMESTAMP WITH TIME ZONE,
    
    -- Indexes
    INDEX idx_saved_searches_user_id (user_id),
    INDEX idx_saved_searches_name (name),
    INDEX idx_saved_searches_is_favorite (is_favorite),
    INDEX idx_saved_searches_share_token (share_token)
);

-- API Keys table
CREATE TABLE api_keys (
    id SERIAL PRIMARY KEY,
    user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    
    -- Key details
    key VARCHAR(255) UNIQUE NOT NULL,
    key_prefix VARCHAR(10) GENERATED ALWAYS AS (substring(key, 1, 10)) STORED,
    name VARCHAR(255) NOT NULL,
    description TEXT,
    
    -- Status
    is_active BOOLEAN DEFAULT TRUE,
    
    -- Usage tracking
    last_used_at TIMESTAMP WITH TIME ZONE,
    usage_count INTEGER DEFAULT 0,
    last_ip_address INET,
    
    -- Permissions
    scopes JSONB DEFAULT '["read"]',
    allowed_ips JSONB DEFAULT '[]',
    allowed_origins JSONB DEFAULT '[]',
    
    -- Rate limiting
    rate_limit_override INTEGER,
    
    -- Timestamps
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    expires_at TIMESTAMP WITH TIME ZONE,
    rotated_at TIMESTAMP WITH TIME ZONE,
    
    -- Indexes
    INDEX idx_api_keys_user_id (user_id),
    INDEX idx_api_keys_key (key),
    INDEX idx_api_keys_key_prefix (key_prefix),
    INDEX idx_api_keys_is_active (is_active),
    INDEX idx_api_keys_expires_at (expires_at)
);

-- Audit logs table
CREATE TABLE audit_logs (
    id BIGSERIAL PRIMARY KEY,
    
    -- Actor information
    user_id INTEGER REFERENCES users(id) ON DELETE SET NULL,
    api_key_id INTEGER REFERENCES api_keys(id) ON DELETE SET NULL,
    ip_address INET,
    user_agent TEXT,
    
    -- Action details
    action audit_action NOT NULL,
    resource_type VARCHAR(100) NOT NULL,
    resource_id VARCHAR(255),
    
    -- Request details
    request_method VARCHAR(10),
    request_path TEXT,
    request_body JSONB,
    response_status INTEGER,
    
    -- Changes
    old_values JSONB,
    new_values JSONB,
    
    -- Additional context
    metadata JSONB DEFAULT '{}',
    
    -- Timestamp
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    
    -- Indexes
    INDEX idx_audit_logs_user_id (user_id),
    INDEX idx_audit_logs_action (action),
    INDEX idx_audit_logs_resource (resource_type, resource_id),
    INDEX idx_audit_logs_created_at (created_at),
    INDEX idx_audit_logs_ip_address (ip_address)
);

-- Create updated_at trigger function
CREATE OR REPLACE FUNCTION update_updated_at_column()
RETURNS TRIGGER AS $$
BEGIN
    NEW.updated_at = CURRENT_TIMESTAMP;
    RETURN NEW;
END;
$$ language 'plpgsql';

-- Apply updated_at triggers
CREATE TRIGGER update_users_updated_at BEFORE UPDATE ON users
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

CREATE TRIGGER update_roles_updated_at BEFORE UPDATE ON roles
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

CREATE TRIGGER update_search_results_updated_at BEFORE UPDATE ON search_results
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

CREATE TRIGGER update_saved_searches_updated_at BEFORE UPDATE ON saved_searches
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

-- Create function to update search statistics
CREATE OR REPLACE FUNCTION update_search_statistics()
RETURNS TRIGGER AS $$
BEGIN
    IF TG_OP = 'INSERT' THEN
        UPDATE searches 
        SET 
            total_emails = CASE WHEN NEW.result_type = 'email' THEN total_emails + 1 ELSE total_emails END,
            total_profiles = CASE WHEN NEW.result_type = 'profile' THEN total_profiles + 1 ELSE total_profiles END,
            total_hosts = CASE WHEN NEW.result_type = 'host' THEN total_hosts + 1 ELSE total_hosts END,
            total_phones = CASE WHEN NEW.result_type = 'phone' THEN total_phones + 1 ELSE total_phones END
        WHERE id = NEW.search_id;
    END IF;
    RETURN NEW;
END;
$$ language 'plpgsql';

-- Apply search statistics trigger
CREATE TRIGGER update_search_stats_on_result AFTER INSERT ON search_results
    FOR EACH ROW EXECUTE FUNCTION update_search_statistics();

-- Create function to clean expired API keys
CREATE OR REPLACE FUNCTION clean_expired_api_keys()
RETURNS void AS $$
BEGIN
    UPDATE api_keys 
    SET is_active = FALSE 
    WHERE expires_at IS NOT NULL AND expires_at < CURRENT_TIMESTAMP AND is_active = TRUE;
END;
$$ language 'plpgsql';

-- Create function to reset daily API call counters
CREATE OR REPLACE FUNCTION reset_daily_api_counters()
RETURNS void AS $$
BEGIN
    UPDATE users SET api_calls_today = 0;
END;
$$ language 'plpgsql';

-- Create indexes for performance optimization
CREATE INDEX idx_searches_user_query ON searches(user_id, query);
CREATE INDEX idx_searches_date_range ON searches(created_at, user_id);
CREATE INDEX idx_search_results_search_source ON search_results(search_id, source);
CREATE INDEX idx_audit_logs_user_date ON audit_logs(user_id, created_at);
CREATE INDEX idx_saved_searches_user_favorite ON saved_searches(user_id, is_favorite);

-- Create composite indexes for common queries
CREATE INDEX idx_searches_user_status_created ON searches(user_id, status, created_at DESC);
CREATE INDEX idx_api_keys_user_active ON api_keys(user_id, is_active);
CREATE INDEX idx_user_roles_user_expires ON user_roles(user_id, expires_at);

-- Add comments for documentation
COMMENT ON TABLE users IS 'Main users table storing authentication and profile information';
COMMENT ON TABLE roles IS 'Role definitions with permissions and feature flags';
COMMENT ON TABLE user_roles IS 'Many-to-many relationship between users and roles';
COMMENT ON TABLE searches IS 'Search history and metadata';
COMMENT ON TABLE search_results IS 'Individual results from search operations';
COMMENT ON TABLE saved_searches IS 'User-saved search queries and alerts';
COMMENT ON TABLE api_keys IS 'API key management for programmatic access';
COMMENT ON TABLE audit_logs IS 'Comprehensive audit trail for all system actions';

-- Grant permissions (adjust based on your database users)
-- GRANT SELECT, INSERT, UPDATE, DELETE ON ALL TABLES IN SCHEMA public TO your_app_user;
-- GRANT USAGE, SELECT ON ALL SEQUENCES IN SCHEMA public TO your_app_user;