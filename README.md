<p align="center">
  <a href="#简体中文">简体中文</a> &nbsp;|&nbsp;
  <a href="#繁體中文">繁體中文</a> &nbsp;|&nbsp;
  <a href="#english">English</a>
</p>

---

## 简体中文 {#简体中文}

<p align="center">
  <strong>AgentBridge-CLI</strong><br/>
  为 AI Agent 一键安装互联网访问能力
</p>

<p align="center">
  <a href="https://github.com/gitstq/AgentBridge-CLI"><img src="https://img.shields.io/badge/version-1.0.0-blue" alt="Version"/></a>
  <a href="https://github.com/gitstq/AgentBridge-CLI/blob/main/LICENSE"><img src="https://img.shields.io/badge/license-MIT-green" alt="License"/></a>
  <a href="https://www.python.org/downloads/"><img src="https://img.shields.io/badge/Python-3.9%2B-yellow" alt="Python"/></a>
  <a href="https://github.com/gitstq/AgentBridge-CLI"><img src="https://img.shields.io/badge/dependencies-zero-red" alt="Zero Dependencies"/></a>
</p>

---

### 🎉 项目介绍

**AgentBridge-CLI** 是一款专为 AI Agent 打造的命令行工具，旨在为 Agent 一键接入互联网信息获取能力。无需复杂配置，无需外部依赖，安装即用。

在 AI Agent 日益普及的今天，**信息获取能力**是 Agent 感知真实世界的关键桥梁。AgentBridge-CLI 正是为此而生——它让 Agent 能够跨越平台边界，从 GitHub 到知乎、从 Reddit 到小红书，**一站式触达全球与中国主流信息平台**。

> **一句话理解**：AgentBridge-CLI = AI Agent 的「互联网触角」，让 Agent 真正「看见」互联网。

#### 🌍 支持平台

| 分类 | 平台 |
|------|------|
| 🌐 国际平台 | GitHub、Twitter/X、Reddit、YouTube、Hacker News |
| 🇨🇳 中国平台 | B站（Bilibili）、知乎、微博、小红书 |
| 📡 通用协议 | RSS/Atom、通用网页 |

---

### ✨ 核心特性

- **🔌 零依赖架构** — 纯 Python 标准库实现，`pip install` 即可运行，无需安装任何第三方包
- **🌐 11 大平台渠道** — 覆盖国际与中国主流信息平台，一次接入，全球触达
- **🇨🇳 深度中国平台适配** — B站、知乎、微博、小红书均有专属优化，非简单翻译包装
- **🧩 可插拔渠道架构** — 按需启用/禁用渠道，保持轻量，不被不需要的功能拖累
- **🔍 内置环境诊断引擎** — `doctor` 命令一键检测网络环境、依赖状态、渠道可用性
- **📋 多格式输出** — 支持 Markdown、JSON、纯文本三种输出格式，适配不同下游消费场景
- **💻 跨平台兼容** — Windows、macOS、Linux 全平台支持，CI/CD 友好
- **⚙️ 持久化配置管理** — 渠道偏好、输出格式、请求参数等配置自动持久化
- **🧹 内容清洗与结构化** — 内置 HTML 清洗、去噪、结构化处理管线，输出干净可用的数据

---

### 🚀 快速开始

#### 📦 安装

**方式一：直接从 GitHub 安装（推荐）**

```bash
pip install git+https://github.com/gitstq/AgentBridge-CLI.git
```

> 💡 **提示**：如果你在中国大陆地区，可使用镜像加速：
> ```bash
> pip install git+https://ghproxy.com/https://github.com/gitstq/AgentBridge-CLI.git
> ```

**方式二：克隆仓库后本地安装**

```bash
git clone https://github.com/gitstq/AgentBridge-CLI.git
cd AgentBridge-CLI
pip install -e .
```

#### 🎯 五分钟上手

```bash
# 1. 启用你需要的渠道
agentbridge enable github
agentbridge enable hackernews

# 2. 跨渠道搜索——同时从多个平台获取信息
agentbridge search "Python CLI tools" -c github,hackernews -l 5

# 3. 从中国平台获取热门内容
agentbridge fetch bilibili hot --type popular -l 10

# 4. 检查环境是否就绪
agentbridge doctor

# 5. 查看所有可用渠道
agentbridge channels --all
```

> 🎉 恭喜！你已经掌握了 AgentBridge-CLI 的核心用法。

---

### 📖 详细使用指南

#### 🔍 跨渠道搜索

```bash
# 基本搜索——在已启用渠道中搜索
agentbridge search "大语言模型"

# 指定渠道和数量
agentbridge search "Rust programming" -c github,reddit -l 10

# 指定输出格式
agentbridge search "AI news" -c hackernews,twitter -f json -l 5
```

