-- 直接在Navicat中运行此脚本
-- 适用于MySQL 5.7版本

-- =========================================
-- 1. 确认当前连接信息
-- =========================================
SELECT 
    USER() AS '当前用户',
    HOST() AS '连接主机',
    DATABASE() AS '当前数据库';

-- =========================================
-- 2. 强制切换到pets数据库
-- =========================================
USE pets;
SELECT '已切换到pets数据库' AS '提示';

-- =========================================
-- 3. 显示所有数据库，确认pets存在
-- =========================================
SELECT '所有数据库:' AS '标题';
SHOW DATABASES;

-- =========================================
-- 4. 直接显示pets数据库中的表
-- =========================================
SELECT 'pets数据库中的表:' AS '标题';
SHOW TABLES;

-- =========================================
-- 5. 如果表不存在，重新创建表结构
-- =========================================
-- 创建users表
CREATE TABLE IF NOT EXISTS users (
  id INT PRIMARY KEY AUTO_INCREMENT,
  email VARCHAR(255) NOT NULL UNIQUE,
  username VARCHAR(50) NOT NULL,
  password VARCHAR(255) NOT NULL,
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- 创建pets表
CREATE TABLE IF NOT EXISTS pets (
  id INT PRIMARY KEY AUTO_INCREMENT,
  name VARCHAR(50) NOT NULL,
  type VARCHAR(50) NOT NULL,
  age INT,
  breed VARCHAR(100),
  description TEXT,
  status VARCHAR(20) DEFAULT 'available',
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- 创建collections表
CREATE TABLE IF NOT EXISTS collections (
  id INT PRIMARY KEY AUTO_INCREMENT,
  user_id INT NOT NULL,
  pet_id INT NOT NULL,
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
  FOREIGN KEY (user_id) REFERENCES users(id),
  FOREIGN KEY (pet_id) REFERENCES pets(id)
);

-- 创建applications表
CREATE TABLE IF NOT EXISTS applications (
  id INT PRIMARY KEY AUTO_INCREMENT,
  user_id INT NOT NULL,
  pet_id INT NOT NULL,
  status VARCHAR(20) DEFAULT 'pending',
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
  FOREIGN KEY (user_id) REFERENCES users(id),
  FOREIGN KEY (pet_id) REFERENCES pets(id)
);

-- 创建knowledge_articles表
CREATE TABLE IF NOT EXISTS knowledge_articles (
  id INT PRIMARY KEY AUTO_INCREMENT,
  title VARCHAR(100) NOT NULL,
  content TEXT NOT NULL,
  author VARCHAR(50) NOT NULL,
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

SELECT '表结构创建完成' AS '提示';

-- =========================================
-- 6. 再次显示所有表
-- =========================================
SELECT '创建后的表:' AS '标题';
SHOW TABLES;

-- =========================================
-- 7. 查看每个表的结构
-- =========================================
SELECT 'users表结构:' AS '标题';
DESCRIBE users;

SELECT 'pets表结构:' AS '标题';
DESCRIBE pets;

SELECT 'collections表结构:' AS '标题';
DESCRIBE collections;

SELECT 'applications表结构:' AS '标题';
DESCRIBE applications;

SELECT 'knowledge_articles表结构:' AS '标题';
DESCRIBE knowledge_articles;

-- =========================================
-- 8. 查看表中的数据
-- =========================================
SELECT 'users表数据:' AS '标题';
SELECT * FROM users;

SELECT 'pets表数据:' AS '标题';
SELECT * FROM pets;

-- =========================================
-- 9. 完成提示
-- =========================================
SELECT '✅ 脚本执行完成！' AS '最终结果';
SELECT '如果左侧导航栏仍未显示表，请右键点击"表"文件夹并选择"刷新"' AS '导航提示';
