-- Таблица dbfightfire_contacts_ews_properties
CREATE TABLE dbfightfire.dbfightfire_contacts_ews_properties (
    id INT NOT NULL AUTO_INCREMENT PRIMARY KEY,
    property_name VARCHAR(255) NOT NULL UNIQUE,
    property_type VARCHAR(50) NOT NULL,
    property_tag VARCHAR(50),
    visibility BOOLEAN NOT NULL,
    updated_at DATETIME NOT NULL,
    property_set_id VARCHAR(100)
);

CREATE TABLE dbfightfire.dbfightfire_contacts_ews (
    id INT NOT NULL AUTO_INCREMENT PRIMARY KEY,
    email VARCHAR(100) NULL,
    contact_id VARCHAR(255) NOT NULL UNIQUE,
    changed_properties JSON NULL,
    properties JSON NULL,
    last_modified_name VARCHAR(255) NULL,
    last_modified_time DATETIME NOT NULL,
    status_code SMALLINT UNSIGNED NOT NULL,
    updated_at DATETIME NOT NULL,
    created_at DATETIME NOT NULL
);

CREATE TABLE dbfightfire.dbfightfire_contacts_ews_to_ghl_logs (
    id INT NOT NULL AUTO_INCREMENT PRIMARY KEY,
    changed_properties JSON,
    status_code SMALLINT UNSIGNED NOT NULL,
    body JSON,
    updated_at DATETIME NOT NULL,
    created_at DATETIME NOT NULL,
    contacts_ews_id INT NOT NULL,
    CONSTRAINT fk_contacts_ews FOREIGN KEY (contacts_ews_id) REFERENCES dbfightfire_contacts_ews(id),
    CONSTRAINT chk_status_code CHECK (status_code >= 0)
);

CREATE INDEX idx_contacts_ews_id ON dbfightfire_contacts_ews_to_ghl_logs (contacts_ews_id);


-- Таблица dbfightfire_cron_logs
CREATE TABLE dbfightfire.dbfightfire_cron_logs (
    id INT NOT NULL AUTO_INCREMENT PRIMARY KEY,
    body TEXT NOT NULL,
    created_at DATETIME NOT NULL,
    updated_at DATETIME NOT NULL
);

-- Таблица dbfightfire_documentation_page
CREATE TABLE dbfightfire.dbfightfire_documentation_page (
    id INT NOT NULL AUTO_INCREMENT PRIMARY KEY,
    title VARCHAR(200) NOT NULL,
    content TEXT NOT NULL,
    slug VARCHAR(200) UNIQUE
);

-- Таблица dbfightfire_exchange_sent_parameters_logs
CREATE TABLE dbfightfire.dbfightfire_exchange_sent_parameters_logs (
    id INT NOT NULL AUTO_INCREMENT PRIMARY KEY,
    email VARCHAR(100) NOT NULL,
    created_at DATETIME NOT NULL,
    updated_at DATETIME NOT NULL,
    body TEXT NOT NULL,
    status_code SMALLINT UNSIGNED NOT NULL,
    CONSTRAINT chk_status_code_logs CHECK (status_code >= 0)
);

-- Таблица dbfightfire_ghl_custom_fields
CREATE TABLE dbfightfire.dbfightfire_ghl_custom_fields (
    id INT NOT NULL AUTO_INCREMENT PRIMARY KEY,
    ghl_id VARCHAR(255) NOT NULL UNIQUE,
    ghl_fieldKey VARCHAR(255) NOT NULL,
    ghl_placeholder VARCHAR(255) NOT NULL,
    ghl_dataType VARCHAR(255) NOT NULL,
    ghl_position VARCHAR(50) NOT NULL,
    aws_property_name VARCHAR(255) NOT NULL,
    updated_at DATETIME NOT NULL,
    created_at DATETIME NOT NULL,
    ghl_name VARCHAR(255) NOT NULL
);

-- Таблица dbfightfire_my_logs
CREATE TABLE dbfightfire.dbfightfire_my_logs (
    id INT NOT NULL AUTO_INCREMENT PRIMARY KEY,
    body TEXT NOT NULL,
    created_at DATETIME NOT NULL,
    updated_at DATETIME NOT NULL
);
