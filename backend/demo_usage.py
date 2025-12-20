import pymysql

def demo_usage():
    print("宠物领养平台数据库使用示例")
    print("=" * 40)
    
    try:
        # 连接到MySQL服务器并选择pets数据库
        conn = pymysql.connect(
            host='127.0.0.1',
            port=3305,
            user='root',
            password='123456',
            db='pets',  # 直接指定数据库名
            charset='utf8mb4'
        )
        
        cursor = conn.cursor()
        print("\n✓ 成功连接到pets数据库")
        
        # 1. 查看数据库中的表
        print("\n1. 数据库中的表：")
        cursor.execute("SHOW TABLES")
        tables = cursor.fetchall()
        for table in tables:
            print(f"   - {table[0]}")
        
        # 2. 插入示例数据
        print("\n2. 插入示例数据...")
        
        # 插入用户数据
        user_sql = """
        INSERT INTO users (email, username, password, created_at) 
        VALUES ('test@example.com', '测试用户', '123456', NOW())
        """
        cursor.execute(user_sql)
        user_id = conn.insert_id()
        print(f"   ✓ 插入用户数据，ID: {user_id}")
        
        # 插入宠物数据
        pet_sql = """
        INSERT INTO pets (name, type, age, breed, description, status, created_at) 
        VALUES ('小白', '狗', 2, '拉布拉多', '一只可爱的拉布拉多犬', 'available', NOW())
        """
        cursor.execute(pet_sql)
        pet_id = conn.insert_id()
        print(f"   ✓ 插入宠物数据，ID: {pet_id}")
        
        # 3. 查询数据
        print("\n3. 查询数据...")
        
        # 查询用户数据
        cursor.execute("SELECT * FROM users")
        users = cursor.fetchall()
        print("   用户数据：")
        for user in users:
            print(f"     ID: {user[0]}, 邮箱: {user[1]}, 用户名: {user[2]}, 创建时间: {user[4]}")
        
        # 查询宠物数据
        cursor.execute("SELECT * FROM pets")
        pets = cursor.fetchall()
        print("\n   宠物数据：")
        for pet in pets:
            print(f"     ID: {pet[0]}, 名字: {pet[1]}, 类型: {pet[2]}, 年龄: {pet[3]}, 状态: {pet[6]}")
        
        # 4. 验证表结构
        print("\n4. 表结构示例（pets表）：")
        cursor.execute("DESCRIBE pets")
        columns = cursor.fetchall()
        print("   +------------+----------------+------+")
        print("   | 字段名     | 类型           | 键   |")
        print("   +------------+----------------+------+")
        for col in columns:
            field = col[0]
            col_type = col[1]
            key = col[3] if col[3] else "-"
            print(f"   | {field:<10} | {col_type:<14} | {key:<3} |")
        print("   +------------+----------------+------+")
        
        # 提交事务
        conn.commit()
        print("\n✓ 所有操作成功完成！")
        
        print("\n" + "=" * 40)
        print("使用提示：")
        print("1. 连接数据库时请确保指定了正确的数据库名 'pets'")
        print("2. 表已经成功创建，并且可以正常使用")
        print("3. 所有表目前都有示例数据，可以通过查询验证")
        
    except Exception as e:
        print(f"\n❌ 错误: {e}")
        import traceback
        traceback.print_exc()
    finally:
        if 'conn' in locals():
            conn.close()
            print("\n✓ 数据库连接已关闭")

if __name__ == "__main__":
    demo_usage()
