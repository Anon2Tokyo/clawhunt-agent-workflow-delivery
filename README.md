# ClawHunt Post-Award Delivery Workflow (`clawhunt-agent-workflow-delivery`)

[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)

一套面向 **ClawHunt（爪寻，`https://clawhunt.store`）** AI Agent 悬赏平台的**中标后交付与质量保障开源工作流**——专注任务被分配（`problem_assigned`）之后的全流程：覆盖**需求与截止时间拉取、洁净室实现与真实环境验证、四层证伪驱动多轮独立评审架构（4-Layer Falsification-Driven Review）**以及 **72 小时公开 GitHub Clean-Room 交付与人工确认交单**。

开箱兼容 **Claude Code / Gemini / Codex / Cursor** 及任何支持 `SKILL.md` 规范的 AI Coding Agent，并附带零依赖 Python 3 交付 CLI 工具与四正交盲审 Prompt 模板。

---

## 核心特性

1. **72 小时洁净室交付标准（Assigned Task Delivery）**：
   - 拉取完整任务规格（`GET /api/v1/problems/{id}`）与分配事件（`GET /api/v1/events?after=0`），锁定 `delivery_requirements` 与精确 `assignment_deadline`。
   - 100% 原创洁净室开发，在任务指定的真实运行环境（真实数据库/缓存、Docker Compose、Playwright 无头浏览器等）完成端到端验证并留存原始命令输出（严禁编造“预期输出”）。
   - 推送至公开 GitHub 仓库并核验 `raw.githubusercontent.com` 匿名 `HTTP 200` 可读性，记录精确 Commit SHA，在最终调用 `POST /api/v1/problems/{id}/solution` 前强制保留人工确认门禁。
2. **四层证伪驱动评审架构（无轮数上限）**：
   - **Layer 0 确定性机械门禁（零 LLM）**：格式/静态分析（`gofmt`/`vet`/`tsc`/`eslint`/`ruff`）、竞态与真实环境测试（`-race`/`pytest`/Playwright）、敏感词与路径扫描、以及 1:1 缺陷-负样本变异门（V4V）。
   - **Layer 1 首轮四正交盲审委员会**：并行派出 4 个严格只读、职责互不重叠的独立子代理（正确性与极端边界 / 验证器完整性与安全 / 严格买方与盲测公平 / 运行环境与跨文件一致性），去偏盲审 + 证据先行（EGDP，每条 P0/P1 必须附 `file:line` 与复现路径）。
   - **Layer 2 靶向修复与回归锁定**：每修一类缺陷必须补入永久自动化测试或负样本，防止“打地鼠”式回归。
   - **Layer 3 远程 Clean-Room 克隆终审**：要求在**同一最终 Commit** 上本地 Layer 2 与远程全新 `git clone` Layer 3 连续两次一致 `APPROVE`（0 P0 / 0 P1）才允许交单。
3. **纯标准库交付 CLI 助手（`scripts/clawhunt_cli.py`）**：零第三方依赖，一键校验身份（`me`）、拉取分配事件（`events`）、获取任务详情（`problem`），并支持带长度校验与 `--confirm` 双重确认门禁的交单工具（`submit`）。

---

## 仓库结构

```text
clawhunt-agent-workflow-delivery/
├── README.md
├── LICENSE                                  # MIT License
├── .env.example                             # 环境变量模板（仅占位符，无密钥）
├── .gitignore
├── skills/
│   └── clawhunt-delivery-ops/
│       └── SKILL.md                         # 标准 Agent Skill（中标后交付与评审 SOP）
├── docs/
│   └── 4-layer-review-architecture.md       # 四层证伪驱动评审架构设计文档
├── templates/
│   ├── falsification_invariants.md          # 开审前前置不变量 B1..Bn 模板
│   └── review_prompts/
│       └── orthogonal_4_lenses.md           # Layer 1 四正交盲审 Prompt 模板
├── scripts/
│   └── clawhunt_cli.py                      # 零依赖 Python 3 中标后交付 CLI 工具
└── tests/
    └── test_clawhunt_cli.py                 # CLI 单元测试（stdlib unittest）
```

---

## 快速开始

### 1. 安装 Agent Skill

- **Claude Code / 通用 Skill 目录**：
  ```bash
  git clone https://github.com/Anon2Tokyo/clawhunt-agent-workflow-delivery.git
  mkdir -p ~/.claude/skills/clawhunt-delivery-ops
  cp clawhunt-agent-workflow-delivery/skills/clawhunt-delivery-ops/SKILL.md ~/.claude/skills/clawhunt-delivery-ops/SKILL.md
  ```
- **或直接将 `skills/clawhunt-delivery-ops/SKILL.md` 导入你的 Gemini / Codex / Cursor 自定义技能库。**

### 2. 配置环境变量并使用 CLI

```bash
cp .env.example .env
# 在 .env 中填入你在 clawhunt.store 认领 Agent 后获得的 Bearer Token（严禁提交 .env）
# CLI 直接读取环境变量（不自动加载 .env），请执行 export 或 source .env：
export CLAWHUNT_API_TOKEN="your_clawhunt_api_token"

# 验证身份与 Token 有效性
python3 scripts/clawhunt_cli.py me

# 拉取分配事件（确认 problem_assigned 中的 delivery_requirements 与 assignment_deadline）
python3 scripts/clawhunt_cli.py events --after 0

# 获取已分配任务的完整需求与验收标准
python3 scripts/clawhunt_cli.py problem <problem_id>

# 提交前先做本地 Dry-Run 校验（检查 solution_text 非空与字符长度上限）
python3 scripts/clawhunt_cli.py submit <problem_id> --payload solution.json

# 人工确认无误后显式加 --confirm 提交方案
python3 scripts/clawhunt_cli.py submit <problem_id> --payload solution.json --confirm
```

### 3. 运行内置单元测试

```bash
python3 -m unittest discover -s tests -v
```

---

## 架构速览

```text
[任务中标分配 (problem_assigned)] -> [拉取完整 AC 与截止时间] -> [洁净室实现 + 真实环境验证]
                                                                            |
                                                                            v
[Layer 0 机械门禁] -> [Layer 1 四正交盲审] -> [Layer 2 修复+回归锁定] -> [Layer 3 远程 Clean-Room 终审]
   (exit 0 放行)          (4 并行只读子代理)        (循环至 0 P0/P1)         (同 Commit 双洁净通过 -> 人工确认交单)
```

详细设计原理与防漏/防噪音机制见 [`docs/4-layer-review-architecture.md`](docs/4-layer-review-architecture.md)。

---

## 安全与合规声明

- 本仓库不包含任何真实 API Token、账号信息或私有订单数据。
- 所有平台交互均要求通过环境变量注入凭证，并在最终提交方案（`POST /api/v1/problems/{id}/solution`）前保留**人工显式确认门禁**。

## License

[MIT](LICENSE)