| 参数 | 说明 | 示例 |
|------|------|------|
| `<query>` | 搜索关键词 | `"Python CLI tools"` |
| `-c, --channels` | 指定渠道（逗号分隔） | `github,hackernews` |
| `-f, --format` | 输出格式：`markdown`/`json`/`text` | `json` |
| `-l, --limit` | 返回结果数量上限 | `10` |

#### 📡 单渠道获取

```bash
# GitHub 搜索
agentbridge fetch github "cli framework" -l 5

# Hacker News 热榜
agentbridge fetch hackernews top -l 15

# Reddit 板块
agentbridge fetch reddit programming -l 10

# B站热门视频
agentbridge fetch bilibili hot --type popular -l 10

# RSS 订阅源
agentbridge fetch rss https://hnrss.org/frontpage -l 10

# 知乎热榜
agentbridge fetch zhihu hot -l 10

# 微博热搜
agentbridge fetch weibo hot -l 10

# 小红书发现
agentbridge fetch xiaohongshu explore -l 10
```

| 参数 | 说明 | 示例 |
|------|------|------|
| `<channel>` | 渠道名称 | `github`、`bilibili`、`reddit` |
| `<query>` | 搜索词或内容类型 | `"cli framework"`、`hot`、`top` |
| `-t, --type` | 内容类型（部分渠道支持） | `popular`、`latest`、`top` |
| `-f, --format` | 输出格式 | `markdown` |
| `-l, --limit` | 结果数量上限 | `10` |

#### 📋 渠道管理

```bash
# 查看所有渠道
agentbridge channels --all

# 按分类查看
agentbridge channels --category international
agentbridge channels --category china
agentbridge channels --category general

# 启用渠道
agentbridge enable github
agentbridge enable bilibili

# 禁用渠道
agentbridge disable twitter
```

#### 🏥 环境诊断

```bash
# 一键诊断——检测网络、依赖、渠道状态
agentbridge doctor
```

`doctor` 命令会自动检测以下项目：
- **网络连通性** — 各平台 API 的可达性
- **Python 版本** — 确认 >= 3.9
- **渠道状态** — 已启用渠道的可用性
- **配置完整性** — 检查配置文件是否正常

#### ⚙️ 配置管理

```bash
# 获取配置项
agentbridge config get format

# 设置配置项
agentbridge config set format json

# 重置为默认值
agentbridge config reset

# 查看配置文件路径
agentbridge config path
```

#### 💚 健康检查

```bash
# 检查所有已启用渠道的健康状态
agentbridge health

# 检查指定渠道
agentbridge health github
agentbridge health bilibili
```

#### ℹ️ 引擎信息

```bash
# 查看引擎版本与渠道注册信息
agentbridge info
```

---

### 💡 设计思路与迭代规划

#### 🎨 设计哲学

AgentBridge-CLI 的设计遵循以下核心原则：

1. **零依赖至上** — 全部基于 Python 标准库（`urllib`、`json`、`html.parser` 等），杜绝第三方依赖带来的安全风险与版本冲突。部署即飞，无需操心环境问题。

2. **可插拔架构** — 每个平台渠道都是独立的模块，继承自统一的 `BaseChannel` 基类。启用/禁用如同插拔 USB 设备一样简单，按需加载，绝不拖累性能。

3. **中国平台一等公民** — B站、知乎、微博、小红书不是「国际化产品的附属品」，而是与 GitHub、Reddit 平起平坐的一等公民渠道，拥有专属的内容解析与适配逻辑。

4. **Agent 友好** — 结构化的 JSON 输出、干净的内容清洗管线、标准化的数据格式，一切为了让 AI Agent 能直接消费数据，无需二次加工。

5. **渐进式复杂度** — 新手用 `agentbridge search` 一条命令就能获取信息；高级用户可以精细控制渠道、格式、类型等参数。入门门槛极低，上限极高。

#### 🗺️ 迭代规划

| 阶段 | 内容 | 状态 |
|------|------|------|
| **v1.0** | 核心 11 渠道、CLI 命令体系、doctor 诊断 | ✅ 已完成 |
| **v1.1** | 代理/VPN 支持、请求重试与超时优化 | 🔄 规划中 |
| **v1.2** | 异步并发获取、渠道优先级排序 | 📋 计划中 |
| **v2.0** | MCP（Model Context Protocol）服务端模式、插件市场 | 🔮 远期愿景 |

---

### 📦 打包与部署指南

#### 📋 前置要求

- **Python 3.9+**（已安装并配置到 `PATH`）
- **pip**（Python 包管理器）
- **Git**（如从源码安装）

#### 🔧 从源码构建

