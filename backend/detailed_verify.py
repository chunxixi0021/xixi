import pymysql
import sys

def detailed_verify():
    print("宠物领养平台数据库详细验证")
    print("=" * 40)
    
    try:
        # 1. 测试连接到MySQL服务器
        print("\n1. 测试连接到MySQL服务器...")
        conn = pymysql.connect(
            host='127.0.0.1',
            port=3305,
            user='root',
            password='123456',
            charset='utf8mb4',
            connect_timeout=10
        )
        print("✓ 成功连接到MySQL服务器")
        
        cursor = conn.cursor()
        
        # 2. 查看所有可用的数据库
        print("\n2. 查看所有可用的数据库：")
        cursor.execute("SHOW DATABASES")
        databases = cursor.fetchall()
        
        db_list = [db[0] for db in databases]
        for db in db_list:
            status = "(当前使用)" if db == 'pets' else ""
            print(f"- {db} {status}")
        
        # 3. 创建pets数据库（如果不存在）
        print("\n3. 创建/检查pets数据库...")
        cursor.execute("CREATE DATABASE IF NOT EXISTS pets CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci")
        print("✓ 确保pets数据库存在")
        
        # 4. 切换到pets数据库
        print("\n4. 切换到pets数据库...")
        cursor.execute("USE pets")
        print("✓ 已切换到pets数据库")
        
        # 5. 查看当前数据库
        print("\n5. 验证当前使用的数据库：")
        cursor.execute("SELECT DATABASE()")
        current_db = cursor.fetchone()
        print(f"   当前数据库: {current_db[0]}")
        
        # 6. 查看pets数据库中的表
        print("\n6. 查看pets数据库中的表：")
        cursor.execute("SHOW TABLES")
        tables = cursor.fetchall()
        
        if not tables:
            print("   ❌ pets数据库中没有表！")
            
            # 尝试重新创建表
            print("   尝试重新创建表...")
            recreate_tables(cursor, conn)
            
            # 再次检查表
            cursor.execute("SHOW TABLES")
            tables = cursor.fetchall()
        
        # 7. 显示表信息
        print("\n7. 表详情：")
        if tables:
            print("   ✓ pets数据库中有以下表：")
            for table in tables:
                table_name = table[0]
                print(f"     - {table_name}")
                
                # 统计每个表的记录数
                cursor.execute(f"SELECT COUNT(*) FROM {table_name}")
                count = cursor.fetchone()[0]
                print(f"       记录数: {count}")
        else:
            print("   ❌ 仍然没有在pets数据库中找到表！")
            
    except Exception as e:
        print(f"\n❌ 错误: {e}")
        import traceback
        traceback.print_exc()
    finally:
        if 'conn' in locals():
            conn.close()
            print("\n✓ 数据库连接已关闭")

def recreate_tables(cursor, conn):
    """重新创建所有表"""
    try:
        # 读取SQL文件
        with open('create_tables.sql', 'r', encoding='utf8') as f:
            sql_commands = f.read()
        
        # 执行SQL命令
        for command in sql_commands.split(';'):
            command = command.strip()
            if command and not command.startswith('--'):
                cursor.execute(command)
        
        conn.commit()
        print("   ✓ 表已重新创建")
    except Exception as e:
        print(f"   ❌ 重新创建表失败: {e}")
        conn.rollback()

if __name__ == "__main__":
    detailed_verify()
