import pymysql

def verify_tables():
    try:
        # 连接数据库
        conn = pymysql.connect(
            host='127.0.0.1',
            port=3305,
            user='root',
            password='123456',  # 使用用户提供的密码
            charset='utf8mb4'
        )
        
        cursor = conn.cursor()
        
        # 创建数据库（如果不存在）
        cursor.execute("CREATE DATABASE IF NOT EXISTS pets CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci")
        
        # 选择数据库
        cursor.execute("USE pets")
        
        # 查询数据库中的所有表
        cursor.execute("SHOW TABLES")
        tables = cursor.fetchall()
        
        print("\n数据库 'pets' 中的表：")
        for table in tables:
            print(f"- {table[0]}")
        
        # 检查我们创建的表是否都存在
        expected_tables = ['users', 'pets', 'collections', 'applications', 'knowledge_articles']
        print("\n验证表是否创建成功：")
        for table in expected_tables:
            if any(table in t for t in tables):
                print(f"✓ 表 '{table}' 创建成功")
                
                # 显示表结构
                cursor.execute(f"DESCRIBE {table}")
                print(f"  表结构：")
                columns = cursor.fetchall()
                print("  +------------+---------------+------+-----+---------+")
                print("  | Field      | Type          | Null | Key | Default |")
                print("  +------------+---------------+------+-----+---------+")
                for column in columns:
                    print(f"  | {column[0]:<10} | {column[1]:<13} | {column[2]:<4} | {column[3]:<3} | {column[4]:<7} |")
                print("  +------------+---------------+------+-----+---------+")
            else:
                print(f"✗ 表 '{table}' 创建失败")
                
        cursor.close()
        conn.close()
        
        print("\n验证完成！")
        
    except Exception as e:
        print(f"验证过程中出错：{e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    print("开始验证MySQL数据表...")
    verify_tables()
