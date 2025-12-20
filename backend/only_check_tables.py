import pymysql

def only_check_tables():
    print("仅检查pets数据库中的表")
    print("=" * 30)
    
    try:
        # 直接连接到pets数据库
        conn = pymysql.connect(
            host='127.0.0.1',
            port=3305,
            user='root',
            password='123456',
            database='pets',
            charset='utf8mb4'
        )
        
        cursor = conn.cursor()
        
        # 1. 查看当前连接信息
        cursor.execute("SELECT USER(), HOST(), DATABASE()")
        user_info = cursor.fetchone()
        print(f"连接用户: {user_info[0]}")
        print(f"连接主机: {user_info[1]}")
        print(f"当前数据库: {user_info[2]}")
        
        # 2. 查看pets数据库中的所有表
        print("\n2. pets数据库中的表:")
        cursor.execute("SHOW TABLES")
        tables = cursor.fetchall()
        
        if tables:
            print("✓ 找到以下表:")
            for table in tables:
                table_name = table[0]
                print(f"   - {table_name}")
                
                # 3. 查看每个表的结构
                cursor.execute(f"DESCRIBE {table_name}")
                structure = cursor.fetchall()
                print("     表结构:")
                for field in structure:
                    print(f"       {field[0]} ({field[1]}) {'NOT NULL' if field[2] == 'NO' else ''} {field[3] if field[3] else ''} {field[4] if field[4] else ''}")
                
                # 4. 查看每个表的索引
                cursor.execute(f"SHOW INDEX FROM {table_name}")
                indexes = cursor.fetchall()
                if indexes:
                    print("     索引:")
                    for idx in indexes:
                        print(f"       - {idx[2]} ({idx[4]})")
                
                # 5. 统计每个表的记录数
                cursor.execute(f"SELECT COUNT(*) FROM {table_name}")
                count = cursor.fetchone()[0]
                print(f"     记录数: {count}")
        else:
            print("❌ 未找到任何表！")
        
        # 6. 测试查询数据
        print("\n3. 测试查询数据:")
        if tables:
            for table in tables[:1]:  # 只测试第一个表
                table_name = table[0]
                try:
                    cursor.execute(f"SELECT * FROM {table_name} LIMIT 3")
                    data = cursor.fetchall()
                    if data:
                        print(f"✓ {table_name}表中的数据:")
                        for row in data:
                            print(f"   {row}")
                    else:
                        print(f"✓ {table_name}表为空")
                except Exception as e:
                    print(f"✗ 查询{table_name}失败: {e}")
        
        print("\n" + "=" * 30)
        print("检查完成！")
        print("\nNavicat连接提示:")
        print("- 主机: 127.0.0.1")
        print("- 端口: 3305  (非常重要！确保不是3306)")
        print("- 用户名: root")
        print("- 密码: 123456")
        print("- 数据库: pets")
        print("\n连接后请执行: SHOW TABLES;")
        
    except Exception as e:
        print(f"\n❌ 错误: {e}")
    finally:
        if 'conn' in locals():
            conn.close()
            print("\n✓ 数据库连接已关闭")

if __name__ == "__main__":
    only_check_tables()
