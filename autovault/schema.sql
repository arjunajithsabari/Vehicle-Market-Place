-- ============================================================
--  AutoVault Database Schema
--  Engine: MySQL 8.x
-- ============================================================

CREATE DATABASE IF NOT EXISTS autovault CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
USE autovault;

-- ── USERS ──────────────────────────────────────────────────
CREATE TABLE IF NOT EXISTS users (
    id          INT AUTO_INCREMENT PRIMARY KEY,
    first_name  VARCHAR(80)  NOT NULL,
    last_name   VARCHAR(80)  NOT NULL,
    email       VARCHAR(180) NOT NULL UNIQUE,
    phone       VARCHAR(20),
    password    VARCHAR(255) NOT NULL,          -- bcrypt hash
    created_at  DATETIME DEFAULT CURRENT_TIMESTAMP,
    updated_at  DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP
);

-- ── VEHICLES ───────────────────────────────────────────────
CREATE TABLE IF NOT EXISTS vehicles (
    id            INT AUTO_INCREMENT PRIMARY KEY,
    user_id       INT NOT NULL,
    brand         VARCHAR(80)  NOT NULL,
    model         VARCHAR(100) NOT NULL,
    year          YEAR         NOT NULL,
    fuel_type     ENUM('Petrol','Diesel','Electric','CNG','Hybrid') NOT NULL,
    mileage_km    INT          DEFAULT 0,
    `condition`   ENUM('Excellent','Good','Fair','Poor') NOT NULL,
    orig_price    DECIMAL(12,2) NOT NULL,
    ask_price     DECIMAL(12,2) DEFAULT 0,
    emoji         VARCHAR(10)  DEFAULT '🚗',
    image_path    VARCHAR(255),
    location      VARCHAR(100),
    description   TEXT,
    is_active     TINYINT(1)   DEFAULT 1,
    created_at    DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
);

-- ── CONTACT MESSAGES ───────────────────────────────────────
CREATE TABLE IF NOT EXISTS contact_messages (
    id          INT AUTO_INCREMENT PRIMARY KEY,
    first_name  VARCHAR(80)  NOT NULL,
    last_name   VARCHAR(80),
    email       VARCHAR(180) NOT NULL,
    subject     VARCHAR(150),
    message     TEXT         NOT NULL,
    created_at  DATETIME DEFAULT CURRENT_TIMESTAMP
);

-- ── FEEDBACK ───────────────────────────────────────────────
CREATE TABLE IF NOT EXISTS feedback (
    id          INT AUTO_INCREMENT PRIMARY KEY,
    user_name   VARCHAR(100) DEFAULT 'Anonymous',
    rating      TINYINT      NOT NULL CHECK (rating BETWEEN 1 AND 5),
    category    VARCHAR(80),
    feedback    TEXT         NOT NULL,
    created_at  DATETIME DEFAULT CURRENT_TIMESTAMP
);

-- ── VEHICLE IMAGES ────────────────────────────────────────
CREATE TABLE IF NOT EXISTS vehicle_images (
    id              INT AUTO_INCREMENT PRIMARY KEY,
    vehicle_id      INT NOT NULL,
    image_path      VARCHAR(255) NOT NULL,
    order_index     INT DEFAULT 0,
    is_cover_photo  TINYINT(1) DEFAULT 0,
    created_at      DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (vehicle_id) REFERENCES vehicles(id) ON DELETE CASCADE,
    INDEX idx_vehicle_id (vehicle_id),
    INDEX idx_cover_photo (is_cover_photo)
);

-- ── WATCHLIST ──────────────────────────────────────────────
CREATE TABLE IF NOT EXISTS watchlist (
    id          INT AUTO_INCREMENT PRIMARY KEY,
    user_id     INT NOT NULL,
    vehicle_id  INT NOT NULL,
    created_at  DATETIME DEFAULT CURRENT_TIMESTAMP,
    UNIQUE KEY uq_watch (user_id, vehicle_id),
    FOREIGN KEY (user_id)    REFERENCES users(id)    ON DELETE CASCADE,
    FOREIGN KEY (vehicle_id) REFERENCES vehicles(id) ON DELETE CASCADE
);

-- ── SEED DATA ──────────────────────────────────────────────
INSERT INTO users (first_name, last_name, email, phone, password) VALUES
('Demo', 'User', 'demo@autovault.in', '9876543210',
 '$2b$12$KIX8STmgBPAMNvfnpDm9muVHh7KftolEGXBczVxWGiAMXMXUSmVMy'); -- password: demo1234

INSERT INTO vehicles (user_id,brand,model,year,fuel_type,mileage_km,`condition`,orig_price,ask_price,emoji,location,description) VALUES
(1,'Toyota','Innova Crysta',2020,'Diesel',55000,'Good',1850000,0,'🚙','Bengaluru','Single owner, full service history, no accidents.'),
(1,'Maruti Suzuki','Swift ZXI',2021,'Petrol',32000,'Excellent',820000,0,'🚗','Mysuru','Lady driven, company maintained. Pristine condition.'),
(1,'Hyundai','Creta SX',2019,'Petrol',72000,'Good',1350000,0,'🚙','Bengaluru','Fully loaded — sunroof, ADAS, wireless charging.'),
(1,'Tata Motors','Nexon EV Max',2022,'Electric',28000,'Excellent',1900000,0,'⚡','Chennai','Battery health 97%. All fast-charger adapters included.'),
(1,'Honda','City 4th Gen',2018,'Petrol',90000,'Fair',1100000,0,'🚕','Pune','Regular service done. Minor dent on rear bumper.'),
(1,'Royal Enfield','Classic 350',2021,'Petrol',15000,'Excellent',195000,0,'🏍️','Bengaluru','Original accessories, minimal use.'),
(1,'Mahindra','Thar LX',2022,'Diesel',22000,'Good',1650000,0,'🛻','Coimbatore','4x4 variant with off-road package.'),
(1,'Maruti Suzuki','Baleno Alpha',2023,'Petrol',8000,'Excellent',870000,0,'🚗','Hyderabad','Barely used, still under manufacturer warranty.');

INSERT INTO feedback (user_name, rating, category, feedback) VALUES
('Rahul M', 5, 'Depreciation Accuracy', 'The depreciation calculator is incredibly accurate — matched the dealer value almost exactly!'),
('Sneha P', 4, 'UI / Design',           'Beautiful design and very easy to use. Would love a comparison tool side by side.'),
('Kiran A', 5, 'Listings Quality',       'Found my dream car within 20 minutes. Filters are super precise. Highly recommend!');
