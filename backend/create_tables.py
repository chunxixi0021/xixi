import pymysql
import os

# 读取SQL文件
sql_file_path = os.path.join(os.path.dirname(__file__), 'create_tables.sql')
with open(sql_file_path, 'r', encoding='utf-8') as f:
    sql_content = f.read()

# 连接MySQL
try:
    print("正在尝试连接MySQL...")
    # 尝试不同的连接参数
    # 使用用户提供的密码
    conn = pymysql.connect(
        host='localhost',
        port=3306,
        user='root',
        password='123456',  # 用户提供的密码
        charset='utf8mb4'
    )
    print(f"MySQL连接成功！")
    print("MySQL连接成功！")
    cursor = conn.cursor()
    
    # 执行SQL语句
    print("正在执行SQL语句...")
    for sql_statement in sql_content.split(';'):
        if sql_statement.strip():  # 跳过空语句
            cursor.execute(sql_statement)
    
    conn.commit()
    print("数据表创建成功！")
    
except Exception as e:
    print(f"创建数据表时出错：{e}")
    import traceback
    traceback.print_exc()  # 打印详细的错误堆栈
    if 'conn' in locals():
        conn.rollback()
finally:
    if 'cursor' in locals():
        cursor.close()
    if 'conn' in locals():
        conn.close()
    print("连接已关闭！")