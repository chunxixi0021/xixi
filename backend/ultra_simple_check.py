import pymysql

def ultra_simple_check():
    print("超简单MySQL表检查")
    print("=" * 25)
    
    try:
        # 连接数据库
        conn = pymysql.connect(
            host='127.0.0.1',
            port=3305,
            user='root',
            password='123456',
            database='pets'
        )
        
        cursor = conn.cursor()
        
        print("✓ 成功连接到MySQL")
        print("✓ 已选择pets数据库")
        
        # 只执行SHOW TABLES
        print("\n执行 SHOW TABLES;")
        cursor.execute("SHOW TABLES")
        tables = cursor.fetchall()
        
        print("\n结果:")
        if tables:
            print(f"✓ 找到 {len(tables)} 个表:")
            for i, table in enumerate(tables):
                print(f"   {i+1}. {table[0]}")
        else:
            print("❌ 没有找到任何表！")
        
        # 尝试直接查询表
        print("\n尝试查询users表:")
        try:
            cursor.execute("SELECT * FROM users LIMIT 1")
            result = cursor.fetchall()
            if result:
                print("✓ users表存在并可以查询")
                print(f"   表字段数: {len(result[0])}")
            else:
                print("✓ users表存在但为空")
        except Exception as e:
            print(f"✗ 查询users表失败: {e}")
        
        conn.close()
        print("\n✓ 连接已关闭")
        
    except Exception as e:
        print(f"\n❌ 错误: {e}")
        print("请检查MySQL服务是否运行在端口3305")

if __name__ == "__main__":
    ultra_simple_check()
