# 亚马逊账号健康度监控与三级预警看板

**项目代号**：`amazon-ah-monitor`　|　**监控范围**：40 个店铺 × 90 天（2026-01-01 ～ 2026-03-31，共 3,600 条日度快照）　|　**预警体系**：红色 / 橙色 / 黄色三级

面向多店铺亚马逊卖家的账户健康（Account Health）日度监控方案：以「店铺 × 日度快照」为基础数据，用 SQL 计算 7 日滚动均值与「连续 3 天超限」标记，再按 Amazon 官方阈值把每个店铺的每一天归入红 / 橙 / 黄 / 绿四级，产出可执行的巡检清单、Excel 日 / 周看板与配套处置 SOP。

> 目录约定：本文档在仓库根目录 `README.md` 与 `05_github/README.md` 各存一份（内容一致，根目录副本用于 GitHub 首页展示），文中所有路径均相对**仓库根目录**（`amazon-ah-monitor/`）。

---

## 一、数据真实性声明

| 维度 | 说明 |
|---|---|
| **阈值与统计口径 —— 真实来源** | ODR < 1%、迟发率 < 4%、发货前取消率 < 2.5%、VTR > 95%、AHR 0–1000 分制及健康线 200，均来自 **Amazon Seller Central 公开页面**（账户状况 / 绩效指标政策页）；滚动统计口径另参考 Feedvisor 2026 行业公开资料。 |
| **日度数值 —— 合成数据** | `01_raw/store_health_raw.csv` 中的 `store_id`、`date` 及 `ahr`、`odr`、`late_shipment_rate`、`cancellation_rate`、`valid_tracking_rate`、`ip_complaints` 全部为按上述官方阈值锚定**模拟生成**的数据，仅用于演示监控与分级逻辑。 |
| **不含真实主体** | 项目不包含任何真实卖家、真实订单、真实绩效记录或个人信息（PII）。 |
| **不可直接用于真实决策** | 预警结论只对合成样本有意义；真实店铺请以 Seller Central「账户状况」页面数据为准。 |

分级结果中的 **8 条红色、41 条橙色、21 条黄色**预警（合计 3,600 条日度记录）来自合成样本，不代表任何行业真实现状。

---

## 二、文件夹结构

```
amazon-ah-monitor/
├─ 00_prompts/                     # 需求与提示词归档（预留，当前为空）
├─ 01_raw/
│  └─ store_health_raw.csv         # 原始数据表：40 店铺 × 90 天 = 3,600 行
├─ 02_sql/
│  ├─ rolling_alerts.sql           # 滚动指标：7 日均值 + 连续 3 天超限标记
│  ├─ risk_levels.sql              # 三级预警分级：红 > 橙 > 黄 > 绿
│  ├─ health.db                    # SQLite 数据库（store_health、rolling_alerts；已被 .gitignore 忽略）
│  ├─ alert_events.csv             # 滚动指标与超限标记明细（SQL 导出结果）
│  └─ risk_levels.csv              # 每店每日风险等级与触发原因（SQL 导出结果）
├─ 03_excel/
│  ├─ daily_dashboard.xlsx         # 日度看板：日预警清单 / 店铺健康快照 / 指标口径
│  └─ weekly_dashboard.xlsx        # 周度看板：周预警统计 / Top 风险店铺 / 趋势图
├─ 04_docs/
│  ├─ data_dictionary.md           # 字段含义与官方阈值口径
│  ├─ risk_rules.md                # 风险分级规则表（SQL 口径 + 处置动作）
│  ├─ sop.md                       # 每日巡检 / 每周复盘 / 升级机制 SOP
│  └─ weekly_report_template.md    # 风控周报模板
├─ 05_github/
│  └─ README.md                    # 项目说明（本文件）
└─ .gitignore                      # 忽略 02_sql/health.db 与 .DS_Store
```

**目录职责一览**

| 目录 | 职责 | 关键内容 |
|---|---|---|
| `00_prompts/` | 需求与提示词归档 | 预留空目录，git 不跟踪空目录 |
| `01_raw/` | 数据层 | 原始日度快照 CSV（唯一数据入口） |
| `02_sql/` | 分析层 | 建表 / 滚动指标 / 分级 SQL，SQLite 库与两份导出结果 |
| `03_excel/` | 呈现层 | 日度、周度两份 Excel 看板 |
| `04_docs/` | 文档层 | 数据字典、分级规则、SOP、周报模板 |
| `05_github/` | 仓库说明 | 本 README |

---

## 三、四个产出物

