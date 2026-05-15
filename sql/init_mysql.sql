-- MySQL 初始化脚本：动平台障碍物识别系统（增强版）
CREATE DATABASE IF NOT EXISTS obstacle_db CHARACTER SET utf8mb4 COLLATE utf8mb4_general_ci;
USE obstacle_db;

CREATE TABLE IF NOT EXISTS users (
    id INT PRIMARY KEY AUTO_INCREMENT,
    username VARCHAR(50) NOT NULL UNIQUE,
    password VARCHAR(255) NOT NULL,
    role VARCHAR(20) NOT NULL DEFAULT 'user',
    created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    INDEX idx_users_username (username)
);

CREATE TABLE IF NOT EXISTS detection_records (
    id INT PRIMARY KEY AUTO_INCREMENT,
    user_id INT NOT NULL,
    original_image_path VARCHAR(255) NOT NULL,
    visualized_image_path VARCHAR(255) NOT NULL,
    result_json JSON NOT NULL,
    summary TEXT NULL,
    created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    INDEX idx_detection_user_id (user_id),
    INDEX idx_detection_created_at (created_at),
    CONSTRAINT fk_detection_user FOREIGN KEY (user_id)
        REFERENCES users(id) ON DELETE CASCADE
);

