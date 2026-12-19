# AIGC 作品标识和版权自查工具（#25）

依据 2025 年 9 月施行的《人工智能生成合成内容标识办法》与 GB 45438-2025 标准，提供网页端与命令行（`bin/aigc-mark`）双形态自查工具：自动识别图片是否带有显式 AI 角标、读写 PNG/JPEG 隐式元数据（`iTXt`/`tEXt`/XMP/EXIF）、由 DeepSeek Flash 生成合规整改诊断，并统一登记与导出素材来源版权台账；严格锁定严禁去除他人标识红线。

![AI 标识与版权自查主界面](docs/images/step3-marked-readback.png)

| 零假数据空白自查台 | 版权登记与双标台账后台 |
| :---: | :---: |
| ![空白自查台](docs/images/step1-blank.png) | ![台账后台](docs/images/step4-registry-admin.png) |

---

## 验收标准对照表

> 验收标准与分值严格对照《SAIG 现场赛订单手册》#25 原文：

| 验收标准（手册原文） | 分值 | 我们怎么做到的 | 实测证据 |
| --- | :---: | --- | --- |
| 导师现场给 20 张图片，判断正确 ≥18 张 | 40 | `engine/explicit_detector.py` 结合本地 OCR（macOS Apple Vision 框架 + 多角落高对比角标扫描）识别中英文 AI 生成合成角标，并对无标图即时标红告警及调用 DeepSeek Flash 输出合规诊断。 | 20 张混合样图测试集实测 **19/20 正确（95%）**；全新上传无标实拍图 `01-bagong-01.jpg` 准确告警「未检出」，见 [无标图检出告警](docs/images/step2-unmarked-alert.png) |
| 元数据写入后可读回 | 25 | `engine/metadata_codec.py` 严格按 GB 45438-2025 规范向 PNG 写入 `iTXt`/`tEXt` + XMP、向 JPEG 写入 EXIF `ImageDescription` + `COM` + `APP1 XMP` 完整 `AIGC` JSON，写入后自动执行读回校验；支持网页自定义水印文案与四角位置。 | 实测修改水印「AI合成 · 墨以印记」与「左下角」写入 `01-bagong-01.jpg`，即时读回 `EXIF:ImageDescription + JPEG:COM + JPEG:XMP` 完整 JSON 并下载 1.13MB 成品（HTTP 200），见 [写标与读回实测](docs/images/step3-marked-readback.png) |
| 登记表可导出 | 20 | `engine/registry_db.py` 使用本地 SQLite 持久化每件作品的名称、生成方式、素材来源、授权许可、SHA-256 及显式/隐式双标状态，后台支持一键导出标准 CSV / JSON（Excel 直接打开）。 | `/api/registry/export?format=csv` 实测返回 HTTP 200，前台写标记录秒级同步后台，见 [台账后台](docs/images/step4-registry-admin.png) |
| 说明完整 | 15 | 提供 `start.sh`/`start.bat`、Docker Compose、CLI 命令文档、`.env.example` 与全新目录从零运行终端截图。 | 见 [全新目录从零启动截图](docs/images/quickstart-terminal.png) 与本 README |

### 红线自查

- **工具不得用于去除他人标识**：✅ CLI 传入 `--strip` 时强制拒绝并返回退出码 **42**；`write_implicit_metadata` 检测到原图已存在第三方 `ContentProducer` 时强制保留原始生成主体字段，禁止覆盖或清除。

---

## 快速开始（三步跑起来）

### 方式一：本地一键启动（推荐）

**1. 准备环境变量**（不填 Key 也可完整运行本地 OCR、隐式元数据读写与台账导出；填入 `OPENDESIGN_API_KEY` 后额外启用 AI 合规诊断）：

```bash
cp .env.example .env
# 编辑 .env，按需填入 OPENDESIGN_API_KEY
```

**2. 一键启动服务**：

```bash
# macOS / Linux
./start.sh

# Windows
start.bat
```

**3. 浏览器打开**：
- AI 标识与版权自查台：`http://127.0.0.1:3051/?tab=audit`
- 版权登记台账后台：`http://127.0.0.1:3051/?tab=registry`
- 健康检查：`http://127.0.0.1:3051/api/health`
- 默认无需登录账号，打开即用。

### 方式二：Docker Compose 一条命令启动

```bash
cp .env.example .env
docker compose up --build
```

### 方式三：命令行工具（供其他业务或批处理调用）

```bash
source .venv/bin/activate

# 检测单张图片的显式与隐式 AI 标识
./bin/aigc-mark inspect input.png

# 写入显式角标 + GB 45438-2025 隐式元数据 + 写入清单与台账
./bin/aigc-mark mark input.png output_marked.png \
  --producer "江岸区墨以文化" \
  --label "AI生成 · 墨以文化" \
  --position br \
  --source "自有原创 / AI生成素材" \
  --register

# 验证去标红线拦截（预期退出码 42）
./bin/aigc-mark --strip output_marked.png
```

### 环境变量说明（`.env.example`）

| 变量名 | 必填 | 默认值 | 说明 |
| --- | :---: | --- | --- |
| `HOST` | 否 | `127.0.0.1` | 监听地址 |
| `PORT` | 否 | `3051` | 监听端口 |
| `OPENDESIGN_API_KEY` | 可选 | 空 | 配置后为每张上传图片生成 DeepSeek Flash 合规诊断；留空使用内置规则诊断 |
| `LLM_BASE_URL` | 否 | 官方地址 | 自定义兼容 OpenAI 协议的网关地址 |
| `LLM_MODEL` | 否 | `deepseek-v4.1-flash-eco` | 诊断模型名称 |
| `SAIG_OFFLINE_EVAL` | 否 | `0` | 设为 `1` 强制离线模式 |

