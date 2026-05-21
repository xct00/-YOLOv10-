import pymysql

conn = pymysql.connect(host='localhost', user='root', password='141200xct', charset='utf8mb4')
cursor = conn.cursor()

cursor.execute('CREATE DATABASE IF NOT EXISTS rice_detection CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci')
conn.select_db('rice_detection')

cursor.execute('''
CREATE TABLE IF NOT EXISTS users (
    id INT AUTO_INCREMENT PRIMARY KEY,
    username VARCHAR(50) NOT NULL UNIQUE COMMENT '账户名',
    nickname VARCHAR(50) NOT NULL COMMENT '昵称',
    hashed_password VARCHAR(255) NOT NULL,
    avatar VARCHAR(500) DEFAULT '' COMMENT '头像URL',
    email VARCHAR(100) DEFAULT '' COMMENT '邮箱',
    phone VARCHAR(20) DEFAULT '' COMMENT '手机号',
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4
''')

cursor.execute('''
CREATE TABLE IF NOT EXISTS detections (
    id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT NOT NULL,
    image_url VARCHAR(500) NOT NULL,
    result_image_url VARCHAR(500) NOT NULL,
    count INT DEFAULT 0,
    confidence_avg FLOAT DEFAULT 0.0,
    boxes JSON,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4
''')

conn.commit()
conn.close()
print('数据库初始化成功')
