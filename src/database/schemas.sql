-- GovCortexAI Snowflake Schema
-- Phase 1: Database Setup

-- Create database and schema
CREATE DATABASE IF NOT EXISTS GOVCORTEX;
USE DATABASE GOVCORTEX;
CREATE SCHEMA IF NOT EXISTS PUBLIC;
USE SCHEMA PUBLIC;

-- ============================================
-- Cell Library Table
-- ============================================
CREATE OR REPLACE TABLE bi_cells (
    cell_id VARCHAR PRIMARY KEY,
    cell_type VARCHAR NOT NULL,  -- 'sql', 'python', 'chart'
    name VARCHAR NOT NULL,
    description VARCHAR,
    code TEXT NOT NULL,
    code_hash VARCHAR NOT NULL,
    status VARCHAR DEFAULT 'pending',  -- 'pending', 'approved', 'rejected'
    approved_by VARCHAR,
    approved_at TIMESTAMP_NTZ,
    version INT DEFAULT 1,
    tags ARRAY,
    requested_by VARCHAR,
    created_at TIMESTAMP_NTZ DEFAULT CURRENT_TIMESTAMP(),
    updated_at TIMESTAMP_NTZ DEFAULT CURRENT_TIMESTAMP(),
    parent_id VARCHAR,
    comments TEXT
);

-- ============================================
-- Report History Table
-- ============================================
CREATE OR REPLACE TABLE bi_reports (
    report_id VARCHAR PRIMARY KEY,
    question TEXT NOT NULL,
    cell_ids ARRAY,
    result_json VARIANT,
    requested_by VARCHAR,
    created_at TIMESTAMP_NTZ DEFAULT CURRENT_TIMESTAMP()
);

-- ============================================
-- Sample Business Data - Orders
-- ============================================
CREATE OR REPLACE TABLE orders (
    order_id VARCHAR PRIMARY KEY,
    order_date DATE NOT NULL,
    customer_id VARCHAR NOT NULL,
    amount DECIMAL(10,2) NOT NULL,
    refund DECIMAL(10,2) DEFAULT 0,
    chargeback DECIMAL(10,2) DEFAULT 0,
    region VARCHAR NOT NULL
);

-- ============================================
-- Sample Business Data - Customers
-- ============================================
CREATE OR REPLACE TABLE customers (
    customer_id VARCHAR PRIMARY KEY,
    signup_date DATE NOT NULL,
    region VARCHAR NOT NULL,
    plan_type VARCHAR NOT NULL
);

-- ============================================
-- Cortex Search Service
-- ============================================
-- Search over approved cells for semantic matching
CREATE OR REPLACE CORTEX SEARCH SERVICE cell_search_service
ON name
ATTRIBUTES description, tags
WAREHOUSE = DEFAULT_WH
TARGET_LAG = '1 minute'
AS (
    SELECT 
        cell_id,
        name,
        description,
        tags,
        status,
        cell_type,
        code
    FROM bi_cells
    WHERE status = 'approved'
);
