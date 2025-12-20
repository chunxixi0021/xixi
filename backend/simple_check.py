import pymysql

def check_and_create_tables():
    print("简单MySQL检查和表创建")
    print("=" * 40)
    
    try:
        # 连接数据库
        conn = pymysql.connect(
            host='127.0.0.1',
            port=3305,
            user='root',
            password='123456',
            charset='utf8mb4'
        )
        
        cursor = conn.cursor()
        
        # 1. 查看MySQL版本
        cursor.execute("SELECT VERSION()")
        version = cursor.fetchone()[0]
        print(f"MySQL版本: {version}")
        
        # 2. 查看服务器端口
        cursor.execute("SHOW VARIABLES LIKE 'port'")
        port = cursor.fetchone()[1]
        print(f"服务器端口: {port}")
        
        # 3. 查看所有数据库
        cursor.execute("SHOW DATABASES")
        databases = cursor.fetchall()
        print("\n所有数据库:")
        for db in databases:
            print(f"  - {db[0]}")
        
        # 4. 创建pets数据库（如果不存在）
        cursor.execute("CREATE DATABASE IF NOT EXISTS pets CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci")
        print("\n✓ 确保pets数据库存在")
        
        # 5. 使用pets数据库
        cursor.execute("USE pets")
        print("✓ 已切换到pets数据库")
        
        # 6. 查看当前数据库
        cursor.execute("SELECT DATABASE()")
        current_db = cursor.fetchone()[0]
        print(f"当前数据库: {current_db}")
        
        # 7. 重新创建所有表
        print("\n开始创建表...")
        
        # 读取SQL脚本
        with open('create_tables.sql', 'r', encoding='utf8') as f:
            sql_script = f.read()
        
        # 执行SQL脚本
        sql_statements = sql_script.split(';')
        for i, statement in enumerate(sql_statements):
            statement = statement.strip()
            if statement and not statement.startswith('--'):
                cursor.execute(statement)
        
        conn.commit()
        print("✓ 所有表创建完成！")
        
        # 8. 查看已创建的表
        cursor.execute("SHOW TABLES")
        tables = cursor.fetchall()
        
        print("\n已创建的表:")
        if tables:
            for table in tables:
                print(f"  - {table[0]}")
        else:
            print("  没有发现任何表！")
        
        # 9. 测试插入一条数据
        print("\n测试插入数据:")
        try:
            cursor.execute("INSERT INTO users (email, username, password, created_at) VALUES ('test@example.com', 'testuser', 'password123', NOW())")
            conn.commit()
            print("✓ 成功插入一条用户数据")
        except Exception as e:
            print(f"✗ 插入数据失败: {e}")
        
        # 10. 查询用户数据
        print("\n查询用户数据:")
        cursor.execute("SELECT * FROM users")
        users = cursor.fetchall()
        for user in users:
            print(f"  - 用户ID: {user[0]}, 邮箱: {user[1]}, 用户名: {user[2]}")
        
        print("\n" + "=" * 40)
        print("检查完成！")
        print(f"\nNavicat连接建议:")
        print(f"  - 主机: 127.0.0.1")
        print(f"  - 端口: {port}")
        print(f"  - 用户名: root")
        print(f"  - 密码: 123456")
        print(f"  - 数据库: pets")
        print(f"  连接后执行: SHOW TABLES;")
        
    except Exception as e:
        print(f"\n❌ 错误: {e}")
    finally:
        if 'conn' in locals():
            conn.close()
            print("\n✓ 数据库连接已关闭")

if __name__ == "__main__":
    check_and_create_tables()
