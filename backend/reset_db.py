import pymysql

conn = pymysql.connect(host='localhost', user='root', password='141200xct', charset='utf8mb4')
cursor = conn.cursor()

cursor.execute('CREATE DATABASE IF NOT EXISTS rice_detect CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci')
conn.select_db('rice_detect')

# 删除旧表（按依赖顺序）
cursor.execute('DROP TABLE IF EXISTS detections')
cursor.execute('DROP TABLE IF EXISTS model_files')
cursor.execute('DROP TABLE IF EXISTS users')

# 创建新表
cursor.execute('''
CREATE TABLE users (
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
CREATE TABLE detections (
    id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT NOT NULL,
    detect_type VARCHAR(10) DEFAULT 'photo' COMMENT '检测类型: photo/video',
    image_url VARCHAR(500) NOT NULL COMMENT '原始文件路径',
    result_image_url VARCHAR(500) NOT NULL COMMENT '结果文件路径',
    count INT DEFAULT 0 COMMENT '检测到的穗头数量',
    confidence_avg FLOAT DEFAULT 0.0 COMMENT '平均置信度',
    boxes JSON COMMENT '检测框数据',
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4
''')

cursor.execute('''
CREATE TABLE model_files (
    id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT NOT NULL,
    name VARCHAR(100) NOT NULL COMMENT '模型名称',
    filename VARCHAR(255) NOT NULL COMMENT '文件名',
    file_size FLOAT DEFAULT 0.0 COMMENT '文件大小(MB)',
    is_active BOOLEAN DEFAULT FALSE COMMENT '是否为当前使用模型',
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4
''')

conn.commit()
conn.close()
print('数据库重置成功')
