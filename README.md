# OODaiPChatRoomV5 - 智能聊天室项目

## 1. 项目简介

本项目是一个基于 Flask 和 WebSocket 的实时智能聊天室应用。它不仅支持基本的多人实时通讯，还集成了多个智能助手功能，通过 `@指令` 的方式为用户提供多样化的服务，如 AI 对话、音乐播放、天气查询和新闻资讯等。

### 1.1 核心功能
- **实时通讯**: 基于 SocketIO 的低延迟多人聊天。
- **智能指令**:
    - `@成小理 [问题]`: 调用 SiliconFlow (DeepSeek/Qwen) 大模型进行智能问答。
    - `@音乐`: 随机推荐并播放音乐（支持试听卡片）。
    - `@天气 [城市]`: 查询指定城市的实时天气信息，展示精美天气卡片。
    - `@新闻`: 获取今日热点新闻，以卡片形式展示最新资讯。
    - `@电影` / `@小视频`: （待开发）预留接口。
- **用户系统**: 简单的昵称 + 密码登录机制（默认密码：`123456`）。
- **响应式 UI**: 使用 Tailwind CSS 构建，适配桌面和移动端，支持卡片式消息展示。

---

## 2. 技术栈

- **后端**: Python (Flask), Flask-SocketIO
- **前端**: HTML5, Tailwind CSS (CDN), jQuery
- **AI 模型**: OpenAI SDK (对接 SiliconFlow API)
- **第三方 API**:
    - 音乐/天气: `https://v2.xxapi.cn/`
    - 新闻: `https://api.yujn.cn/`
    - 备用天气: `wttr.in`

---

## 3. 环境配置与启动

### 3.1 前置要求
- Python 3.8+
- pip 包管理器

### 3.2 安装依赖
在项目根目录下运行以下命令安装所需 Python 库：
```bash
pip install flask flask-socketio requests openai eventlet
```
*(注：建议在虚拟环境中运行)*

### 3.3 配置文件 (`config.json`)
用于配置服务器列表（登录页下拉选项）：
```json
{
  "servers": [
    {"name": "Local Server", "url": "http://127.0.0.1:5000"},
    {"name": "Remote Server", "url": "http://your-remote-url.com"}
  ]
}
```

### 3.4 启动项目
在终端中运行：
```bash
python app.py
```
启动成功后，控制台将显示：
```
* Running on http://127.0.0.1:5000
```

### 3.5 访问地址
- **本机**: [http://127.0.0.1:5000](http://127.0.0.1:5000)
- **局域网**: `http://<本机局域网IP>:5000` (例如 `192.168.x.x:5000`)

---

## 4. 开发指南

### 4.1 项目结构
```
OODaiPChatRoomV5/
├── app.py              # 后端主程序 (Flask App, SocketIO 事件, API 路由)
├── config.json         # 服务器配置文件
├── templates/
│   ├── login.html      # 登录页面
│   └── chat.html       # 聊天室主页面 (包含前端逻辑和样式)
└── requirements.txt    # (建议创建) 项目依赖列表
```

### 4.2 关键代码说明

#### 后端 (`app.py`)
- **SocketIO 事件**:
    - `connect`/`disconnect`: 处理用户连接状态。
    - `join`/`leave`: 管理房间进出。
    - `send_message`: 核心消息处理逻辑。在此函数中解析 `@` 指令并分发给不同的处理逻辑（AI、音乐、天气等）。
- **API 调用**:
    - 使用 `requests` 库请求第三方接口。
    - 实现了重试机制（如音乐 API）和降级方案（如天气 API Key 失效时切换源）。

#### 前端 (`chat.html`)
- **样式**: 采用 Tailwind CSS 行内样式，便于快速迭代。
- **逻辑**:
    - `socket.on('receive_message')`: 接收后端消息，根据 `data.type` (`text`, `music_card`, `weather_card`, `news_card`) 渲染不同的 HTML 模板。
    - **快捷指令**: 聊天框上方的按钮通过 `insertText()` 函数快速插入 `@指令`。

### 4.3 后续开发建议
1.  **新增指令**:
    - 在 `app.py` 的 `handle_message` 函数中添加新的 `elif mention == '@新功能':` 分支。
    - 在 `templates/chat.html` 中添加对应的渲染逻辑（如 `else if (data.type === 'new_card')`）。
2.  **AI 模型优化**:
    - 修改 `app.py` 中的 `client = OpenAI(...)` 配置以更换模型或 API 提供商。
3.  **持久化存储**:
    - 当前聊天记录未持久化。可引入 SQLite 或 Redis 存储历史消息，并完善 `/api/history` 接口。
4.  **用户鉴权**:
    - 当前仅为简单的会话存储，生产环境建议接入数据库验证用户信息。

---

## 5. 常见问题 (FAQ)

- **Q: 音乐无法播放？**
    - A: 第三方音乐 API 有时会返回无效链接。后端已加入重试逻辑，但仍可能出现暂无资源的情况。
- **Q: 局域网无法访问？**
    - A: 请检查 Windows 防火墙是否允许 Python 进程通过 5000 端口，或尝试关闭防火墙测试。
- **Q: AI 回复慢？**
    - A: 取决于 SiliconFlow API 的响应速度和流式输出的处理。

---

## 6. 维护者信息
- **当前版本**: V5
- **最后更新**: 2025-12-03