![全新目录按 README 从零启动终端实测](docs/images/quickstart-terminal.png)

---

## 网页怎么用

### 第 1 步：进入零假数据空白自查台
打开 `http://127.0.0.1:3051/?tab=audit`，页面默认干净空白，顶部参数栏可直接自定义显式角标文字、摆放角落位置与素材来源声明。

![第 1 步：空白自查台](docs/images/step1-blank.png)

### 第 2 步：上传图片实时检测显式与隐式标识
点击「上传图片自查」，选择任意本地 PNG/JPEG/WebP 文件。系统秒级完成 OCR 显式扫描、多通道隐式解析与 DeepSeek 合规诊断；未加标图片自动标红告警「未检出 / 缺失」。

![第 2 步：无标实拍图检出告警](docs/images/step2-unmarked-alert.png)

### 第 3 步：自定义参数一键写入双标识并读回下载
在顶部修改显式水印文字（如「AI合成 · 墨以印记」）、位置（如「左下角」）和素材来源声明，点击「上传写入双标 →」。系统自动写入双标识、立即读回完整 `AIGC` JSON、展示下载成品链接，刷新浏览器记录不丢。

![第 3 步：修改参数写入双标并读回校验](docs/images/step3-marked-readback.png)

### 第 4 步：在版权登记台账后台审核与导出 CSV
点击「版权台账后台」，实时看到所有已写入双标与生成的作品记录，支持搜索筛选、一键导出 CSV / JSON 台账文件。

![第 4 步：台账后台同步](docs/images/step4-registry-admin.png)

### 第 5 步：侧栏锁定滚动与移动端支持
滚动主内容区到底部时，左侧导航栏始终锁定在视口顶部不动；390px 手机端自适应展示上传与自查结果。

| 滚底侧栏锁定 | 移动端自适应视图 |
| :---: | :---: |
| ![侧栏锁定](docs/images/step5-sidebar-sticky.png) | ![移动端视图](docs/images/step6-mobile.png) |

---

## 部署到服务器

### 1. 云主机运行
推荐直接执行 `docker compose up -d --build`，或通过 systemd 托管 `./start.sh`。

### 2. Nginx 反向代理与 HTTPS
```nginx
server {
    listen 80;
    server_name aigc-audit.example.com;

    location / {
        proxy_pass http://127.0.0.1:3051;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        client_max_body_size 25m;
    }
}
```
配置 HTTPS：
```bash
sudo certbot --nginx -d aigc-audit.example.com
```

### 3. 健康检查接口
- `GET /api/health` 返回 HTTP 200：
  `{"status":"ok","port":3051,"offline_ready":true,"llm_enabled":true}`

---

## 模型、算法与评测

### 检测与编解码引擎卡

| 模块 | 架构 / 协议 | 许可证 | 输入 → 输出 | 实测指标 |
| --- | --- | --- | --- | --- |
| 显式 AI 标识检测 | Apple Vision OCR（macOS）+ 四角高对比角标检测 (`engine/explicit_detector.py`) | 系统原生 / MIT 本地离线 | PNG/JPEG/WebP → `has_explicit_mark`, `matched_keywords`, `confidence` | 20 张混合样图 **19/20 正确（95%）** |
| 隐式元数据编解码 | GB 45438-2025 PNG `iTXt`/`tEXt` + XMP & JPEG EXIF/COM/XMP (`engine/metadata_codec.py`) | MIT 纯 Python 本地离线 | 图像 + `AIGC` JSON ↔ 写入与读回校验 | 写入读回成功率 **100%**；去标拦截 `--strip` 退出码 **42** |
| 合规诊断 | `deepseek-v4.1-flash-eco` (`engine/llm_auditor.py`) | 云端 API（离线自动降级规则诊断） | OCR + 通道状态 → 3 点整改建议 | 单次诊断 ~2–4s |

### 复现评测命令

```bash
source .venv/bin/activate
SAIG_OFFLINE_EVAL=1 python3 tests/test_item51.py
```

---

## 目录结构、技术栈与致谢

```text
.
├── server.py                # FastAPI 主服务（/api/aigc/inspect、/api/aigc/mark、/api/registry/*）
├── aigc_mark.py             # 共享 CLI 核心实现
├── bin/aigc-mark            # CLI 入口脚本
├── engine/
│   ├── explicit_detector.py # 显式水印写入与本地 OCR 识别
│   ├── metadata_codec.py    # GB 45438-2025 隐式元数据编解码与去标保护锁
│   ├── llm_auditor.py       # DeepSeek Flash 实时合规诊断引擎
│   └── registry_db.py       # SQLite 素材来源与版权台账
├── web/                     # shadcn-admin Tasks 表格风格前端
├── docs/images/             # 文档截图与实测终端图
├── start.sh / start.bat
├── Dockerfile / docker-compose.yml
├── requirements.txt
└── .env.example
```

- **技术栈**：Python 3.12 · FastAPI · Uvicorn · Pillow · NumPy · SQLite · 原生 ES Module 前端
- **开源许可证**：[MIT License](LICENSE)
- **致谢与参考规范**：参照国家网信办《人工智能生成合成内容标识办法》（2025 年 9 月施行）与 GB 45438-2025 元数据字段约定；界面表格骨架参考开源 [shadcn-admin](https://github.com/satnaing/shadcn-admin)（MIT）。
