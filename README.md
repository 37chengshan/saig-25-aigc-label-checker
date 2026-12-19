<p align="center"><img src="docs/icon.svg" width="64" alt=""></p>
<h1 align="center">AIGC 作品标识和版权自查工具</h1>

[在线体验](https://pattern.citygenius.top/?tab=audit) · [数命平台总站](https://hub.citygenius.top/) · [演示视频](https://c.wss.ink/f/pfe3s7mkmi1) · [架构图](docs/architecture.png) · [一页说明](docs/一页说明.md)

作品发布前，创作者可以分别检查图片上的 AI 角标和文件中的生成信息，登记每件作品的素材来源。

## 江岸区墨以文化的使用需求

1. 画面标识。单张或批量导入图片，用本地文字识别查找角标。本地 20 张样图中，10 张带标识、10 张不带标识，分类结果均与样图记录一致。

2. 文件标识。可在 PNG、JPEG、WebP 副本中写入标识并重新读取。再次传播时保留原生成主体，记录新的传播方，不提供去标功能。

3. 来源登记。按作品登记素材、来源和授权情况，可导出 CSV、JSON 或 Markdown。标识记录不代替版权授权。

## 多人同时访问

每次补标都会生成独立文件，但所有人共用一份素材登记表，导出时也会包含他人的记录。请用不同的文件名区分作品，批量识别较慢时可分批上传。

## 交付内容

[20 张样图](tests/fixtures_20/) · [来源登记表](outputs/素材来源与版权登记表.csv) · [命令行用法](docs/CLI-全队调用说明.md)

## 使用示例

![检查工作台](docs/images/step1-blank.png)

![未标识图片](docs/images/step2-unmarked-alert.png)

![元数据读回](docs/images/step3-marked-readback.png)

![来源登记](docs/images/step4-registry-admin.png)

![手机端](docs/images/step6-mobile.png)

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

## 目录与测试

`server.py` 提供接口，`engine/` 包含业务逻辑，`web/` 是网页，`tests/` 存放测试。

```bash
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt pytest ruff
ruff check .
python -m pytest -q
```
