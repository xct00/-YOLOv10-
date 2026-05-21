"""查看数据库中的所有用户"""
import pymysql

# 数据库连接配置
connection = pymysql.connect(
    host='127.0.0.1',
    user='root',
    password='141200xct',
    database='rice_detect',
    charset='utf8mb4'
)

try:
    with connection.cursor() as cursor:
        # 查询所有用户
        sql = "SELECT id, username, email, phone, created_at FROM users"
        cursor.execute(sql)
        users = cursor.fetchall()
        
        if users:
            print(f"\n找到 {len(users)} 个用户：\n")
            print(f"{'ID':<5} {'用户名':<20} {'邮箱':<30} {'手机号':<15} {'创建时间'}")
            print("-" * 100)
            for user in users:
                user_id, username, email, phone, created_at = user
                print(f"{user_id:<5} {username:<20} {email or 'N/A':<30} {phone or 'N/A':<15} {created_at}")
        else:
            print("\n数据库中没有用户")
            
finally:
    connection.close()
