import pymysql
import socket

def check_mysql_info():
    print("MySQL服务器详细信息检查")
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
        
        # 1. 查看MySQL服务器信息
        print("\n1. MySQL服务器信息：")
        cursor.execute("SELECT VERSION()")
        version = cursor.fetchone()
        print(f"   版本: {version[0]}")
        
        # 2. 查看当前连接信息
        print("\n2. 当前连接信息：")
        cursor.execute("SELECT CONNECTION_ID(), USER(), HOST(), DATABASE()")
        conn_info = cursor.fetchone()
        print(f"   连接ID: {conn_info[0]}")
        print(f"   用户: {conn_info[1]}")
        print(f"   主机: {conn_info[2]}")
        print(f"   当前数据库: {conn_info[3] if conn_info[3] else '未选择'}")
        
        # 3. 查看服务器配置
        print("\n3. 服务器配置：")
        cursor.execute("SHOW VARIABLES LIKE 'port'")
        port = cursor.fetchone()
        print(f"   端口: {port[1]}")
        
        cursor.execute("SHOW VARIABLES LIKE 'datadir'")
        datadir = cursor.fetchone()
        print(f"   数据目录: {datadir[1]}")
        
        # 4. 重新创建pets数据库和表
        print("\n4. 重新创建pets数据库和表：")
        
        # 创建数据库（如果不存在）
        cursor.execute("CREATE DATABASE IF NOT EXISTS pets CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci")
        print("   ✓ 创建/确保pets数据库存在")
        
        # 使用pets数据库
        cursor.execute("USE pets")
        print("   ✓ 切换到pets数据库")
        
        # 读取并执行SQL脚本
        with open('create_tables.sql', 'r', encoding='utf8') as f:
            sql_script = f.read()
        
        # 分割SQL语句并执行
        sql_statements = sql_script.split(';')
        for statement in sql_statements:
            statement = statement.strip()
            if statement and not statement.startswith('--'):
                cursor.execute(statement)
        
        conn.commit()
        print("   ✓ 成功执行SQL脚本，创建所有表")
        
        # 5. 再次检查pets数据库中的表
        print("\n5. 验证pets数据库中的表：")
        cursor.execute("SHOW TABLES")
        tables = cursor.fetchall()
        
        if tables:
            print("   ✓ 成功创建以下表：")
            for table in tables:
                print(f"     - {table[0]}")
                
                # 统计每个表的记录数
                cursor.execute(f"SELECT COUNT(*) FROM {table[0]}")
                count = cursor.fetchone()[0]
                print(f"       记录数: {count}")
        else:
            print("   ❌ 未能创建任何表！")
        
        # 6. 检查服务器IP和端口
        print("\n6. 网络连接信息：")
        hostname = socket.gethostname()
        ip_address = socket.gethostbyname(hostname)
        print(f"   本地主机名: {hostname}")
        print(f"   本地IP地址: {ip_address}")
        print(f"   MySQL连接地址: 127.0.0.1:{port[1]}")
        
        print("\n" + "=" * 40)
        print("检查完成！")
        print("建议：")
        print("1. 确认Navicat连接的MySQL端口是否为3305")
        print("2. 确认Navicat连接的用户名和密码是否正确")
        print("3. 确认Navicat选择的数据库是否为pets")
        
    except Exception as e:
        print(f"\n❌ 错误: {e}")
        import traceback
        traceback.print_exc()
    finally:
        if 'conn' in locals():
            conn.close()
            print("\n✓ 数据库连接已关闭")

if __name__ == "__main__":
    check_mysql_info()