| # | 产出物 | 路径 | 说明 |
|---|---|---|---|
| 1 | **日度监控原始数据表** | `01_raw/store_health_raw.csv` | 40 店铺 × 90 天 = 3,600 行；字段为 `store_id`、`date`、`ahr`、`odr`、`late_shipment_rate`、`cancellation_rate`、`valid_tracking_rate`、`ip_complaints`。字段口径见 `04_docs/data_dictionary.md`。 |
| 2 | **SQL 分析库与三级预警结果** | `02_sql/health.db`<br>`02_sql/rolling_alerts.sql`、`02_sql/risk_levels.sql`<br>`02_sql/alert_events.csv`、`02_sql/risk_levels.csv` | `health.db` 含 `store_health`（3,600 行）与 `rolling_alerts`（3,600 行）；两份 SQL 生成滚动指标与风险等级；两份 CSV 为对应导出结果（每份 3,600 行）。 |
| 3 | **Excel 日 / 周双看板** | `03_excel/daily_dashboard.xlsx`<br>`03_excel/weekly_dashboard.xlsx` | 日看板：日预警清单、店铺健康快照、指标口径；周看板：周预警统计、Top 风险店铺、预警数量趋势图。 |
| 4 | **风控 SOP 文档体系** | `04_docs/sop.md`<br>（配套 `04_docs/risk_rules.md`、`04_docs/data_dictionary.md`、`04_docs/weekly_report_template.md`） | 每日 15 分钟巡检流程、每周 30 分钟复盘流程、三级处置动作清单、橙升红与重点监控名单升级机制。 |

---

## 四、预警分级速览

| 等级 | 判定条件（SQL 实现口径） | 处置时限 |
|---|---|---|
| **红色**（账户冻结风险） | AHR < 100 且当日 IP 投诉 ≥ 2；或 AHR 在 100–199 且当日 IP 投诉 ≥ 3 | 24 小时内闭环 |
| **橙色**（绩效指标违规） | ODR > 1%、迟发率 > 4%、取消率 > 2.5% 任一连续 3 天超限 | 48 小时内闭环 |
| **黄色**（接近红线预警） | VTR 连续 3 天 < 95%；或 ODR 7 日均值处于 0.8%–1% 临界区间 | 下一个工作日核查 |
| **绿色**（无风险命中） | 未命中以上任一条件 | 常规巡检 |

比率在 SQL 中统一按小数口径书写（1% = 0.01、4% = 0.04、2.5% = 0.025、95% = 0.95）；原始 CSV 中四个率字段为百分数口径，脚本内已除以 100 后再参与滚动均值计算。

---

## 五、快速开始（复现）

`02_sql/health.db` 为本地生成物，已在 `.gitignore` 中忽略，克隆仓库后可按以下两步由 CSV 重建（依赖 Python 3 标准库 `sqlite3`，无需安装第三方包）：

```bash
# 1) 由原始 CSV 重建 store_health 表，并生成滚动指标表 rolling_alerts
python - <<'PY'
import csv, sqlite3

con = sqlite3.connect("02_sql/health.db")
con.execute("""CREATE TABLE IF NOT EXISTS store_health (
    store_id TEXT, date TEXT, ahr INTEGER, odr REAL,
    late_shipment_rate REAL, cancellation_rate REAL,
    valid_tracking_rate REAL, ip_complaints INTEGER)""")
with open("01_raw/store_health_raw.csv", encoding="utf-8") as f:
    rows = list(csv.reader(f))[1:]
con.executemany("INSERT INTO store_health VALUES (?,?,?,?,?,?,?,?)", rows)
con.commit()
con.executescript(open("02_sql/rolling_alerts.sql", encoding="utf-8").read())
print("rolling_alerts:", con.execute("SELECT COUNT(*) FROM rolling_alerts").fetchone()[0])  # 3600
PY

# 2) 生成每店每日风险等级（输出 3,600 行，与 02_sql/risk_levels.csv 一致）
python - <<'PY'
import sqlite3

con = sqlite3.connect("02_sql/health.db")
rows = con.execute(open("02_sql/risk_levels.sql", encoding="utf-8").read()).fetchall()
print(len(rows), rows[:2])
PY
```

> 上述 Bash 写法可在 macOS / Linux / Git Bash 中直接执行；Windows PowerShell 可改用 `@'...'@ | python -` 的 here-string 形式。

---

## 六、文档索引

| 文档 | 内容 |
|---|---|
| `04_docs/data_dictionary.md` | 8 个字段的中文含义、官方口径 / 阈值与数据来源类型 |
| `04_docs/risk_rules.md` | 红 / 橙 / 黄分级规则表：触发条件（SQL 口径）、处置动作、责任人、响应时限 |
| `04_docs/sop.md` | 每日巡检（15 分钟）、每周复盘（30 分钟）、三级处置动作清单、升级机制 |
| `04_docs/weekly_report_template.md` | 风控周报模板：预警总览、Top 5 风险店铺、指标趋势、已闭环事项、下周跟进 |
