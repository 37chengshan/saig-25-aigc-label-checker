<p align="center"><img src="docs/icon.svg" width="64" alt=""></p>
<h1 align="center">AIGC 作品标识和版权自查工具</h1>

发布前，把画面上的 AI 角标、文件里的标识和素材来源一起查清楚。

[▶ 在线体验](https://pattern.citygenius.top/?tab=audit) · [🏠 数命平台总站](https://hub.citygenius.top/) · ▶ 演示视频：待补

## 对照赛题

| 要求 | 实现方式 | 状态 |
| --- | --- | :---: |
| 检查图片是否加了显式 AI 标识 | 支持单张和批量检查，用本地文字识别寻找画面中的 AI 角标。 | ✅ |
| 写入和读取文件元数据里的隐式标识 | 读写 PNG 文本块、JPEG 与 WebP 的 XMP 信息，可重新上传副本核对。 | ✅ |
| 登记每件作品的素材来源 | 按作品登记素材与创作来源，支持 CSV、JSON 和 Markdown 导出。 | ✅ |

### 验收标准

| 标准 | 分值 | 实测证据 |
| --- | ---: | --- |
| 导师现场给 20 张图片，判断正确 ≥18 张 | 40 | `python tests/test_item51.py` 构造 10 张有标识和 10 张无标识图片，断言至少答对 18 张；不是导师现场盲测。 |
| 元数据写入后可读回 | 25 | [标识读回](docs/images/step3-marked-readback.png)，测试还会核对原生成主体是否保留。 |
| 登记表可导出 | 20 | [来源登记](docs/images/step4-registry-admin.png)；启动后请求 `GET /api/registry/export?format=csv`，检查导出的作品记录。 |
| 说明完整 | 15 | [一页说明](docs/一页说明.md) 和 [命令行用法](docs/CLI-全队调用说明.md)。 |

## 架构

![AIGC 作品标识和版权自查工具架构图](docs/architecture.png)

[下载交互图源](docs/architecture.html)（保存后用浏览器打开）

- 前端：原生 JavaScript 切换批量检查与登记表，显示显式、隐式两项结果。
- 后端：FastAPI 接收图片，Pillow 处理角标，`metadata_codec.py` 负责嵌入和读取元数据。
- 存储：来源登记写入 SQLite 的 `data/aigc_registry.db`。
- 识别：本地 Apple Vision 或 Tesseract 读取角标；OpenDesign 的 `deepseek-v4.1-flash-eco` 可根据文件名、尺寸、检测结果及部分元数据给出整改建议。

## 快速开始

准备 Python 3.12 和可用的 OCR 环境。若不用 Apple Vision，请安装 Tesseract 及简体中文、英文语言包。在线建议用 `OPENDESIGN_API_KEY`。变量名及示例见 [.env.example](.env.example)。

```bash
bash start.sh
```

打开 [本地页面](http://127.0.0.1:3051/?tab=audit)。选一张自有测试图，检查角标和元数据，补标后重新上传副本，再登记来源。识别结果不能证明作品权属。

## 目录结构

```text
.
├── Dockerfile
├── LICENSE
├── README.md
├── aigc_mark.py
├── bin/
│   └── aigc-mark
├── docker-compose.yml
├── docs/
│   ├── CLI-全队调用说明.md
│   ├── architecture.html
│   ├── architecture.png
│   ├── icon.svg
│   ├── images/
│   └── 一页说明.md
├── engine/
│   ├── __init__.py
│   ├── explicit_detector.py
│   ├── image_providers.py
│   ├── llm_auditor.py
│   ├── llm_patterns.py
│   ├── metadata_codec.py
│   ├── pattern_studio.py
│   ├── prepress.py
│   └── registry_db.py
├── outputs/
│   ├── mockups/
│   ├── patterns/
│   ├── pdf_previews/
│   ├── presets_manifest.json
│   ├── print_pdfs/
│   ├── 素材来源与版权登记表.csv
│   └── 素材来源与版权登记表.md
├── requirements.txt
├── server.py
├── start.bat
├── start.sh
├── tests/
│   ├── _tmp_meta/
│   ├── fixtures_20/
│   └── test_item51.py
└── web/
    ├── app.js
    ├── assets/
    ├── index.html
    ├── styles.css
    └── vendor/
```

## 合规与红线

- **工具不得用于去除他人标识**：仅提供检查、补标与登记。`aigc_mark.py` 拒绝去标指令，测试要求退出码为 42；补标须保留原生成主体。

## 截图

![缺失标识提醒](docs/images/step2-unmarked-alert.png)

![写入后读回](docs/images/step3-marked-readback.png)

![登记与导出](docs/images/step4-registry-admin.png)

![移动端检查](docs/images/step6-mobile.png)
