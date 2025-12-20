-- 宠物领养平台完整数据库设计
-- 创建数据库（如果不存在）
CREATE DATABASE IF NOT EXISTS pet_adoption_platform CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;

-- 使用数据库
USE pet_adoption_platform;

-- 1. 用户表 - 支持用户注册登录
CREATE TABLE IF NOT EXISTS users (
    id INT AUTO_INCREMENT PRIMARY KEY,
    email VARCHAR(255) NOT NULL UNIQUE COMMENT '用户邮箱，用于登录',
    username VARCHAR(255) NOT NULL COMMENT '用户名',
    password VARCHAR(255) NOT NULL COMMENT '加密后的密码',
    phone VARCHAR(20) COMMENT '联系电话',
    address TEXT COMMENT '用户地址',
    avatar_url VARCHAR(500) COMMENT '头像URL',
    status ENUM('active', 'inactive', 'banned') DEFAULT 'active' COMMENT '用户状态',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    
    INDEX idx_email (email),
    INDEX idx_status (status),
    INDEX idx_created_at (created_at)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='用户基础信息表';

-- 2. 宠物分类表 - 支持宠物类型管理
CREATE TABLE IF NOT EXISTS pet_categories (
    id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(100) NOT NULL UNIQUE COMMENT '分类名称（狗、猫、鸟等）',
    description TEXT COMMENT '分类描述',
    icon_url VARCHAR(500) COMMENT '分类图标',
    sort_order INT DEFAULT 0 COMMENT '排序权重',
    status ENUM('active', 'inactive') DEFAULT 'active' COMMENT '状态',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    
    INDEX idx_status (status),
    INDEX idx_sort_order (sort_order)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='宠物分类表';

-- 3. 宠物品种表 - 支持品种管理
CREATE TABLE IF NOT EXISTS pet_breeds (
    id INT AUTO_INCREMENT PRIMARY KEY,
    category_id INT NOT NULL COMMENT '所属分类',
    name VARCHAR(255) NOT NULL COMMENT '品种名称',
    description TEXT COMMENT '品种描述',
    characteristics TEXT COMMENT '品种特征',
    care_requirements TEXT COMMENT '护理要求',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    
    FOREIGN KEY (category_id) REFERENCES pet_categories(id) ON DELETE CASCADE,
    INDEX idx_category_id (category_id),
    INDEX idx_name (name)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='宠物品种表';

-- 4. 宠物表 - 完整的宠物信息管理
CREATE TABLE IF NOT EXISTS pets (
    id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(255) NOT NULL COMMENT '宠物名称',
    category_id INT NOT NULL COMMENT '宠物分类',
    breed_id INT COMMENT '宠物品种',
    age INT NOT NULL COMMENT '宠物年龄',
    age_unit ENUM('months', 'years') DEFAULT 'years' COMMENT '年龄单位',
    gender ENUM('male', 'female', 'unknown') DEFAULT 'unknown' COMMENT '性别',
    color VARCHAR(100) COMMENT '毛色',
    size ENUM('small', 'medium', 'large') DEFAULT 'medium' COMMENT '体型',
    weight DECIMAL(5,2) COMMENT '体重(kg)',
    description TEXT NOT NULL COMMENT '宠物描述',
    personality TEXT COMMENT '性格特点',
    health_status TEXT COMMENT '健康状况',
    vaccination_status ENUM('complete', 'partial', 'none', 'unknown') DEFAULT 'unknown' COMMENT '疫苗状态',
    sterilization_status ENUM('yes', 'no', 'unknown') DEFAULT 'unknown' COMMENT '绝育状态',
    
    -- 位置和联系信息
    location_city VARCHAR(100) COMMENT '所在城市',
    location_district VARCHAR(100) COMMENT '所在区县',
    contact_person VARCHAR(255) COMMENT '联系人',
    contact_phone VARCHAR(20) COMMENT '联系电话',
    contact_wechat VARCHAR(100) COMMENT '微信号',
    
    -- 图片和媒体
    main_image_url VARCHAR(500) COMMENT '主图URL',
    image_urls JSON COMMENT '其他图片URLs（JSON数组）',
    video_urls JSON COMMENT '视频URLs（JSON数组）',
    
    -- 状态和元数据
    status ENUM('available', 'reserved', 'adopted', 'off_shelf') DEFAULT 'available' COMMENT '宠物状态',
    adoption_fee DECIMAL(10,2) COMMENT '领养费用',
    owner_id INT COMMENT '发布者ID（关联用户表）',
    view_count INT DEFAULT 0 COMMENT '浏览次数',
    favorite_count INT DEFAULT 0 COMMENT '收藏次数',
    
    -- 时间戳
    published_at TIMESTAMP NULL COMMENT '发布时间',
    adopted_at TIMESTAMP NULL COMMENT '被领养时间',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    
    -- 外键约束
    FOREIGN KEY (category_id) REFERENCES pet_categories(id) ON DELETE RESTRICT,
    FOREIGN KEY (breed_id) REFERENCES pet_breeds(id) ON DELETE SET NULL,
    FOREIGN KEY (owner_id) REFERENCES users(id) ON DELETE SET NULL,
    
    -- 索引
    INDEX idx_category_id (category_id),
    INDEX idx_breed_id (breed_id),
    INDEX idx_status (status),
    INDEX idx_owner_id (owner_id),
    INDEX idx_location_city (location_city),
    INDEX idx_created_at (created_at),
    INDEX idx_published_at (published_at),
    INDEX idx_gender (gender),
    INDEX idx_age (age),
    FULLTEXT idx_description (description, personality)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='宠物信息主表';

-- 5. 宠物收藏表 - 用户收藏宠物
CREATE TABLE IF NOT EXISTS pet_favorites (
    id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT NOT NULL COMMENT '用户ID',
    pet_id INT NOT NULL COMMENT '宠物ID',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    
    -- 复合唯一索引，防止重复收藏
    UNIQUE KEY uk_user_pet (user_id, pet_id),
    
    -- 外键约束
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
    FOREIGN KEY (pet_id) REFERENCES pets(id) ON DELETE CASCADE,
    
    -- 索引
    INDEX idx_user_id (user_id),
    INDEX idx_pet_id (pet_id),
    INDEX idx_created_at (created_at)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='宠物收藏表';

-- 6. 领养申请表 - 完整的申请流程
CREATE TABLE IF NOT EXISTS adoption_applications (
    id INT AUTO_INCREMENT PRIMARY KEY,
    pet_id INT NOT NULL COMMENT '申请领养的宠物',
    applicant_id INT NOT NULL COMMENT '申请人ID',
    
    -- 申请人信息（冗余存储，确保历史记录完整性）
    applicant_name VARCHAR(255) NOT NULL COMMENT '申请人姓名',
    applicant_phone VARCHAR(20) NOT NULL COMMENT '申请人电话',
    applicant_email VARCHAR(255) NOT NULL COMMENT '申请人邮箱',
    applicant_address TEXT NOT NULL COMMENT '申请人地址',
    applicant_age INT COMMENT '申请人年龄',
    applicant_occupation VARCHAR(255) COMMENT '职业',
    applicant_income_range VARCHAR(100) COMMENT '收入范围',
    
    -- 申请信息
    application_reason TEXT NOT NULL COMMENT '申请理由',
    pet_experience TEXT COMMENT '养宠经验',
    housing_type ENUM('apartment', 'house', 'villa', 'other') COMMENT '住房类型',
    has_yard BOOLEAN DEFAULT FALSE COMMENT '是否有院子',
    has_other_pets BOOLEAN DEFAULT FALSE COMMENT '是否有其他宠物',
    other_pets_info TEXT COMMENT '其他宠物信息',
    family_agreement BOOLEAN DEFAULT FALSE COMMENT '家人是否同意',
    
    -- 申请状态跟踪
    status ENUM('pending', 'reviewing', 'approved', 'rejected', 'cancelled', 'completed') DEFAULT 'pending' COMMENT '申请状态',
    
    -- 审核信息
    reviewed_by INT COMMENT '审核人ID',
    reviewed_at TIMESTAMP NULL COMMENT '审核时间',
    review_notes TEXT COMMENT '审核备注',
    rejection_reason TEXT COMMENT '拒绝原因',
    
    -- 时间戳
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    
    -- 外键约束
    FOREIGN KEY (pet_id) REFERENCES pets(id) ON DELETE CASCADE,
    FOREIGN KEY (applicant_id) REFERENCES users(id) ON DELETE CASCADE,
    FOREIGN KEY (reviewed_by) REFERENCES users(id) ON DELETE SET NULL,
    
    -- 索引
    INDEX idx_pet_id (pet_id),
    INDEX idx_applicant_id (applicant_id),
    INDEX idx_status (status),
    INDEX idx_created_at (created_at),
    INDEX idx_reviewed_at (reviewed_at)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='领养申请表';

-- 7. 宠物科普文章表 - 知识分享
CREATE TABLE IF NOT EXISTS knowledge_articles (
    id INT AUTO_INCREMENT PRIMARY KEY,
    title VARCHAR(255) NOT NULL COMMENT '文章标题',
    slug VARCHAR(255) UNIQUE COMMENT 'URL友好的标识',
    content TEXT NOT NULL COMMENT '文章内容',
    summary TEXT COMMENT '文章摘要',
    author_id INT COMMENT '作者ID',
    author_name VARCHAR(255) NOT NULL COMMENT '作者名称（冗余）',
    
    -- 文章元数据
    category VARCHAR(100) COMMENT '文章分类',
    tags JSON COMMENT '标签（JSON数组）',
    cover_image_url VARCHAR(500) COMMENT '封面图片',
    
    -- 阅读统计
    view_count INT DEFAULT 0 COMMENT '阅读次数',
    like_count INT DEFAULT 0 COMMENT '点赞次数',
    share_count INT DEFAULT 0 COMMENT '分享次数',
    
    -- 文章状态
    status ENUM('draft', 'published', 'archived') DEFAULT 'draft' COMMENT '文章状态',
    published_at TIMESTAMP NULL COMMENT '发布时间',
    is_featured BOOLEAN DEFAULT FALSE COMMENT '是否推荐',
    
    -- SEO优化
    meta_title VARCHAR(255) COMMENT 'SEO标题',
    meta_description TEXT COMMENT 'SEO描述',
    meta_keywords VARCHAR(500) COMMENT 'SEO关键词',
    
    -- 时间戳
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    
    -- 外键约束
    FOREIGN KEY (author_id) REFERENCES users(id) ON DELETE SET NULL,
    
    -- 索引
    INDEX idx_author_id (author_id),
    INDEX idx_status (status),
    INDEX idx_category (category),
    INDEX idx_published_at (published_at),
    INDEX idx_is_featured (is_featured),
    FULLTEXT idx_title_content (title, content, summary)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='宠物科普文章表';

-- 8. 用户消息通知表 - 系统通知
CREATE TABLE IF NOT EXISTS user_notifications (
    id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT NOT NULL COMMENT '接收用户',
    type ENUM('system', 'application_update', 'pet_status', 'article_comment', 'favorite_update') NOT NULL COMMENT '通知类型',
    title VARCHAR(255) NOT NULL COMMENT '通知标题',
    content TEXT NOT NULL COMMENT '通知内容',
    
    -- 关联数据
    related_pet_id INT COMMENT '关联宠物ID',
    related_application_id INT COMMENT '关联申请ID',
    related_article_id INT COMMENT '关联文章ID',
    
    -- 状态
    is_read BOOLEAN DEFAULT FALSE COMMENT '是否已读',
    read_at TIMESTAMP NULL COMMENT '阅读时间',
    
    -- 时间戳
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    
    -- 外键约束
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
    FOREIGN KEY (related_pet_id) REFERENCES pets(id) ON DELETE CASCADE,
    FOREIGN KEY (related_application_id) REFERENCES adoption_applications(id) ON DELETE CASCADE,
    FOREIGN KEY (related_article_id) REFERENCES knowledge_articles(id) ON DELETE CASCADE,
    
    -- 索引
    INDEX idx_user_id (user_id),
    INDEX idx_type (type),
    INDEX idx_is_read (is_read),
    INDEX idx_created_at (created_at)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='用户消息通知表';

-- 9. 系统配置表 - 平台配置
CREATE TABLE IF NOT EXISTS system_settings (
    id INT AUTO_INCREMENT PRIMARY KEY,
    setting_key VARCHAR(255) NOT NULL UNIQUE COMMENT '配置键',
    setting_value TEXT COMMENT '配置值',
    description TEXT COMMENT '配置描述',
    setting_type ENUM('string', 'number', 'boolean', 'json') DEFAULT 'string' COMMENT '配置类型',
    is_public BOOLEAN DEFAULT FALSE COMMENT '是否公开',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    
    INDEX idx_setting_key (setting_key),
    INDEX idx_is_public (is_public)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='系统配置表';

-- 10. 宠物浏览记录表 - 用户行为分析
CREATE TABLE IF NOT EXISTS pet_view_logs (
    id INT AUTO_INCREMENT PRIMARY KEY,
    pet_id INT NOT NULL COMMENT '被浏览的宠物',
    user_id INT COMMENT '浏览用户（可为空，表示未登录用户）',
    ip_address VARCHAR(45) COMMENT 'IP地址',
    user_agent TEXT COMMENT '用户代理',
    view_duration INT COMMENT '浏览时长（秒）',
    referrer VARCHAR(500) COMMENT '来源页面',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    
    -- 外键约束
    FOREIGN KEY (pet_id) REFERENCES pets(id) ON DELETE CASCADE,
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE SET NULL,
    
    -- 索引
    INDEX idx_pet_id (pet_id),
    INDEX idx_user_id (user_id),
    INDEX idx_created_at (created_at),
    INDEX idx_ip_address (ip_address)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='宠物浏览记录表';

-- 插入默认数据

-- 默认宠物分类
INSERT INTO pet_categories (name, description, icon_url, sort_order) VALUES
('狗狗', '各种犬类宠物', '/static/images/categories/dog.png', 1),
('猫咪', '各种猫类宠物', '/static/images/categories/cat.png', 2),
('小宠', '兔子、仓鼠等小型宠物', '/static/images/categories/small.png', 3),
('鸟类', '各种鸟类宠物', '/static/images/categories/bird.png', 4),
('水族', '鱼类、龟类等水生宠物', '/static/images/categories/fish.png', 5),
('其他', '其他类型宠物', '/static/images/categories/other.png', 6);

-- 默认系统配置
INSERT INTO system_settings (setting_key, setting_value, description, setting_type, is_public) VALUES
('site_name', '宠物领养平台', '网站名称', 'string', TRUE),
('site_description', '专业的宠物领养服务平台', '网站描述', 'string', TRUE),
('max_pets_per_user', '10', '每个用户最多可发布宠物数量', 'number', FALSE),
('application_review_timeout', '7', '申请审核超时天数', 'number', FALSE),
('enable_email_notifications', 'true', '是否启用邮件通知', 'boolean', FALSE),
('enable_sms_notifications', 'false', '是否启用短信通知', 'boolean', FALSE),
('adoption_fee_min', '0', '最低领养费用', 'number', TRUE),
('adoption_fee_max', '10000', '最高领养费用', 'number', TRUE);

-- 创建视图用于统计和查询优化

-- 宠物统计视图
CREATE VIEW pet_statistics AS
SELECT 
    p.id,
    p.name,
    p.status,
    p.view_count,
    p.favorite_count,
    COUNT(DISTINCT a.id) as application_count,
    COUNT(DISTINCT CASE WHEN a.status = 'approved' THEN a.id END) as approved_applications,
    c.name as category_name,
    b.name as breed_name,
    u.username as owner_name
FROM pets p
LEFT JOIN pet_categories c ON p.category_id = c.id
LEFT JOIN pet_breeds b ON p.breed_id = b.id
LEFT JOIN users u ON p.owner_id = u.id
LEFT JOIN adoption_applications a ON p.id = a.pet_id
GROUP BY p.id;

-- 用户统计视图
CREATE VIEW user_statistics AS
SELECT 
    u.id,
    u.username,
    u.email,
    u.created_at,
    COUNT(DISTINCT p.id) as published_pets,
    COUNT(DISTINCT a.id) as submitted_applications,
    COUNT(DISTINCT CASE WHEN a.status = 'approved' THEN a.id END) as approved_applications,
    COUNT(DISTINCT f.pet_id) as favorite_pets,
    COUNT(DISTINCT n.id) as unread_notifications
FROM users u
LEFT JOIN pets p ON u.id = p.owner_id
LEFT JOIN adoption_applications a ON u.id = a.applicant_id
LEFT JOIN pet_favorites f ON u.id = f.user_id
LEFT JOIN user_notifications n ON u.id = n.user_id AND n.is_read = FALSE
GROUP BY u.id;

-- 创建存储过程用于常用操作

-- 更新宠物收藏数
DELIMITER //
CREATE PROCEDURE update_pet_favorite_count(IN pet_id_param INT)
BEGIN
    UPDATE pets 
    SET favorite_count = (
        SELECT COUNT(*) 
        FROM pet_favorites 
        WHERE pet_id = pet_id_param
    )
    WHERE id = pet_id_param;
END //
DELIMITER ;

-- 创建触发器用于数据完整性

-- 宠物状态更新触发器
DELIMITER //
CREATE TRIGGER trg_pet_status_update
    AFTER UPDATE ON pets
    FOR EACH ROW
BEGIN
    -- 当宠物被领养时，取消所有待处理申请
    IF NEW.status = 'adopted' AND OLD.status != 'adopted' THEN
        UPDATE adoption_applications 
        SET status = 'cancelled' 
        WHERE pet_id = NEW.id AND status = 'pending';
        
        -- 记录领养时间
        UPDATE pets SET adopted_at = NOW() WHERE id = NEW.id;
    END IF;
END //
DELIMITER ;

-- 申请状态更新触发器
DELIMITER //
CREATE TRIGGER trg_application_status_update
    AFTER UPDATE ON adoption_applications
    FOR EACH ROW
BEGIN
    -- 当申请被批准时，更新宠物状态
    IF NEW.status = 'approved' AND OLD.status != 'approved' THEN
        UPDATE pets SET status = 'adopted' WHERE id = NEW.pet_id;
    END IF;
    
    -- 记录审核时间
    IF NEW.status != OLD.status AND NEW.status IN ('approved', 'rejected') THEN
        UPDATE adoption_applications SET reviewed_at = NOW() WHERE id = NEW.id;
    END IF;
END //
DELIMITER ;

-- 收藏操作触发器
DELIMITER //
CREATE TRIGGER trg_favorite_after_insert
    AFTER INSERT ON pet_favorites
    FOR EACH ROW
BEGIN
    CALL update_pet_favorite_count(NEW.pet_id);
END //

CREATE TRIGGER trg_favorite_after_delete
    AFTER DELETE ON pet_favorites
    FOR EACH ROW
BEGIN
    CALL update_pet_favorite_count(OLD.pet_id);
END //
DELIMITER ;

-- 打印成功信息
SELECT '宠物领养平台数据库创建成功！' AS message;
SELECT CONCAT('共创建了 ', COUNT(*), ' 张表') AS info FROM information_schema.tables WHERE table_schema = 'pet_adoption_platform';