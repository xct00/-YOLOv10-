"""查看数据库中的所有数据"""
import pymysql
from datetime import datetime

# 数据库连接配置
connection = pymysql.connect(
    host='127.0.0.1',
    user='root',
    password='141200xct',
    database='rice_detect',
    charset='utf8mb4',
    cursorclass=pymysql.cursors.DictCursor  # 使用字典游标
)

try:
    with connection.cursor() as cursor:
        print("\n" + "="*100)
        print("麦穗头部检测系统 - 数据库信息")
        print("="*100)
        
        # 1. 查看所有用户
        print("\n【用户列表】")
        cursor.execute("SELECT id, username, email, phone, created_at FROM users")
        users = cursor.fetchall()
        
        if users:
            print(f"\n共有 {len(users)} 个用户：\n")
            for user in users:
                print(f"ID: {user['id']}")
                print(f"  用户名: {user['username']}")
                print(f"  邮箱: {user['email'] or 'N/A'}")
                print(f"  手机: {user['phone'] or 'N/A'}")
                print(f"  注册时间: {user['created_at']}")
                
                # 查询该用户的检测记录数
                cursor.execute("SELECT COUNT(*) as count FROM detections WHERE user_id = %s", (user['id'],))
                detect_count = cursor.fetchone()['count']
                print(f"  检测记录数: {detect_count}")
                
                # 查询该用户的模型数
                cursor.execute("SELECT COUNT(*) as count FROM model_files WHERE user_id = %s", (user['id'],))
                model_count = cursor.fetchone()['count']
                print(f"  上传模型数: {model_count}")
                print("-" * 80)
        else:
            print("\n❌ 数据库中没有用户")
            print("\n提示：你可以通过以下方式创建用户：")
            print("1. 启动前端和后端服务，在浏览器中注册")
            print("2. 或运行以下 SQL 命令创建测试用户：")
            print("\n   INSERT INTO users (username, nickname, hashed_password, email, phone)")
            print("   VALUES ('admin', 'Admin', '$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/LewY5GyYIr9O8jLEy',")
            print("           'admin@example.com', '13800138000');")
            print("\n   登录信息：用户名 admin，密码 123456")
        
        # 2. 查看检测记录统计
        print("\n【检测记录统计】")
        cursor.execute("""
            SELECT 
                detect_type,
                COUNT(*) as count,
                SUM(count) as total_objects
            FROM detections 
            GROUP BY detect_type
        """)
        stats = cursor.fetchall()
        
        if stats:
            for stat in stats:
                type_name = "图片检测" if stat['detect_type'] == 'photo' else "视频检测"
                print(f"  {type_name}: {stat['count']} 条记录，共检测到 {stat['total_objects'] or 0} 个目标")
        else:
            print("  暂无检测记录")
        
        # 3. 查看最近的检测记录
        print("\n【最近5条检测记录】")
        cursor.execute("""
            SELECT 
                d.id,
                u.username,
                d.detect_type,
                d.count,
                d.created_at
            FROM detections d
            JOIN users u ON d.user_id = u.id
            ORDER BY d.created_at DESC
            LIMIT 5
        """)
        recent = cursor.fetchall()
        
        if recent:
            for record in recent:
                type_name = "图片" if record['detect_type'] == 'photo' else "视频"
                print(f"  [{record['created_at']}] {record['username']} - {type_name}检测 - 检测到 {record['count']} 个目标")
        else:
            print("  暂无检测记录")
        
        # 4. 查看模型文件
        print("\n【模型文件列表】")
        cursor.execute("""
            SELECT 
                m.id,
                u.username,
                m.name,
                m.filename,
                m.file_size,
                m.is_active,
                m.created_at
            FROM model_files m
            JOIN users u ON m.user_id = u.id
            ORDER BY m.created_at DESC
        """)
        models = cursor.fetchall()
        
        if models:
            for model in models:
                status = "✓ 使用中" if model['is_active'] else "  未激活"
                print(f"  {status} | {model['name']} ({model['filename']}) - {model['file_size']:.2f}MB")
                print(f"           上传者: {model['username']} | 上传时间: {model['created_at']}")
        else:
            print("  暂无上传的模型文件")
        
        print("\n" + "="*100 + "\n")
            
except pymysql.Error as e:
    print(f"\n❌ 数据库错误: {e}")
    print("\n请确保：")
    print("1. MySQL 服务正在运行")
    print("2. 数据库 'rice_detect' 已创建（运行 python reset_db.py）")
    print("3. 数据库密码正确（当前使用：141200xct）")
finally:
    connection.close()
