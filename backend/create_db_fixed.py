#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
项目数据库创建脚本 - 修复版本
根据create_tables.sql内容创建数据库
连接配置：localhost:3306，用户root，连接名stu
"""

import pymysql
import logging
import getpass
from datetime import datetime

# 配置日志
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.StreamHandler(),
        logging.FileHandler('project_database.log', encoding='utf-8')
    ]
)
logger = logging.getLogger(__name__)

class ProjectDatabaseCreator:
    def __init__(self, host='localhost', port=3306, user='root', password='', charset='utf8mb4'):
        self.host = host
        self.port = port
        self.user = user
        self.password = password
        self.charset = charset
        self.connection = None
        
    def connect(self):
        """连接MySQL服务器"""
        try:
            self.connection = pymysql.connect(
                host=self.host,
                port=self.port,
                user=self.user,
                password=self.password,
                charset=self.charset,
                autocommit=True
            )
            logger.info(f"✅ 成功连接到MySQL服务器: {self.host}:{self.port}")
            return True
        except Exception as e:
            logger.error(f"❌ 连接MySQL失败: {str(e)}")
            return False
    
    def create_database(self):
        """创建项目数据库"""
        try:
            with self.connection.cursor() as cursor:
                # 创建数据库
                sql = """
                CREATE DATABASE IF NOT EXISTS pets 
                CHARACTER SET utf8mb4 
                COLLATE utf8mb4_unicode_ci
                """
                cursor.execute(sql)
                logger.info("✅ 数据库 'pets' 创建成功")
                
                # 使用数据库
                cursor.execute("USE pets")
                logger.info("✅ 切换到数据库 'pets'")
                
            return True
        except Exception as e:
            logger.error(f"❌ 创建数据库失败: {str(e)}")
            return False
    
    def create_tables(self):
        """创建数据表"""
        try:
            with self.connection.cursor() as cursor:
                tables_created = []
                
                # 用户表
                sql = """
                CREATE TABLE IF NOT EXISTS users (
                    id INT AUTO_INCREMENT PRIMARY KEY,
                    email VARCHAR(255) NOT NULL UNIQUE,
                    username VARCHAR(255) NOT NULL,
                    password VARCHAR(255) NOT NULL,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
                """
                cursor.execute(sql)
                tables_created.append("users")
                logger.info("✅ 用户表创建成功")
                
                # 宠物表
                sql = """
                CREATE TABLE IF NOT EXISTS pets (
                    id INT AUTO_INCREMENT PRIMARY KEY,
                    name VARCHAR(255) NOT NULL,
                    type VARCHAR(50) NOT NULL,
                    age INT NOT NULL,
                    breed VARCHAR(255) NOT NULL,
                    description TEXT NOT NULL,
                    status VARCHAR(50) NOT NULL DEFAULT 'available',
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
                """
                cursor.execute(sql)
                tables_created.append("pets")
                logger.info("✅ 宠物表创建成功")
                
                # 收藏表
                sql = """
                CREATE TABLE IF NOT EXISTS collections (
                    user_id INT NOT NULL,
                    pet_id INT NOT NULL,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    PRIMARY KEY (user_id, pet_id),
                    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
                    FOREIGN KEY (pet_id) REFERENCES pets(id) ON DELETE CASCADE
                ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
                """
                cursor.execute(sql)
                tables_created.append("collections")
                logger.info("✅ 收藏表创建成功")
                
                # 领养申请表
                sql = """
                CREATE TABLE IF NOT EXISTS applications (
                    id INT AUTO_INCREMENT PRIMARY KEY,
                    pet_id INT NOT NULL,
                    user_id INT NOT NULL,
                    user_name VARCHAR(255) NOT NULL,
                    phone VARCHAR(20) NOT NULL,
                    address TEXT NOT NULL,
                    reason TEXT NOT NULL,
                    status VARCHAR(50) NOT NULL DEFAULT 'pending',
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (pet_id) REFERENCES pets(id) ON DELETE CASCADE,
                    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
                ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
                """
                cursor.execute(sql)
                tables_created.append("applications")
                logger.info("✅ 领养申请表创建成功")
                
                # 宠物科普文章表
                sql = """
                CREATE TABLE IF NOT EXISTS knowledge_articles (
                    id INT AUTO_INCREMENT PRIMARY KEY,
                    title VARCHAR(255) NOT NULL,
                    content TEXT NOT NULL,
                    author VARCHAR(255) NOT NULL,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
                """
                cursor.execute(sql)
                tables_created.append("knowledge_articles")
                logger.info("✅ 宠物科普文章表创建成功")
                
                # 创建索引（修复语法）
                try:
                    # 检查索引是否存在并创建
                    cursor.execute("SHOW INDEX FROM pets WHERE Key_name = 'idx_pets_status'")
                    if not cursor.fetchone():
                        cursor.execute("CREATE INDEX idx_pets_status ON pets(status)")
                        logger.info("✅ pets表状态索引创建成功")
                    
                    cursor.execute("SHOW INDEX FROM applications WHERE Key_name = 'idx_applications_pet_id'")
                    if not cursor.fetchone():
                        cursor.execute("CREATE INDEX idx_applications_pet_id ON applications(pet_id)")
                        logger.info("✅ applications表宠物ID索引创建成功")
                    
                    cursor.execute("SHOW INDEX FROM applications WHERE Key_name = 'idx_applications_user_id'")
                    if not cursor.fetchone():
                        cursor.execute("CREATE INDEX idx_applications_user_id ON applications(user_id)")
                        logger.info("✅ applications表用户ID索引创建成功")
                    
                    cursor.execute("SHOW INDEX FROM applications WHERE Key_name = 'idx_applications_status'")
                    if not cursor.fetchone():
                        cursor.execute("CREATE INDEX idx_applications_status ON applications(status)")
                        logger.info("✅ applications表状态索引创建成功")
                        
                except Exception as e:
                    logger.warning(f"⚠️  索引创建警告: {str(e)}")
                
            return True
        except Exception as e:
            logger.error(f"❌ 创建数据表失败: {str(e)}")
            return False
    
    def create_test_data(self):
        """创建测试数据"""
        try:
            with self.connection.cursor() as cursor:
                # 检查是否已有数据
                cursor.execute("SELECT COUNT(*) FROM users")
                if cursor.fetchone()[0] > 0:
                    logger.info("⚠️  数据库中已有数据，跳过测试数据创建")
                    return True
                
                logger.info("📝 开始创建测试数据...")
                
                # 创建测试用户
                users = [
                    ("test@example.com", "测试用户", "123456"),
                    ("admin@example.com", "管理员", "123456"),
                    ("user1@example.com", "用户1", "123456")
                ]
                
                for email, username, password in users:
                    # 注意：实际项目中应该使用密码哈希
                    cursor.execute(
                        "INSERT INTO users (email, username, password) VALUES (%s, %s, %s)",
                        (email, username, password)
                    )
                
                logger.info("✅ 测试用户创建成功")
                
                # 创建测试宠物
                pets = [
                    ("小白", "狗", 2, "金毛", "温顺可爱的金毛犬，喜欢和人亲近，适合家庭饲养"),
                    ("咪咪", "猫", 1, "英短", "活泼可爱的英短猫，毛色纯正，性格温和"),
                    ("旺财", "狗", 3, "哈士奇", "精力充沛的哈士奇，需要大量运动，适合活跃家庭"),
                    ("花花", "猫", 1, "波斯猫", "优雅美丽的波斯猫，毛发柔顺，性格安静"),
                    ("大黄", "狗", 4, "拉布拉多", "聪明友善的拉布拉多，训练有素，适合有孩子的家庭")
                ]
                
                for name, pet_type, age, breed, description in pets:
                    cursor.execute(
                        "INSERT INTO pets (name, type, age, breed, description) VALUES (%s, %s, %s, %s, %s)",
                        (name, pet_type, age, breed, description)
                    )
                
                logger.info("✅ 测试宠物创建成功")
                
                # 创建测试科普文章
                articles = [
                    ("如何选择适合的宠物", "选择宠物需要考虑多方面因素：生活环境、时间精力、经济能力...", "宠物专家"),
                    ("狗狗训练基础指南", "训练狗狗需要耐心和正确的方法。首先要建立信任关系...", "训练师小王"),
                    ("猫咪健康护理常识", "猫咪的健康护理包括日常清洁、饮食管理、疫苗接种...", "兽医李医生")
                ]
                
                for title, content, author in articles:
                    cursor.execute(
                        "INSERT INTO knowledge_articles (title, content, author) VALUES (%s, %s, %s)",
                        (title, content, author)
                    )
                
                logger.info("✅ 测试科普文章创建成功")
                
            return True
        except Exception as e:
            logger.error(f"❌ 创建测试数据失败: {str(e)}")
            return False
    
    def verify_setup(self):
        """验证数据库设置"""
        try:
            with self.connection.cursor() as cursor:
                # 检查表是否存在
                tables = ['users', 'pets', 'collections', 'applications', 'knowledge_articles']
                for table in tables:
                    cursor.execute(f"SHOW TABLES LIKE '{table}'")
                    if not cursor.fetchone():
                        logger.error(f"❌ 表 {table} 不存在")
                        return False
                
                # 统计记录数
                cursor.execute("SELECT COUNT(*) FROM users")
                user_count = cursor.fetchone()[0]
                
                cursor.execute("SELECT COUNT(*) FROM pets")
                pet_count = cursor.fetchone()[0]
                
                cursor.execute("SELECT COUNT(*) FROM knowledge_articles")
                article_count = cursor.fetchone()[0]
                
                logger.info(f"📊 数据库验证完成:")
                logger.info(f"   - 用户数量: {user_count}")
                logger.info(f"   - 宠物数量: {pet_count}")
                logger.info(f"   - 文章数量: {article_count}")
                
                return True
                
        except Exception as e:
            logger.error(f"❌ 数据库验证失败: {str(e)}")
            return False
    
    def close(self):
        """关闭数据库连接"""
        if self.connection:
            self.connection.close()
            logger.info("✅ 数据库连接已关闭")
    
    def run_setup(self):
        """运行完整的数据库设置流程"""
        logger.info("🚀 开始项目数据库设置...")
        logger.info(f"连接配置: {self.user}@{self.host}:{self.port}")
        start_time = datetime.now()
        
        try:
            # 1. 连接数据库
            if not self.connect():
                return False
            
            # 2. 创建数据库
            if not self.create_database():
                return False
            
            # 3. 创建数据表
            if not self.create_tables():
                return False
            
            # 4. 创建测试数据
            if not self.create_test_data():
                return False
            
            # 5. 验证设置
            if not self.verify_setup():
                return False
            
            end_time = datetime.now()
            duration = (end_time - start_time).total_seconds()
            
            logger.info(f"🎉 项目数据库设置完成！耗时: {duration:.2f}秒")
            logger.info("📖 使用说明:")
            logger.info("   - 数据库名称: pets")
            logger.info("   - 连接名: stu")
            logger.info("   - 地址: localhost:3306")
            logger.info("   - 测试用户: test@example.com / 123456")
            logger.info("   - 管理员: admin@example.com / 123456")
            logger.info("   - 现在可以运行 Flask API 服务")
            
            return True
            
        except Exception as e:
            logger.error(f"❌ 数据库设置过程中出错: {str(e)}")
            return False
        finally:
            self.close()

def main():
    """主函数"""
    print("🐾 项目数据库创建工具")
    print("=" * 50)
    print("根据create_tables.sql内容创建数据库")
    print("连接配置: root@localhost:3306 (连接名: stu)")
    print("=" * 50)
    
    # 获取密码
    password = getpass.getpass("请输入MySQL root用户密码: ")
    
    # 创建数据库实例
    db_creator = ProjectDatabaseCreator(
        host='localhost',
        port=3306,
        user='root',
        password=password
    )
    
    # 运行设置
    success = db_creator.run_setup()
    
    if success:
        print("\n✅ 数据库创建成功！")
    else:
        print("\n❌ 数据库创建失败，请查看 project_database.log 获取详细信息")

if __name__ == "__main__":
    main()