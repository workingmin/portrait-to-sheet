# portrait-to-sheet

本地人物图片分析与角色三视图资产生成工具链。

## 1. 项目目标

输入一张人物图片（真实照片或 AI 生成图），完成以下流程：

1. 反推人物视觉特征与可复用的生图提示词。
2. 基于人物卡生成正面、侧面、背面等三视图提示词。
3. 调用本地生图后端生成角色三视图资产。
4. 保存图片、提示词、人物卡、生成参数和质量检查结果。

第一阶段优先完成本地 VLM 分析与结构化提示词产出；第二阶段再接入本地生图后端。

## 2. 当前本地模型访问方式

本项目只保留 **Ollama** 作为本地模型访问入口，不维护其他本地模型推理后端。

- VLM：通过 Ollama 调用本地视觉语言模型，用于图片分析。
- 文本模型：通过 Ollama 调用本地文本模型，用于提示词整理与结构化输出。
- 生图后端：后续阶段再独立接入 ComfyUI、Automatic1111 或 Diffusers 客户端，不作为当前模型安装范围。

## 3. 脚本分层设计原则

脚本分为三层：

| 层级 | 目录 | 职责 | 是否允许包含业务逻辑 |
|---|---|---|---|
| 用户入口层 | `scripts/` 根目录 | 面向使用者的一键命令、短命令、流程编排 | 只做参数解析、调用内部函数、展示结果 |
| 命令包装层 | `scripts/install/`、`scripts/dev/` | 按安装、开发场景拆分可复用命令 | 可以编排内部模块，但不直接实现核心业务 |
| 核心实现层 | `src/portrait_to_sheet/` | Python CLI、VLM 客户端、提示词构建、资产导出、一致性检查 | 业务逻辑集中在源码目录 |

Shell 脚本只负责启动环境、检查依赖、调用 Python CLI；后续图片分析、提示词生成、三视图构建和生图调用，都不应长期留在 Shell 脚本中。

## 4. 脚本结构

### 4.1 安装与环境准备

#### 一键安装脚本

```text
scripts/setup.sh
```

职责：串联 Python 环境、Ollama 安装、模型下载和环境检查，作为用户首次使用的主入口。

支持的执行模式：

```bash
# 全量安装：创建 .venv、安装 Ollama、下载模型、检查环境
./scripts/setup.sh

# 只检查环境，不安装任何内容
./scripts/setup.sh --check

# 只准备 Python 虚拟环境
./scripts/setup.sh --python-only

# 只安装或启动 Ollama
./scripts/setup.sh --ollama-only

# 只拉取模型
./scripts/setup.sh --models-only

# 强制重新拉取模型
./scripts/setup.sh --force-pull
```

内部复用 `scripts/install/` 下的命令包装脚本；单步脚本保留，便于安装失败后单独重试。

#### 安装辅助脚本

```text
scripts/install/
├── setup_python_env.sh   # 创建 .venv 并安装 Python 依赖
├── install_ollama.sh     # 检测并安装 Ollama
└── download_models.sh     # 通过 Ollama 拉取 VLM 与文本模型
```

拆分理由：

- `setup.sh` 负责编排，辅助脚本负责单步重试。
- 安装失败时可以单独执行某一步，便于排错。

### 4.2 运行入口

#### 统一运行脚本

```text
scripts/run.sh
```

统一承担反推、三视图提示词构建和资产生成的入口职责。

命令接口：

```bash
# 环境检查
./scripts/run.sh check

# 启动 Ollama 服务
./scripts/run.sh serve

# 图片反推提示词
./scripts/run.sh reverse --input data/input/sample.jpg --output data/prompts/<character_id>/reverse_result.json

# 由反推结果生成三视图提示词
./scripts/run.sh turnaround --input data/prompts/<character_id>/reverse_result.json --output data/prompts/<character_id>/turnaround_prompt.json

# 生成三视图资产
./scripts/run.sh generate --input data/prompts/<character_id>/turnaround_prompt.json --output data/outputs/<character_id>/

# 完整流水线：图片 -> 反推 -> 三视图提示词 -> 资产
./scripts/run.sh pipeline --input data/input/sample.jpg --character-id sample
```

Shell 内部只调用：

```bash
python -m portrait_to_sheet.cli <subcommand> [options]
```

运行能力集中在一个入口脚本中，避免分散入口长期并存。

命令划分：

- 环境检查并入 `scripts/run.sh check`。
- Ollama 启动并入 `scripts/run.sh serve`。
- 业务流程入口并入 `scripts/run.sh reverse / turnaround / generate / pipeline`。

### 4.3 开发辅助

```text
scripts/dev/
├── format.sh
├── lint.sh
└── test.sh
```

当前保留占位，后续接入：

- Python：`ruff format`、`ruff check`、`pytest`
- Shell：`shellcheck`、`bash -n`

## 5. 目标目录结构

第一阶段目标结构：

```text
portrait-to-sheet/
├── README.md
├── .gitignore
├── pyproject.toml
├── requirements.txt
├── requirements-dev.txt
├── .env.example
│
├── scripts/
│   ├── setup.sh
│   ├── run.sh
│   ├── install/
│   │   ├── setup_python_env.sh
│   │   ├── install_ollama.sh
│   │   └── download_models.sh
│   └── dev/
│       ├── format.sh
│       ├── lint.sh
│       └── test.sh
│
├── configs/
│   ├── default.yaml
│   └── models/
│       └── ollama.yaml
│
├── src/
│   └── portrait_to_sheet/
│       ├── cli.py
│       ├── core/
│       ├── vision/
│       ├── prompts/
│       ├── pipeline/
│       ├── generation/
│       ├── assets/
│       └── utils/
│
├── data/
│   ├── input/
│   ├── prompts/
│   ├── character_cards/
│   └── outputs/
│
├── tests/
├── docs/
└── examples/
```

## 6. 推荐安装链路

### 首次安装

```bash
./scripts/setup.sh
```

### 分步重试

```bash
./scripts/install/setup_python_env.sh
./scripts/install/install_ollama.sh
./scripts/run.sh serve
./scripts/install/download_models.sh
./scripts/run.sh check
```

### 完整流水线

```bash
./scripts/run.sh pipeline --input data/input/sample.jpg --character-id sample
```

## 7. 模型配置

模型通过配置或环境变量覆盖，不把模型名硬编码在业务代码中。

默认建议先使用较小的视觉模型：

```bash
VLM_MODEL=qwen2.5vl:7b
TEXT_MODEL=qwen2.5:7b
```

低配环境可覆盖：

```bash
VLM_MODEL=qwen2.5vl:3b
TEXT_MODEL=qwen2.5:3b
```

候选视觉模型以 Ollama 库中当前可拉取版本为准；安装前先执行 `./scripts/run.sh check` 或 `ollama list` 确认本地模型状态。

## 8. 当前范围

当前阶段生成后端为占位实现：三视图提示词先输出为结构化 Markdown 清单，后续再接入真实生图模型。