```bash
# 克隆仓库
git clone https://github.com/gitstq/AgentBridge-CLI.git
cd AgentBridge-CLI

# 以开发模式安装（修改源码后即时生效）
pip install -e .

# 或以正式模式安装
pip install .
```

#### 🐍 虚拟环境（推荐）

```bash
# 创建虚拟环境
python -m venv ab-env

# 激活虚拟环境
# Linux / macOS
source ab-env/bin/activate
# Windows
ab-env\Scripts\activate

# 安装
pip install git+https://github.com/gitstq/AgentBridge-CLI.git
```

#### 🐳 Docker 部署

```dockerfile
FROM python:3.9-slim
RUN pip install git+https://github.com/gitstq/AgentBridge-CLI.git
ENTRYPOINT ["agentbridge"]
```

```bash
docker build -t agentbridge .
docker run agentbridge search "AI tools" -c github -l 5
```

#### 🔄 CI/CD 集成

AgentBridge-CLI 零外部依赖的特性使其非常适合在 CI/CD 流水线中使用：

```yaml
# GitHub Actions 示例
- name: Install AgentBridge-CLI
  run: pip install git+https://github.com/gitstq/AgentBridge-CLI.git

- name: Fetch latest info
  run: agentbridge fetch hackernews top -l 5 -f json
```

---

### 🤝 贡献指南

我们欢迎并感谢每一位贡献者！无论是修复 Bug、新增渠道、优化文档，还是提出改进建议，都是对项目的宝贵贡献。

#### 🛠️ 参与方式

1. **Fork** 本仓库到你的 GitHub 账号
2. **Clone** 你的 Fork 到本地开发环境
3. **Branch** — 基于最新 `main` 分支创建特性分支：`git checkout -b feature/your-feature`
4. **Code** — 编写代码，确保遵循项目风格
5. **Test** — 运行测试：`python -m pytest tests/`
6. **Commit** — 提交变更，撰写清晰的 Commit Message
7. **Push** — 推送到你的 Fork：`git push origin feature/your-feature`
8. **PR** — 创建 Pull Request，描述变更内容与动机

#### 📐 代码规范

- 遵循 **PEP 8** 编码规范
- 新渠道必须继承 `BaseChannel` 基类
- 所有公开方法需包含 **docstring** 文档
- 提交前运行 `python -m pytest tests/` 确保测试通过

#### 🐛 问题反馈

