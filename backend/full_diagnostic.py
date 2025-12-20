import pymysql
import time

def full_diagnostic():
    print("完整MySQL诊断")
    print("=" * 50)
    
    try:
        # 连接到MySQL服务器
        conn_server = pymysql.connect(
            host='127.0.0.1',
            port=3305,
            user='root',
            password='123456'
        )
        
        cursor_server = conn_server.cursor()
        
        print("\n1. MySQL服务器信息：")
        cursor_server.execute("SELECT VERSION()")
        version = cursor_server.fetchone()[0]
        print(f"   版本: {version}")
        
        cursor_server.execute("SHOW VARIABLES LIKE 'port'")
        port = cursor_server.fetchone()[1]
        print(f"   端口: {port}")
        
        print("\n2. 所有数据库：")
        cursor_server.execute("SHOW DATABASES")
        databases = cursor_server.fetchone()
        for db in databases:
            print(f"   - {db}")
        
        # 创建pets数据库（如果不存在）
        cursor_server.execute("CREATE DATABASE IF NOT EXISTS pets CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci")
        print("\n3. 确保pets数据库存在")
        
        conn_server.close()
        
        # 直接连接到pets数据库
        conn_pets = pymysql.connect(
            host='127.0.0.1',
            port=3305,
            user='root',
            password='123456',
            database='pets'
        )
        
        cursor_pets = conn_pets.cursor()
        
        print("\n4. pets数据库详细信息：")
        cursor_pets.execute("SELECT DATABASE()")
        current_db = cursor_pets.fetchone()[0]
        print(f"   当前数据库: {current_db}")
        
        cursor_pets.execute("SHOW TABLES")
        tables_before = cursor_pets.fetchall()
        print(f"   现有表数量: {len(tables_before)}")
        if tables_before:
            print("   现有表:")
            for table in tables_before:
                print(f"     - {table[0]}")
        
        # 读取SQL脚本并修改为更安全的语法
        print("\n5. 准备SQL脚本（使用安全语法）")
        
        with open('create_tables.sql', 'r', encoding='utf8') as f:
            sql_content = f.read()
        
        # 添加IF NOT EXISTS到CREATE TABLE语句
        import re
        safe_sql_content = re.sub(r'CREATE TABLE', 'CREATE TABLE IF NOT EXISTS', sql_content)
        
        # 添加IF NOT EXISTS到CREATE INDEX语句
        safe_sql_content = re.sub(r'CREATE INDEX', 'CREATE INDEX IF NOT EXISTS', safe_sql_content)
        
        # 执行安全的SQL脚本
        print("\n6. 执行安全的SQL脚本：")
        sql_statements = safe_sql_content.split(';')
        for i, statement in enumerate(sql_statements):
            statement = statement.strip()
            if statement and not statement.startswith('--'):
                try:
                    cursor_pets.execute(statement)
                    print(f"   ✓ 执行语句 {i+1} 成功")
                except Exception as e:
                    print(f"   ✗ 执行语句 {i+1} 失败: {e}")
        
        conn_pets.commit()
        print("\n7. 提交更改完成")
        
        # 再次检查表
        print("\n8. 执行SHOW TABLES：")
        cursor_pets.execute("SHOW TABLES")
        tables_after = cursor_pets.fetchall()
        
        print(f"   最终表数量: {len(tables_after)}")
        if tables_after:
            print("   ✓ 成功创建以下表：")
            for table in tables_after:
                table_name = table[0]
                print(f"     - {table_name}")
                
                # 检查表的引擎
                cursor_pets.execute(f"SHOW TABLE STATUS LIKE '{table_name}'")
                table_status = cursor_pets.fetchone()
                if table_status:
                    print(f"       引擎: {table_status[1]}")
                    print(f"       行计数: {table_status[4]}")
        
        # 测试直接查询
        print("\n9. 测试直接查询：")
        if tables_after:
            for table in tables_after[:3]:  # 测试前3个表
                table_name = table[0]
                try:
                    cursor_pets.execute(f"SELECT * FROM {table_name} LIMIT 1")
                    result = cursor_pets.fetchall()
                    if result:
                        print(f"   ✓ {table_name}: 可查询，有数据")
                    else:
                        print(f"   ✓ {table_name}: 可查询，表为空")
                except Exception as e:
                    print(f"   ✗ {table_name}: 查询失败: {e}")
        
        # 检查数据库权限
        print("\n10. 检查权限：")
        cursor_pets.execute("SHOW GRANTS")
        grants = cursor_pets.fetchall()
        print("   当前用户权限：")
        for grant in grants:
            print(f"     {grant[0]}")
        
        # 检查字符集
        print("\n11. 数据库字符集：")
        cursor_pets.execute("SHOW VARIABLES LIKE 'character_set%'")
        charsets = cursor_pets.fetchall()
        for charset in charsets:
            print(f"     {charset[0]}: {charset[1]}")
        
        conn_pets.close()
        
        print("\n" + "=" * 50)
        print("诊断完成！")
        print("\nNavicat解决方案：")
        print("1. 右键点击连接名 → 刷新")
        print("2. 右键点击pets数据库 → 刷新")
        print("3. 右键点击表文件夹 → 刷新")
        print("4. 或关闭Navicat并重新打开")
        print("\n如果仍然看不到表，请尝试在Navicat中直接执行：")
        print("USE pets;")
        print("SHOW TABLES;")
        
    except Exception as e:
        print(f"\n❌ 全局错误: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    full_diagnostic()
