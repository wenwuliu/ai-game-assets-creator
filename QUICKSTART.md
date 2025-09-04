# 快速启动指南

## 项目概述

这是一个基于MVP原则的AI游戏素材生成器项目，目前实现了角色管理和精灵图生成的基础架构。

## 系统要求

- Python 3.8+
- Node.js 16+
- npm 或 yarn

## 快速启动

### 1. 启动后端服务

```bash
# 给启动脚本执行权限
chmod +x start_backend.sh

# 启动后端
./start_backend.sh
```

后端服务将在 `http://localhost:8293` 启动

### 2. 启动前端服务

```bash
# 给启动脚本执行权限
chmod +x start_frontend.sh

# 启动前端
./start_frontend.sh
```

前端服务将在 `http://localhost:8923` 启动

## 功能说明

### 当前实现的功能

1. **角色管理**
   - 创建、编辑、删除角色
   - 设置角色风格和生成参数
   - 角色列表展示

2. **精灵图生成**
   - 选择角色和动作类型
   - 设置帧数参数
   - 生成任务管理
   - 进度跟踪

### MVP阶段的限制

- 使用模拟数据演示流程
- 暂未集成真实的AI服务
- 文件生成使用模拟路径

## 项目结构

```
├── backend/                 # Python后端
│   ├── core/               # 核心配置
│   ├── models/             # 数据模型
│   ├── routers/            # API路由
│   ├── services/           # 业务服务
│   └── main.py            # 主入口
├── frontend/               # React前端
│   ├── src/
│   │   ├── components/     # 组件
│   │   ├── pages/          # 页面
│   │   └── services/       # API服务
│   └── package.json
├── requirements.txt        # Python依赖
├── package.json           # Node.js依赖
└── README.md              # 项目说明
```

## 下一步开发计划

1. **集成AI服务**
   - Stable Diffusion图像生成
   - 视频生成服务
   - 背景去除算法

2. **图像处理优化**
   - 帧提取算法
   - 精灵图合成
   - 批量处理

3. **功能扩展**
   - 音频素材生成
   - 贴图生成
   - 素材库管理

## 开发说明

- 后端使用FastAPI框架，支持异步处理
- 前端使用React + TypeScript + Ant Design
- 数据库使用SQLite，便于快速开发
- 架构设计支持后续功能扩展

## 问题反馈

如有问题或建议，请提交Issue或Pull Request。
