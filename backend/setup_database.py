#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
宠物领养平台数据库初始化脚本
支持MySQL数据库的完整初始化
"""

import os
import sys
import pymysql
from datetime import datetime
import logging

# 配置日志
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.StreamHandler(),
        logging.FileHandler('database_setup.log', encoding='utf-8')
    ]
)
logger = logging.getLogger(__name__)

class DatabaseSetup:
    def __init__(self, host='127.0.0.1', port=3305, user='root', password='123456', charset='utf8mb4'):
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
        """创建数据库"""
        try:
            with self.connection.cursor() as cursor:
                # 创建数据库
                cursor.execute("""
                    CREATE DATABASE IF NOT EXISTS pet_adoption_platform 
                    CHARACTER SET utf8mb4 
                    COLLATE utf8mb4_unicode_ci
                """)
                logger.info("✅ 数据库 'pet_adoption_platform' 创建成功")
                
                # 使用数据库
                cursor.execute("USE pet_adoption_platform")
                logger.info("✅ 切换到数据库 'pet_adoption_platform'")
                
                return True
        except Exception as e:
            logger.error(f"❌ 创建数据库失败: {str(e)}")
            return False
    
    def create_tables(self):
        """创建数据表"""
        try:
            with self.connection.cursor() as cursor:
                # 读取SQL文件
                sql_file_path = os.path.join(os.path.dirname(__file__), 'enhanced_create_tables.sql')
                
                if not os.path.exists(sql_file_path):
                    logger.error(f"❌ SQL文件不存在: {sql_file_path}")
                    return False
                
                logger.info(f"📖 正在读取SQL文件: {sql_file_path}")
                
                with open(sql_file_path, 'r', encoding='utf-8') as f:
                    sql_content = f.read()
                
                # 分割SQL语句并执行
                statements = sql_content.split(';')
                total_statements = len([s for s in statements if s.strip()])
                executed = 0
                
                logger.info(f"📝 开始执行SQL语句，共 {total_statements} 条")
                
                for statement in statements:
                    statement = statement.strip()
                    if statement:
                        try:
                            cursor.execute(statement)
                            executed += 1
                            
                            # 显示进度
                            if executed % 10 == 0:
                                logger.info(f"📊 进度: {executed}/{total_statements}")
                                
                        except Exception as e:
                            logger.warning(f"⚠️  执行SQL语句失败: {str(e)}")
                            logger.warning(f"SQL: {statement[:200]}...")
                            continue
                
                logger.info(f"✅ 数据表创建完成，成功执行 {executed}/{total_statements} 条语句")
                return True
                
        except Exception as e:
            logger.error(f"❌ 创建数据表失败: {str(e)}")
            return False
    
    def verify_setup(self):
        """验证数据库设置"""
        try:
            with self.connection.cursor() as cursor:
                # 检查数据库是否存在
                cursor.execute("""
                    SELECT COUNT(*) as count 
                    FROM information_schema.tables 
                    WHERE table_schema = 'pet_adoption_platform'
                """)
                table_count = cursor.fetchone()[0]
                
                logger.info(f"📊 数据库中共有 {table_count} 张表")
                
                # 获取表列表
                cursor.execute("""
                    SELECT table_name 
                    FROM information_schema.tables 
                    WHERE table_schema = 'pet_adoption_platform'
                    ORDER BY table_name
                """)
                tables = [row[0] for row in cursor.fetchall()]
                
                logger.info("📋 数据表列表:")
                for table in tables:
                    logger.info(f"   - {table}")
                
                # 检查默认数据
                cursor.execute("SELECT COUNT(*) FROM pet_adoption_platform.pet_categories")
                category_count = cursor.fetchone()[0]
                logger.info(f"📈 默认分类数据: {category_count} 条")
                
                cursor.execute("SELECT COUNT(*) FROM pet_adoption_platform.system_settings")
                setting_count = cursor.fetchone()[0]
                logger.info(f"⚙️  系统配置数据: {setting_count} 条")
                
                return True
                
        except Exception as e:
            logger.error(f"❌ 验证数据库设置失败: {str(e)}")
            return False
    
    def create_test_data(self):
        """创建测试数据"""
        try:
            with self.connection.cursor() as cursor:
                logger.info("🧪 开始创建测试数据...")
                
                # 创建测试用户
                cursor.execute("""
                    INSERT INTO pet_adoption_platform.users (email, username, password, phone, address, status)
                    VALUES 
                    ('test@example.com', '测试用户', 'pbkdf2:sha256:260000$kH6VJiCmRzQoWdOa$8c7ac9e2e46e9a8b94f6d8a7c5f1b9a8e5c3d2f1a9b8c7d6e5f4a3b2c1d0e9f8', '13800138000', '北京市朝阳区', 'active'),
                    ('admin@example.com', '管理员', 'pbkdf2:sha256:260000$kH6VJiCmRzQoWdOa$8c7ac9e2e46e9a8b94f6d8a7c5f1b9a8e5c3d2f1a9b8c7d6e5f4a3b2c1d0e9f8', '13900139000', '上海市浦东新区', 'active')
                """)
                logger.info("✅ 测试用户创建成功")
                
                # 创建测试品种数据
                cursor.execute("""
                    INSERT INTO pet_adoption_platform.pet_breeds (category_id, name, description, characteristics, care_requirements)
                    VALUES 
                    (1, '拉布拉多', '温顺友好的大型犬', '聪明、忠诚、友善', '需要大量运动，定期梳理毛发'),
                    (1, '金毛寻回犬', '受欢迎的家庭犬', '温顺、聪明、活泼', '需要充足运动，注意关节健康'),
                    (2, '英国短毛猫', '温和的猫咪品种', '温顺、独立、安静', '定期梳理，注意口腔健康'),
                    (2, '波斯猫', '长毛猫品种', '优雅、安静、温顺', '需要每日梳理毛发，定期洗澡')
                """)
                logger.info("✅ 测试品种数据创建成功")
                
                # 创建测试宠物
                cursor.execute("""
                    INSERT INTO pet_adoption_platform.pets (
                        name, category_id, breed_id, age, gender, description, 
                        personality, health_status, location_city, contact_person, contact_phone,
                        status, owner_id, view_count, favorite_count, published_at
                    ) VALUES 
                    ('小白', 1, 1, 2, 'male', '性格温顺，喜欢和人玩耍', '活泼、友善、聪明', '健康状况良好', '北京市', '张先生', '13800138000', 'available', 1, 15, 3, NOW()),
                    ('小花', 2, 3, 1, 'female', '毛发柔软，很亲人', '温顺、安静、优雅', '已接种疫苗', '上海市', '李女士', '13900139000', 'available', 2, 8, 1, NOW()),
                    ('小黑', 1, 2, 3, 'male', '聪明，训练有素', '忠诚、活泼、易训练', '健康状况优秀', '广州市', '王先生', '13600136000', 'available', 1, 12, 2, NOW())
                """)
                logger.info("✅ 测试宠物数据创建成功")
                
                # 创建测试科普文章
                cursor.execute("""
                    INSERT INTO pet_adoption_platform.knowledge_articles (
                        title, slug, content, summary, author_id, author_name, 
                        category, view_count, like_count, status, published_at, is_featured
                    ) VALUES 
                    ('如何正确照顾狗狗', 'how-to-care-for-dogs', '狗狗是人类最好的朋友，需要我们的细心照顾。首先，要给狗狗提供足够的食物和水。其次，要定期带狗狗去看兽医，进行体检和接种疫苗。此外，还需要每天带狗狗出去散步，让它有足够的运动量。最后，要给狗狗提供一个温暖舒适的家。', '狗狗护理的基础知识', 2, '宠物专家', '护理指南', 25, 5, 'published', NOW(), TRUE),
                    ('猫咪的饮食注意事项', 'cat-diet-tips', '猫咪是一种挑剔的动物，对饮食有很多要求。首先，要给猫咪提供高质量的猫粮，确保营养均衡。其次，要给猫咪提供新鲜的水，每天更换。此外，要注意不要给猫咪喂食人类的食物，尤其是巧克力、洋葱、大蒜等对猫咪有毒的食物。最后，要定期给猫咪清洁食盆和水盆。', '猫咪饮食健康指南', 2, '宠物医生', '营养健康', 18, 3, 'published', NOW(), FALSE)
                """)
                logger.info("✅ 测试科普文章创建成功")
                
                logger.info("✅ 测试数据创建完成！")
                return True
                
        except Exception as e:
            logger.error(f"❌ 创建测试数据失败: {str(e)}")
            return False
    
    def close(self):
        """关闭数据库连接"""
        if self.connection:
            self.connection.close()
            logger.info("🔒 数据库连接已关闭")
    
    def run_full_setup(self, include_test_data=True):
        """运行完整的数据库设置流程"""
        logger.info("🚀 开始宠物领养平台数据库设置...")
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
            
            # 4. 验证设置
            if not self.verify_setup():
                return False
            
            # 5. 创建测试数据（可选）
            if include_test_data:
                if not self.create_test_data():
                    logger.warning("⚠️  测试数据创建失败，但数据库主体设置成功")
            
            end_time = datetime.now()
            duration = (end_time - start_time).total_seconds()
            
            logger.info(f"🎉 数据库设置完成！耗时: {duration:.2f}秒")
            logger.info("📖 使用说明:")
            logger.info("   - 数据库名称: pet_adoption_platform")
            logger.info("   - 测试用户: test@example.com / 123456")
            logger.info("   - 管理员: admin@example.com / 123456")
            logger.info("   - 现在可以运行 app_enhanced.py 启动增强版API服务")
            
            return True
            
        except Exception as e:
            logger.error(f"❌ 数据库设置过程中出错: {str(e)}")
            return False
        finally:
            self.close()

def main():
    """主函数"""
    print("🐾 宠物领养平台数据库设置工具")
    print("=" * 50)
    
    # 数据库连接配置
    config = {
        'host': '127.0.0.1',
        'port': 3305,
        'user': 'root',
        'password': '123456'
    }
    
    print(f"数据库配置: {config['user']}@{config['host']}:{config['port']}")
    print("=" * 50)
    
    # 创建数据库设置实例
    setup = DatabaseSetup(**config)
    
    # 询问是否包含测试数据
    while True:
        include_test = input("是否创建测试数据? (y/n): ").strip().lower()
        if include_test in ['y', 'n']:
            include_test_data = include_test == 'y'
            break
        print("请输入 'y' 或 'n'")
    
    # 运行设置
    success = setup.run_full_setup(include_test_data=include_test_data)
    
    if success:
        print("\n🎉 数据库设置成功完成！")
        print("📖 查看 database_setup.log 获取详细日志")
    else:
        print("\n❌ 数据库设置失败，请查看 database_setup.log 获取错误信息")
        sys.exit(1)

if __name__ == '__main__':
    main()