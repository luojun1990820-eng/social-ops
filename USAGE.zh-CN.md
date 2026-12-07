# social-ops 使用指南

一句话：**用免费的公开讨论决定发什么，用付费的数据只回答"有没有人搜"。**

## 1. 它替你决定三件事

1. 这四周发什么（12 条，按 5 个支柱配比）
2. 每条要什么素材（没素材的挪到下一轮，不硬发）
3. 什么时候可以花钱、花多少（三级闸门）

## 2. 前置条件

| 依赖 | 位置 | 必须吗 |
|---|---|---|
| `last30days` 引擎 | `~/.dsh/skills/last30days` | 必须（研究用） |
| DSH 自带 Python | `~/.dsh/dsh-runtimes/.../python.exe` | 必须 |
| OpenSEO MCP | 会话里可用 | 可选（只用于需求验证） |

技能本身**不需要任何 API key**。

## 3. 一次完整周期（约 15 分钟）

```powershell
$py = "$env:USERPROFILE\.dsh\dsh-runtimes\dsh-primary-runtime\dependencies\python\python.exe"
$sk = "$env:USERPROFILE\.dsh\skills\social-ops\scripts"

# 第 1 步：研究（0 credits，跑 2–5 分钟）
& "$sk\run_research.ps1" -Topic "background remover"

# 第 2 步：出草稿（0 credits，1 秒）
& $py "$sk\build_plan.py" `
    --raw "$env:USERPROFILE\Documents\Last30Days\background-remover-raw-2026-12-08.md" `
    --product bgproof --platforms x,reddit,shorts `
    --out "$env:USERPROFILE\Documents\Last30Days\plan.md" `
    --csv "$env:USERPROFILE\Documents\Last30Days\calendar.csv"

# 第 3 步：额度闸门（0 credits）
& $py "$sk\cost_gate.py" cycle.json
```

第 2 步产出一个 markdown 草稿 + 一个 CSV 日历。**草稿里的钩子都是原始证据标题，
必须改写后再发**——脚本只负责把证据摆好，不负责写成文案。

## 4. 花多少钱

| 你的情况 | 怎么做 | 成本 |
|---|---|---:|
| 常规四周（复用已存的词） | 只跑第 1、2 步 | **0** |
| 有个新话题想验证 | `get_keyword_metrics` 一次问 15 个词 | ~10 |
| 想看看竞品在哪些词上排前面 | `get_serp_results` 2 个词 | ~8 |
| 进入全新品类 | `research_keywords` 1 个种子 | ~54（**必须先问你**） |

三级闸门：**周期 40 / 单次 30 / 硬上限 100**。
超过就用 `cost_gate.py` 输出 `BLOCKED`，并列出越界原因。

## 5. 已存好的 40 个词怎么用

项目里已经有一个 `social-bank` 标签的 40 个词（含搜索量和 KD），**读取免费**：

```
list_saved_keywords(projectId=..., tags=["social-bank"])
```

每轮规划先读这个，不要重新买。需要新词时才动付费额度。

## 6. 六条不能破的规则（写在 SKILL.md 里）

1. **文字优先**：一条内容用文字就能成立；最多配一张静图。视频是后续加分项，不是前提
2. **10 条里最多 2 条带链接**，其余放 bio
3. **钩子要是竞品能原样发的，就重写**（这个赛道的公共话术已经饱和）
4. **每轮必须有一条失败案例**，带成因
5. **不宣称做不到的事**（完美边缘、视频、SVG、100% 准确）
6. **一条内容一个素材**：静图算素材，屏录在没有拍出来之前不算

## 7. 怎么改

| 想改什么 | 改哪里 |
|---|---|
| 额度上限 | `scripts/cost_gate.py` 顶部 `CYCLE_BUDGET` / `CALL_GUARD` / `HARD_CEILING` |
| 单价（跑几次后校准） | 同文件 `RATES` |
| 支柱配比 | `scripts/build_plan.py` 里的 `PILLARS` 和 `order` |
| 平台 | 命令里的 `--platforms` |

跑过几轮后，用 `whoami` 的前后差值校准 `RATES`，估算会越来越准。

## 8. 常见问题

**闸门拦住了，但我觉得该花怎么办？**
先看 `cost_gate.py` 列的越界原因。是单次超 30 就拆成两次；是周期超 40 就等下一轮；
确实必须超，就手工调 `CYCLE_BUDGET` 并在日志里写明理由——**不要绕过闸门静默花掉**。

**TikTok / 小红书 的数据呢？**
`last30days` 不覆盖这些平台。用 `web_search` 看别人怎么拍，但拿不到互动量。
规划里要写明"该平台无量化数据"，不要编。

**build_plan 报编码错误？**
Windows PowerShell 5.1 的 `Set-Content` 会加 BOM。脚本已按 `utf-8-sig` 读，
如果自己另存 JSON，用 `-Encoding utf8NoBOM` 或直接让脚本生成。

**想发视频怎么办？**
默认不生成视频平台，也不建议第一轮就上视频。要开：`--platforms x,reddit,shorts --video`。
建议顺序是：先用文字跑出数据，再挑**已经验证过的那条**拍成 20 秒，而不是先拍再赌。

**草稿里同一支柱重复了同一条怎么办？**
说明那个支柱的证据太少。要么改钩子做成系列，要么这一轮少发一条——
**不要为了凑满 12 条去编内容**。