如遇到 Bug 或有功能建议，请在 [GitHub Issues](https://github.com/gitstq/AgentBridge-CLI/issues) 提交，并附上：

- 操作系统与 Python 版本
- 复现步骤
- 期望行为与实际行为
- 相关日志输出（如有）

---

### 📄 开源协议

本项目基于 **[MIT License](https://github.com/gitstq/AgentBridge-CLI/blob/main/LICENSE)** 开源。

```
MIT License

Copyright (c) 2024 AgentBridge-CLI Contributors

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
```

---

<p align="center">
  <strong>⬆️ 返回顶部</strong> &nbsp;|&nbsp;
  <a href="#简体中文">简体中文</a> &nbsp;|&nbsp;
  <a href="#繁體中文">繁體中文</a> &nbsp;|&nbsp;
  <a href="#english">English</a>
</p>

---
---

## 繁體中文 {#繁體中文}

<p align="center">
  <strong>AgentBridge-CLI</strong><br/>
  為 AI Agent 一鍵安裝網際網路存取能力
</p>

<p align="center">
  <a href="https://github.com/gitstq/AgentBridge-CLI"><img src="https://img.shields.io/badge/version-1.0.0-blue" alt="Version"/></a>
  <a href="https://github.com/gitstq/AgentBridge-CLI/blob/main/LICENSE"><img src="https://img.shields.io/badge/license-MIT-green" alt="License"/></a>
  <a href="https://www.python.org/downloads/"><img src="https://img.shields.io/badge/Python-3.9%2B-yellow" alt="Python"/></a>
  <a href="https://github.com/gitstq/AgentBridge-CLI"><img src="https://img.shields.io/badge/dependencies-zero-red" alt="Zero Dependencies"/></a>
</p>

---

### 🎉 專案介紹

**AgentBridge-CLI** 是一款專為 AI Agent 打造的命令列工具，旨在為 Agent 一鍵接入網際網路資訊取得能力。無需繁瑣配置，無需外部依賴，安裝即用。

在 AI Agent 日益普及的今天，**資訊取得能力**是 Agent 感知真實世界的關鍵橋樑。AgentBridge-CLI 正是為此而生——它讓 Agent 能夠跨越平台邊界，從 GitHub 到知乎、從 Reddit 到小紅書，**一站觸達全球與中國主流資訊平台**。

> **一句話理解**：AgentBridge-CLI = AI Agent 的「網際網路觸角」，讓 Agent 真正「看見」網際網路。

#### 🌍 支援平台

| 分類 | 平台 |
|------|------|
| 🌐 國際平台 | GitHub、Twitter/X、Reddit、YouTube、Hacker News |
| 🇨🇳 中國平台 | B站（Bilibili）、知乎、微博、小紅書 |
| 📡 通用協定 | RSS/Atom、通用網頁 |

---

### ✨ 核心特性

- **🔌 零依賴架構** — 純 Python 標準函式庫實現，`pip install` 即可運行，無需安裝任何第三方套件
- **🌐 11 大平台渠道** — 涵蓋國際與中國主流資訊平台，一次接入，全球觸達
- **🇨🇳 深度中國平台適配** — B站、知乎、微博、小紅書均有專屬最佳化，非簡單翻譯包裝
- **🧩 可插拔渠道架構** — 按需啟用/停用渠道，保持輕量，不被不需要的功能拖累
- **🔍 內建環境診斷引擎** — `doctor` 指令一鍵檢測網路環境、依賴狀態、渠道可用性
- **📋 多格式輸出** — 支援 Markdown、JSON、純文字三種輸出格式，適配不同下游消費場景
- **💻 跨平台相容** — Windows、macOS、Linux 全平台支援，CI/CD 友善
- **⚙️ 持久化配置管理** — 渠道偏好、輸出格式、請求參數等配置自動持久化
- **🧹 內容清洗與結構化** — 內建 HTML 清洗、去噪、結構化處理管線，輸出乾淨可用的資料

---

### 🚀 快速開始

#### 📦 安裝

**方式一：直接從 GitHub 安裝（推薦）**

```bash
pip install git+https://github.com/gitstq/AgentBridge-CLI.git
```

> 💡 **提示**：若您在中國大陸地區，可使用鏡像加速：
> ```bash
> pip install git+https://ghproxy.com/https://github.com/gitstq/AgentBridge-CLI.git
> ```

**方式二：複製倉庫後本機安裝**

```bash
git clone https://github.com/gitstq/AgentBridge-CLI.git
cd AgentBridge-CLI
pip install -e .
```

#### 🎯 五分鐘上手

```bash
# 1. 啟用你需要的渠道
agentbridge enable github
agentbridge enable hackernews

# 2. 跨渠道搜尋——同時從多個平台取得資訊
agentbridge search "Python CLI tools" -c github,hackernews -l 5

# 3. 從中國平台取得熱門內容
agentbridge fetch bilibili hot --type popular -l 10

# 4. 檢查環境是否就緒
agentbridge doctor

# 5. 查看所有可用渠道
agentbridge channels --all
```

> 🎉 恭喜！你已經掌握了 AgentBridge-CLI 的核心用法。

---

### 📖 詳細使用指南

#### 🔍 跨渠道搜尋

```bash
# 基本搜尋——在已啟用渠道中搜尋
agentbridge search "大語言模型"

# 指定渠道與數量
agentbridge search "Rust programming" -c github,reddit -l 10

# 指定輸出格式
agentbridge search "AI news" -c hackernews,twitter -f json -l 5
```

| 參數 | 說明 | 範例 |
|------|------|------|
| `<query>` | 搜尋關鍵字 | `"Python CLI tools"` |
| `-c, --channels` | 指定渠道（逗號分隔） | `github,hackernews` |
| `-f, --format` | 輸出格式：`markdown`/`json`/`text` | `json` |
| `-l, --limit` | 回傳結果數量上限 | `10` |

#### 📡 單渠道取得

```bash
# GitHub 搜尋
agentbridge fetch github "cli framework" -l 5

# Hacker News 熱榜
agentbridge fetch hackernews top -l 15

# Reddit 板塊
agentbridge fetch reddit programming -l 10

# B站熱門影片
agentbridge fetch bilibili hot --type popular -l 10

# RSS 訂閱源
agentbridge fetch rss https://hnrss.org/frontpage -l 10

# 知乎熱榜
agentbridge fetch zhihu hot -l 10

# 微博熱搜
agentbridge fetch weibo hot -l 10

# 小紅書探索
agentbridge fetch xiaohongshu explore -l 10
```

| 參數 | 說明 | 範例 |
|------|------|------|
| `<channel>` | 渠道名稱 | `github`、`bilibili`、`reddit` |
| `<query>` | 搜尋詞或內容類型 | `"cli framework"`、`hot`、`top` |
| `-t, --type` | 內容類型（部分渠道支援） | `popular`、`latest`、`top` |
| `-f, --format` | 輸出格式 | `markdown` |
| `-l, --limit` | 結果數量上限 | `10` |

#### 📋 渠道管理

```bash
# 查看所有渠道
agentbridge channels --all

# 依分類查看
agentbridge channels --category international
agentbridge channels --category china
agentbridge channels --category general

# 啟用渠道
agentbridge enable github
agentbridge enable bilibili

# 停用渠道
agentbridge disable twitter
```

#### 🏥 環境診斷

```bash
# 一鍵診斷——檢測網路、依賴、渠道狀態
agentbridge doctor
```

`doctor` 指令會自動檢測以下項目：
- **網路連通性** — 各平台 API 的可達性
- **Python 版本** — 確認 >= 3.9
- **渠道狀態** — 已啟用渠道的可用性
- **配置完整性** — 檢查配置檔案是否正常

#### ⚙️ 配置管理

```bash
# 取得配置項
agentbridge config get format

# 設定配置項
agentbridge config set format json

# 重設為預設值
agentbridge config reset

# 查看配置檔案路徑
agentbridge config path
```

#### 💚 健康檢查

```bash
# 檢查所有已啟用渠道的健康狀態
agentbridge health

# 檢查指定渠道
agentbridge health github
agentbridge health bilibili
```

#### ℹ️ 引擎資訊

```bash
# 查看引擎版本與渠道註冊資訊
agentbridge info
```

---

### 💡 設計思路與迭代規劃

#### 🎨 設計哲學

AgentBridge-CLI 的設計遵循以下核心原則：

1. **零依賴至上** — 全部基於 Python 標準函式庫（`urllib`、`json`、`html.parser` 等），杜絕第三方依賴帶來的安全風險與版本衝突。部署即飛，無需操心環境問題。

2. **可插拔架構** — 每個平台渠道都是獨立的模組，繼承自統一的 `BaseChannel` 基類。啟用/停用如同插拔 USB 裝置一樣簡單，按需載入，絕不拖累效能。

3. **中國平台一等公民** — B站、知乎、微博、小紅書不是「國際化產品的附屬品」，而是與 GitHub、Reddit 平起平坐的一等公民渠道，擁有專屬的內容解析與適配邏輯。

4. **Agent 友善** — 結構化的 JSON 輸出、乾淨的內容清洗管線、標準化的資料格式，一切為了讓 AI Agent 能直接消費資料，無需二次加工。

5. **漸進式複雜度** — 新手用 `agentbridge search` 一條指令就能取得資訊；進階使用者可以精細控制渠道、格式、類型等參數。入門門檻極低，上限極高。

#### 🗺️ 迭代規劃

| 階段 | 內容 | 狀態 |
|------|------|------|
| **v1.0** | 核心 11 渠道、CLI 指令體系、doctor 診斷 | ✅ 已完成 |
| **v1.1** | 代理/VPN 支援、請求重試與逾時最佳化 | 🔄 規劃中 |
| **v1.2** | 非同步並行取得、渠道優先級排序 | 📋 計劃中 |
| **v2.0** | MCP（Model Context Protocol）伺服器模式、外掛市場 | 🔮 遠期願景 |

---

### 📦 打包與部署指南

#### 📋 前置要求

- **Python 3.9+**（已安裝並配置到 `PATH`）
- **pip**（Python 套件管理器）
- **Git**（如從原始碼安裝）

#### 🔧 從原始碼建構

```bash
# 複製倉庫
git clone https://github.com/gitstq/AgentBridge-CLI.git
cd AgentBridge-CLI

# 以開發模式安裝（修改原始碼後即時生效）
pip install -e .

# 或以正式模式安裝
pip install .
```

#### 🐍 虛擬環境（推薦）

```bash
# 建立虛擬環境
python -m venv ab-env

# 啟動虛擬環境
# Linux / macOS
source ab-env/bin/activate
# Windows
ab-env\Scripts\activate

# 安裝
pip install git+https://github.com/gitstq/AgentBridge-CLI.git
```

#### 🐳 Docker 部署

```dockerfile
FROM python:3.9-slim
RUN pip install git+https://github.com/gitstq/AgentBridge-CLI.git
ENTRYPOINT ["agentbridge"]
```

```bash
docker build -t agentbridge .
docker run agentbridge search "AI tools" -c github -l 5
```

#### 🔄 CI/CD 整合

AgentBridge-CLI 零外部依賴的特性使其非常適合在 CI/CD 管線中使用：

```yaml
# GitHub Actions 範例
- name: Install AgentBridge-CLI
  run: pip install git+https://github.com/gitstq/AgentBridge-CLI.git

- name: Fetch latest info
  run: agentbridge fetch hackernews top -l 5 -f json
```

---

### 🤝 貢獻指南

我們歡迎並感謝每一位貢獻者！無論是修復 Bug、新增渠道、最佳化文件，還是提出改進建議，都是對專案的寶貴貢獻。

#### 🛠️ 參與方式

1. **Fork** 本倉庫到你的 GitHub 帳號
2. **Clone** 你的 Fork 到本機開發環境
3. **Branch** — 基於最新 `main` 分支建立特性分支：`git checkout -b feature/your-feature`
4. **Code** — 編寫程式碼，確保遵循專案風格
5. **Test** — 執行測試：`python -m pytest tests/`
6. **Commit** — 提交變更，撰寫清晰的 Commit Message
7. **Push** — 推送到你的 Fork：`git push origin feature/your-feature`
8. **PR** — 建立 Pull Request，描述變更內容與動機

#### 📐 程式碼規範

- 遵循 **PEP 8** 編碼規範
- 新渠道必須繼承 `BaseChannel` 基類
- 所有公開方法需包含 **docstring** 文件
- 提交前執行 `python -m pytest tests/` 確保測試通過

#### 🐛 問題回報

如遇到 Bug 或有功能建議，請在 [GitHub Issues](https://github.com/gitstq/AgentBridge-CLI/issues) 提交，並附上：

- 作業系統與 Python 版本
- 重現步驟
- 期望行為與實際行為
- 相關日誌輸出（如有）

---

### 📄 開源協議

本專案基於 **[MIT License](https://github.com/gitstq/AgentBridge-CLI/blob/main/LICENSE)** 開源。

```
MIT License

Copyright (c) 2024 AgentBridge-CLI Contributors

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
```

---

<p align="center">
  <strong>⬆️ 返回頂部</strong> &nbsp;|&nbsp;
  <a href="#简体中文">简体中文</a> &nbsp;|&nbsp;
  <a href="#繁體中文">繁體中文</a> &nbsp;|&nbsp;
  <a href="#english">English</a>
</p>

---
---

## English {#english}

<p align="center">
  <strong>AgentBridge-CLI</strong><br/>
  One-Command Internet Access for AI Agents
</p>

<p align="center">
  <a href="https://github.com/gitstq/AgentBridge-CLI"><img src="https://img.shields.io/badge/version-1.0.0-blue" alt="Version"/></a>
  <a href="https://github.com/gitstq/AgentBridge-CLI/blob/main/LICENSE"><img src="https://img.shields.io/badge/license-MIT-green" alt="License"/></a>
  <a href="https://www.python.org/downloads/"><img src="https://img.shields.io/badge/Python-3.9%2B-yellow" alt="Python"/></a>
  <a href="https://github.com/gitstq/AgentBridge-CLI"><img src="https://img.shields.io/badge/dependencies-zero-red" alt="Zero Dependencies"/></a>
</p>

---

### 🎉 Introduction

**AgentBridge-CLI** is a command-line tool purpose-built for AI Agents, designed to equip them with internet information retrieval capabilities in a single step. No complex setup, no external dependencies — just install and go.

As AI Agents become increasingly ubiquitous, **the ability to access real-time information** is the critical bridge between an Agent and the real world. AgentBridge-CLI was born from this need — it empowers Agents to transcend platform boundaries, from GitHub to Zhihu, from Reddit to Xiaohongshu, **reaching major global and Chinese information platforms all in one place**.

> **In a nutshell**: AgentBridge-CLI = the "internet antenna" for AI Agents, letting them truly "see" the internet.

#### 🌍 Supported Platforms

| Category | Platforms |
|----------|-----------|
| 🌐 International | GitHub, Twitter/X, Reddit, YouTube, Hacker News |
| 🇨🇳 Chinese | Bilibili, Zhihu, Weibo, Xiaohongshu |
| 📡 Universal | RSS/Atom, Generic Web Pages |

---

### ✨ Core Features

- **🔌 Zero-Dependency Architecture** — Built entirely on the Python standard library. `pip install` and you're good to go — no third-party packages required.
- **🌐 11 Platform Channels** — Covering major international and Chinese information platforms. Connect once, reach the globe.
- **🇨🇳 Deep Chinese Platform Adaptation** — Bilibili, Zhihu, Weibo, and Xiaohongshu each have dedicated, optimized integration — not just wrappers around international APIs.
- **🧩 Pluggable Channel Architecture** — Enable or disable channels on demand. Stay lightweight; only load what you need.
- **🔍 Built-in Diagnostic Engine** — The `doctor` command performs a one-shot check of your network environment, dependency status, and channel availability.
- **📋 Multi-Format Output** — Markdown, JSON, and plain text output formats to suit any downstream consumer.
- **💻 Cross-Platform Compatibility** — Full support for Windows, macOS, and Linux. CI/CD friendly.
- **⚙️ Persistent Configuration** — Channel preferences, output formats, and request parameters are automatically persisted across sessions.
- **🧹 Content Cleaning & Structuring** — Built-in HTML cleaning, noise reduction, and structuring pipeline that delivers clean, ready-to-use data.

---

### 🚀 Quick Start

#### 📦 Installation

**Option 1: Install directly from GitHub (Recommended)**

```bash
pip install git+https://github.com/gitstq/AgentBridge-CLI.git
```

> 💡 **Tip**: If you're in mainland China, you can use a mirror proxy for faster downloads:
> ```bash
> pip install git+https://ghproxy.com/https://github.com/gitstq/AgentBridge-CLI.git
> ```

**Option 2: Clone and install locally**

```bash
git clone https://github.com/gitstq/AgentBridge-CLI.git
cd AgentBridge-CLI
pip install -e .
```

#### 🎯 Five-Minute Guide

```bash
# 1. Enable the channels you need
agentbridge enable github
agentbridge enable hackernews

# 2. Cross-channel search — fetch info from multiple platforms at once
agentbridge search "Python CLI tools" -c github,hackernews -l 5

# 3. Fetch trending content from Chinese platforms
agentbridge fetch bilibili hot --type popular -l 10

# 4. Check if your environment is ready
agentbridge doctor

# 5. List all available channels
agentbridge channels --all
```

> 🎉 Congratulations! You've mastered the core workflow of AgentBridge-CLI.

---

### 📖 Detailed Usage Guide

#### 🔍 Cross-Channel Search

```bash
# Basic search — across all enabled channels
agentbridge search "large language models"

# Specify channels and result count
agentbridge search "Rust programming" -c github,reddit -l 10

# Specify output format
agentbridge search "AI news" -c hackernews,twitter -f json -l 5
```

| Parameter | Description | Example |
|-----------|-------------|---------|
| `<query>` | Search keywords | `"Python CLI tools"` |
| `-c, --channels` | Target channels (comma-separated) | `github,hackernews` |
| `-f, --format` | Output format: `markdown` / `json` / `text` | `json` |
| `-l, --limit` | Maximum number of results | `10` |

#### 📡 Single-Channel Fetch

```bash
# GitHub search
agentbridge fetch github "cli framework" -l 5

# Hacker News top stories
agentbridge fetch hackernews top -l 15

# Reddit subreddit
agentbridge fetch reddit programming -l 10

# Bilibili trending videos
agentbridge fetch bilibili hot --type popular -l 10

# RSS feed
agentbridge fetch rss https://hnrss.org/frontpage -l 10

# Zhihu trending
agentbridge fetch zhihu hot -l 10

# Weibo hot search
agentbridge fetch weibo hot -l 10

# Xiaohongshu explore
agentbridge fetch xiaohongshu explore -l 10
```

| Parameter | Description | Example |
|-----------|-------------|---------|
| `<channel>` | Channel name | `github`, `bilibili`, `reddit` |
| `<query>` | Search term or content type | `"cli framework"`, `hot`, `top` |
| `-t, --type` | Content type (channel-specific) | `popular`, `latest`, `top` |
| `-f, --format` | Output format | `markdown` |
| `-l, --limit` | Maximum number of results | `10` |

#### 📋 Channel Management

```bash
# List all channels
agentbridge channels --all

# Filter by category
agentbridge channels --category international
agentbridge channels --category china
agentbridge channels --category general

# Enable a channel
agentbridge enable github
agentbridge enable bilibili

# Disable a channel
agentbridge disable twitter
```

#### 🏥 Environment Diagnostics

```bash
# One-shot diagnostics — network, dependencies, channel status
agentbridge doctor
```

The `doctor` command automatically checks:
- **Network Connectivity** — Reachability of each platform's API
- **Python Version** — Confirms >= 3.9
- **Channel Status** — Availability of all enabled channels
- **Configuration Integrity** — Verifies the config file is intact

#### ⚙️ Configuration Management

```bash
# Get a config value
agentbridge config get format

# Set a config value
agentbridge config set format json

# Reset to defaults
agentbridge config reset

# Show config file path
agentbridge config path
```

#### 💚 Health Check

```bash
# Check health of all enabled channels
agentbridge health

# Check a specific channel
agentbridge health github
agentbridge health bilibili
```

#### ℹ️ Engine Info

```bash
# View engine version and registered channels
agentbridge info
```

---

### 💡 Design Philosophy & Roadmap

#### 🎨 Design Principles

AgentBridge-CLI is built on the following core principles:

1. **Zero Dependencies First** — Everything is built on the Python standard library (`urllib`, `json`, `html.parser`, etc.), eliminating security risks and version conflicts from third-party packages. Deploy and fly — no environment headaches.

2. **Pluggable Architecture** — Each platform channel is an independent module inheriting from a unified `BaseChannel` base class. Enabling or disabling a channel is as simple as plugging or unplugging a USB device — load only what you need, never compromise performance.

3. **Chinese Platforms as First-Class Citizens** — Bilibili, Zhihu, Weibo, and Xiaohongshu are not afterthoughts bolted onto an international product. They stand shoulder-to-shoulder with GitHub and Reddit as first-class channels with dedicated content parsing and adaptation logic.

4. **Agent-Friendly by Design** — Structured JSON output, a clean content processing pipeline, and standardized data formats — everything is designed so AI Agents can consume data directly, with zero post-processing required.

5. **Progressive Complexity** — Beginners can get information with a single `agentbridge search` command. Advanced users can fine-tune channels, formats, types, and other parameters. The entry barrier is minimal; the ceiling is virtually limitless.

#### 🗺️ Roadmap

| Phase | Content | Status |
|-------|---------|--------|
| **v1.0** | Core 11 channels, CLI command system, doctor diagnostics | ✅ Done |
| **v1.1** | Proxy/VPN support, request retry & timeout optimization | 🔄 Planned |
| **v1.2** | Async concurrent fetching, channel priority sorting | 📋 Upcoming |
| **v2.0** | MCP (Model Context Protocol) server mode, plugin marketplace | 🔮 Vision |

---

### 📦 Packaging & Deployment Guide

#### 📋 Prerequisites

- **Python 3.9+** (installed and on `PATH`)
- **pip** (Python package manager)
- **Git** (if installing from source)

#### 🔧 Build from Source

```bash
# Clone the repository
git clone https://github.com/gitstq/AgentBridge-CLI.git
cd AgentBridge-CLI

# Install in development mode (changes take effect immediately)
pip install -e .

# Or install in production mode
pip install .
```

#### 🐍 Virtual Environment (Recommended)

```bash
# Create a virtual environment
python -m venv ab-env

# Activate the virtual environment
# Linux / macOS
source ab-env/bin/activate
# Windows
ab-env\Scripts\activate

# Install
pip install git+https://github.com/gitstq/AgentBridge-CLI.git
```

#### 🐳 Docker Deployment

```dockerfile
FROM python:3.9-slim
RUN pip install git+https://github.com/gitstq/AgentBridge-CLI.git
ENTRYPOINT ["agentbridge"]
```

```bash
docker build -t agentbridge .
docker run agentbridge search "AI tools" -c github -l 5
```

#### 🔄 CI/CD Integration

AgentBridge-CLI's zero-dependency nature makes it a perfect fit for CI/CD pipelines:

```yaml
# GitHub Actions example
- name: Install AgentBridge-CLI
  run: pip install git+https://github.com/gitstq/AgentBridge-CLI.git

- name: Fetch latest info
  run: agentbridge fetch hackernews top -l 5 -f json
```

---

### 🤝 Contributing Guide

We welcome and appreciate every contributor! Whether it's fixing a bug, adding a new channel, improving documentation, or suggesting enhancements — every contribution matters.

#### 🛠️ How to Contribute

1. **Fork** this repository to your GitHub account
2. **Clone** your fork to your local development environment
3. **Branch** — Create a feature branch from the latest `main`: `git checkout -b feature/your-feature`
4. **Code** — Write your code, following the project's style conventions
5. **Test** — Run the test suite: `python -m pytest tests/`
6. **Commit** — Commit your changes with a clear, descriptive commit message
7. **Push** — Push to your fork: `git push origin feature/your-feature`
8. **PR** — Open a Pull Request describing the changes and their motivation

#### 📐 Code Standards

- Follow **PEP 8** coding conventions
- New channels must inherit from the `BaseChannel` base class
- All public methods must include **docstring** documentation
- Run `python -m pytest tests/` before submitting to ensure all tests pass

#### 🐛 Bug Reports

If you encounter a bug or have a feature request, please file it on [GitHub Issues](https://github.com/gitstq/AgentBridge-CLI/issues) and include:

- Operating system and Python version
- Steps to reproduce
- Expected vs. actual behavior
- Relevant log output (if any)

---

### 📄 License

This project is released under the **[MIT License](https://github.com/gitstq/AgentBridge-CLI/blob/main/LICENSE)**.

```
MIT License

Copyright (c) 2024 AgentBridge-CLI Contributors

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
```

---

<p align="center">
  <strong>⬆️ Back to Top</strong> &nbsp;|&nbsp;
  <a href="#简体中文">简体中文</a> &nbsp;|&nbsp;
  <a href="#繁體中文">繁體中文</a> &nbsp;|&nbsp;
  <a href="#english">English</a>
</p>
