# YOLOv10 稻穗头部检测系统

<div align="center">

![YOLOv10](https://img.shields.io/badge/YOLOv10-Detection-blue)
![Vue3](https://img.shields.io/badge/Vue-3.x-green)
![FastAPI](https://img.shields.io/badge/FastAPI-0.104+-red)
![Python](https://img.shields.io/badge/Python-3.10+-yellow)
![License](https://img.shields.io/badge/License-MIT-orange)

基于深度学习的稻穗头部智能检测系统

[功能特性](#功能特性) • [技术栈](#技术栈) • [快速开始](#快速开始) • [项目结构](#项目结构) • [使用说明](#使用说明)

</div>

---

## 📖 项目简介

本系统是一个基于 YOLOv10 深度学习模型的稻穗头部智能检测系统，能够快速准确地识别和计数图片或视频中的稻穗数量。系统采用前后端分离架构，提供友好的 Web 界面和强大的 API 服务。

### 主要功能

- 🖼️ **图片检测** - 上传图片，实时检测稻穗位置和数量
- 🎥 **视频检测** - 支持视频文件检测，逐帧分析
- 📊 **检测历史** - 保存检测记录，支持历史查询
- 🔐 **用户系统** - 完整的用户注册、登录、权限管理
- 🤖 **模型管理** - 支持多模型切换和管理
- 📈 **数据统计** - 检测结果统计和可视化

---

## ✨ 功能特性

### 核心功能

- ✅ 基于 YOLOv10 的高精度目标检测
- ✅ 支持图片和视频两种检测模式
- ✅ 实时显示检测结果和置信度
- ✅ 自动保存检测结果和原始文件
- ✅ 检测历史记录管理
- ✅ 多用户系统支持

### 技术特性

- ✅ 前后端分离架构
- ✅ RESTful API 设计
- ✅ JWT 身份认证
- ✅ MySQL 数据持久化
- ✅ 响应式 Web 界面
- ✅ 模块化代码结构

---

## 🛠️ 技术栈

### 后端技术

| 技术 | 版本 | 说明 |
|------|------|------|
| Python | 3.10+ | 编程语言 |
| FastAPI | 0.104+ | Web 框架 |
| Ultralytics | Latest | YOLOv10 实现 |
| SQLAlchemy | 2.0+ | ORM 框架 |
| PyMySQL | 1.1+ | MySQL 驱动 |
| OpenCV | Latest | 图像处理 |
| Pillow | 10.1+ | 图像操作 |
| python-jose | 3.3.0 | JWT 认证 |
| passlib | 1.7.4 | 密码加密 |

### 前端技术

| 技术 | 版本 | 说明 |
|------|------|------|
| Vue | 3.x | 前端框架 |
| TypeScript | Latest | 类型系统 |
| Vite | Latest | 构建工具 |
| Element Plus | Latest | UI 组件库 |
| Pinia | Latest | 状态管理 |
| Vue Router | Latest | 路由管理 |
| Axios | Latest | HTTP 客户端 |

### 深度学习

| 技术 | 说明 |
|------|------|
| YOLOv10 | 目标检测模型 |
| PyTorch | 深度学习框架 |
| ONNX | 模型格式转换 |

---

## 🚀 快速开始

### 环境要求

- **Python**: 3.10 或更高版本
- **Node.js**: 20.x 或更高版本
- **MySQL**: 5.7 或更高版本
- **pnpm**: 最新版本
- **Conda**: 推荐使用（可选）

### 安装步骤

#### 1. 克隆项目

```bash
# 解压项目文件到本地目录
cd qianduan
```

#### 2. 后端配置

```bash
# 进入后端目录
cd backend

# 创建虚拟环境（推荐使用 Conda）
conda create -n v10 python=3.10
conda activate v10

# 安装依赖
pip install -r requirements.txt

# 配置环境变量
copy .env.example .env
# 编辑 .env 文件，配置数据库连接信息

# 初始化数据库
python init_db.py

# 复制模型文件到 weights 目录
copy ..\模型文件\best.pt weights\
```

#### 3. 前端配置

```bash
# 进入前端目录
cd frontend_new

# 安装 pnpm（如果未安装）
npm install -g pnpm

# 安装依赖
pnpm install

# 配置环境变量（如需要）
# 编辑 .env 文件
```

#### 4. 启动服务

**后端启动：**
```bash
cd backend
conda activate v10
python run.py
```
后端服务将在 `http://localhost:8000` 启动

**前端启动：**
```bash
cd frontend_new
pnpm dev
```
前端服务将在 `http://localhost:8099` 启动

#### 5. 访问系统

打开浏览器访问：`http://localhost:8099`

默认管理员账号（需要先注册）

---

## 📁 项目结构

```
qianduan/
├── backend/                    # 后端服务
│   ├── app/                    # 应用代码
│   │   ├── api/               # API 路由
│   │   │   ├── auth.py        # 认证接口
│   │   │   ├── user.py        # 用户接口
│   │   │   ├── detect.py      # 检测接口 ⭐
│   │   │   └── model_mgr.py   # 模型管理
│   │   ├── core/              # 核心配置
│   │   │   ├── config.py      # 应用配置
│   │   │   └── security.py    # 安全配置
│   │   ├── db/                # 数据库
│   │   │   └── database.py    # 数据库连接
│   │   ├── models/            # 数据模型
│   │   │   ├── user.py        # 用户模型
│   │   │   └── detection.py   # 检测记录模型
│   │   ├── schemas/           # 数据验证
│   │   ├── services/          # 业务服务
│   │   │   └── yolo_service.py # YOLO 检测服务 ⭐
│   │   └── main.py            # 应用入口
│   ├── uploads/               # 上传文件目录
│   ├── results/               # 检测结果目录
│   ├── weights/               # 模型权重目录
│   ├── requirements.txt       # Python 依赖
│   ├── run.py                 # 启动脚本
│   └── init.sql               # 数据库初始化
│
├── frontend_new/              # 前端应用
│   ├── src/                   # 源代码
│   │   ├── views/            # 页面视图
│   │   │   ├── rice-detect/  # 稻穗检测页面 ⭐
│   │   │   │   ├── detect/   # 实时检测
│   │   │   │   ├── photo/    # 图片检测
│   │   │   │   ├── video/    # 视频检测
│   │   │   │   └── history/  # 检测历史
│   │   │   └── model/        # 模型管理
│   │   ├── router/           # 路由配置
│   │   ├── pinia/            # 状态管理
│   │   ├── components/       # 公共组件
│   │   └── common/           # 工具函数
│   ├── public/               # 静态资源
│   ├── package.json          # 项目配置
│   └── vite.config.mts       # Vite 配置
│
├── 模型文件/                  # YOLOv10 模型
│   ├── best.pt               # 主要模型权重 ⭐
│   ├── best.onnx             # ONNX 格式
│   └── last.pt               # 备用权重
│
├── 启动.txt                   # 启动说明
├── 项目文件清单.md            # 文件清单
├── 打包说明.md                # 打包说明
├── package.ps1               # 打包脚本
├── 一键打包.bat              # 一键打包
└── README.md                 # 本文件
```

---

## 📚 使用说明

### 1. 用户注册和登录

1. 访问系统首页
2. 点击"注册"创建新账号
3. 使用账号密码登录系统

### 2. 图片检测

1. 进入"图片检测"页面
2. 点击上传按钮，选择稻穗图片
3. 系统自动进行检测
4. 查看检测结果：
   - 检测框标注
   - 稻穗数量统计
   - 平均置信度
5. 可下载检测结果图片

### 3. 视频检测

1. 进入"视频检测"页面
2. 上传稻穗视频文件
3. 系统逐帧检测
4. 查看检测结果视频

### 4. 检测历史

1. 进入"检测历史"页面
2. 查看所有历史检测记录
3. 支持筛选和搜索
4. 可重新查看检测结果

### 5. 模型管理

1. 进入"模型管理"页面
2. 上传新的 YOLOv10 模型
3. 切换使用不同的模型
4. 查看模型信息

---

## 🔧 配置说明

### 后端配置 (.env)

```env
# 数据库配置
DATABASE_URL=mysql+pymysql://用户名:密码@localhost:3306/rice_detection

# JWT 配置
SECRET_KEY=your-secret-key-here
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30

# 文件路径配置
UPLOAD_DIR=uploads
RESULT_DIR=results
WEIGHTS_DIR=weights

# 模型配置
DEFAULT_MODEL=best.pt
CONFIDENCE_THRESHOLD=0.25
IOU_THRESHOLD=0.45

# 服务器配置
HOST=0.0.0.0
PORT=8000
DEBUG=True
```

### 前端配置 (.env)

```env
# API 地址
VITE_API_BASE_URL=http://localhost:8000

# 其他配置...
```

---

## 📊 API 文档

### 认证接口

- `POST /api/auth/register` - 用户注册
- `POST /api/auth/login` - 用户登录
- `POST /api/auth/refresh` - 刷新 Token

### 检测接口

- `POST /api/detect/image` - 图片检测
- `POST /api/detect/video` - 视频检测
- `GET /api/detect/history` - 获取检测历史
- `GET /api/detect/result/{id}` - 获取检测结果

### 用户接口

- `GET /api/user/profile` - 获取用户信息
- `PUT /api/user/profile` - 更新用户信息

### 模型接口

- `GET /api/model/list` - 获取模型列表
- `POST /api/model/upload` - 上传模型
- `PUT /api/model/switch` - 切换模型

详细 API 文档访问：`http://localhost:8000/docs`

---

## 🐛 常见问题

### Q1: 后端启动失败，提示数据库连接错误

**A:** 检查以下几点：
1. MySQL 服务是否启动
2. `.env` 文件中的数据库配置是否正确
3. 数据库是否已创建（运行 `init_db.py`）

### Q2: 前端无法连接后端

**A:** 检查：
1. 后端服务是否正常启动
2. 前端 `.env` 文件中的 API 地址是否正确
3. 防火墙是否阻止了端口访问

### Q3: 检测速度很慢

**A:** 可能的原因：
1. 未使用 GPU 加速（安装 CUDA 版本的 PyTorch）
2. 图片/视频分辨率过高
3. 模型配置的置信度阈值过低

### Q4: 模型文件找不到

**A:** 确保：
1. 模型文件已复制到 `backend/weights/` 目录
2. `.env` 中的 `DEFAULT_MODEL` 配置正确
3. 模型文件名称匹配

---

## 📦 打包部署

### 开发环境打包

使用提供的自动打包工具：

**方法一：双击运行**
```
双击 "一键打包.bat" 文件
```

**方法二：命令行运行**
```bash
powershell -ExecutionPolicy Bypass -File package.ps1
```

### 生产环境部署

详见 `打包说明.md` 文件

---

## 🤝 贡献指南

欢迎贡献代码、报告问题或提出建议！

1. Fork 本项目
2. 创建特性分支 (`git checkout -b feature/AmazingFeature`)
3. 提交更改 (`git commit -m 'Add some AmazingFeature'`)
4. 推送到分支 (`git push origin feature/AmazingFeature`)
5. 开启 Pull Request

---

## 📄 开源协议

本项目采用 MIT 协议开源 - 详见 [LICENSE](LICENSE) 文件

---

## 📞 联系方式

如有问题或建议，请通过以下方式联系：

- 📧 Email: your-email@example.com
- 🐛 Issues: [GitHub Issues](https://github.com/your-repo/issues)

---

## 🙏 致谢

- [YOLOv10](https://github.com/THU-MIG/yolov10) - 目标检测模型
- [FastAPI](https://fastapi.tiangolo.com/) - 后端框架
- [Vue3](https://vuejs.org/) - 前端框架
- [Element Plus](https://element-plus.org/) - UI 组件库
- [Teek Design](https://github.com/Kele-Bingtang/teek-design-vue3) - 前端模板

---

<div align="center">

**⭐ 如果这个项目对你有帮助，请给一个 Star！⭐**

Made with ❤️ by Your Team

</div>
