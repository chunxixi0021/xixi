#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
MySQL连接测试脚本
"""

import pymysql
import getpass

def test_mysql_connection():
    """测试MySQL连接"""
    print("🐾 MySQL连接测试工具")
    print("=" * 40)
    
    # 获取连接参数
    host = input("请输入主机地址 (默认: localhost): ").strip() or "localhost"
    port = input("请输入端口号 (默认: 3306): ").strip() or "3306"
    port = int(port)
    user = input("请输入用户名 (默认: root): ").strip() or "root"
    password = getpass.getpass("请输入密码 (无密码直接回车): ")
    
    print(f"\n正在连接 {user}@{host}:{port}...")
    
    try:
        # 尝试连接
        connection = pymysql.connect(
            host=host,
            port=port,
            user=user,
            password=password,
            charset='utf8mb4',
            autocommit=True
        )
        
        print("✅ 连接成功！")
        
        # 显示数据库列表
        with connection.cursor() as cursor:
            cursor.execute("SHOW DATABASES")
            databases = cursor.fetchall()
            print("\n📊 数据库列表:")
            for db in databases:
                print(f"   - {db[0]}")
        
        connection.close()
        return True
        
    except Exception as e:
        print(f"❌ 连接失败: {str(e)}")
        return False

if __name__ == "__main__":
    test_mysql_connection()