# 亚马逊账号健康监控与欧洲站合规台账

**项目代号**：`amazon-ah-monitor`　|　**子项目**：项目 A（账号健康监控）、项目 C（欧洲站合规管理）、项目 E（风控看板 PRD / 线框图，内嵌于项目 A）　|　**合规基准日**：2026-11-30

本仓库面向多主体、多店铺、多站点的亚马逊卖家，覆盖账号健康监控、欧洲站合规管理与风控产品化推演三条主线：

- **项目 A｜亚马逊账号健康度监控与三级预警看板**：以 40 个店铺 × 90 天的日度账户健康快照为样本，用 SQL 计算滚动指标与连续超限标记，按红 / 橙 / 黄 / 绿四级输出巡检清单、Excel 日 / 周看板和配套处置 SOP。
- **项目 C｜欧洲站六层合规台账、续期日历与政策影响分析**：以「主体 — 店铺 — 站点 — 品牌 — 资质 — 税号」六层结构管理英国 / 德国 / 法国 VAT、德国 EPR 包装（LUCID）、法国 EPR（UIN / PRO 合同）、德国 WEEE（ElektroG）、欧盟商标（EUTM）、马德里国际商标、欧代 / 英代，配套 90 / 30 / 7 天预警日历、全周期续期 SOP 与 GPSR 政策影响分析。
- **项目 E（内嵌于项目 A）｜风控看板 PRD / 线框图**：将账号健康风控运营实践抽象为 1 页 PRD（含规则配置、告警流转、指标口径、5 类角色 RBAC 权限、灰度验证方案）和 1 个单文件 HTML 线框图（预警列表 → 案件详情 → 处置动作 → 处置记录）。文件路径：`07_prd/01_doc/PRD.md` 和 `07_prd/02_wireframe/wireframe.html`。

> 本文档在仓库根目录 `README.md` 与 `05_github/README.md` 各存一份（内容一致，根目录副本用于 GitHub 首页展示）。文中路径均相对仓库根目录 `amazon-ah-monitor/`。

---

## 一、数据真实性声明

> **数据真实性声明**：项目 A 的日度指标和项目 C 的到期日为合成数据；项目 E 的 PRD 与线框图为产品化推演，不含真实后台数据或内部文档。阈值和续期规则来自 **Amazon Seller Central、HMRC、EUIPO、WIPO 公开页面**。台账中的主体、店铺、品牌、人名、税号、注册号及证据文件名均为虚构，仅用于演示，不可用于真实申报、法律意见或经营决策。

| 维度 | 说明 |
|---|---|
| **阈值与规则 —— 公开来源** | 项目 A 的账户健康阈值（ODR < 1%、迟发率 < 4%、取消率 < 2.5%、VTR > 95%、AHR 0–1000 分制等）锚定 **Amazon Seller Central** 公开页面；项目 C 的英国 VAT 门槛与申报周期参考 **HMRC**，欧盟商标续展窗口参考 **EUIPO**，马德里国际商标续展窗口参考 **WIPO** 公开页面。 |
| **项目 A 日度数值 —— 合成数据** | `01_raw/store_health_raw.csv` 中 40 个店铺 × 90 天的 AHR、ODR、迟发率、取消率、有效追踪率与侵权投诉数均为模拟生成，仅用于演示滚动统计与分级逻辑，不代表任何真实卖家。 |
| **项目 C 到期日 —— 合成数据** | `06_compliance/01_ledger/compliance_ledger.csv` 中的 15 个店铺、45 条资质记录及到期日均为合成样本，用于演示 90 / 30 / 7 天预警、续期与归档流程；不得据此判断真实资质状态或替代官方申报。 |
| **项目 E 产品化推演** | 项目 E 的 PRD 骨架和角色权限模型参考公开产品设计实践；Shopee 后台具体字段和页面布局为产品化推演，不涉及真实内部文档。 |
| **不含真实主体与个人信息** | 仓库不包含真实卖家、真实订单、真实绩效记录、真实税号或个人信息（PII）。`responsible_person` 仅为内部责任演示，不使用外部服务商作为责任人。 |
| **使用边界** | 预警结论与政策分析只对合成样本和演示场景有意义。真实店铺请以 Seller Central、税局、EPR / WEEE 主管机构及知识产权局的最新通知为准。 |

---

## 二、目录结构

```text
amazon-ah-monitor/
├─ 00_prompts/                              # 需求与提示词归档（预留）
├─ 01_raw/
│  └─ store_health_raw.csv                  # 项目 A：40 店铺 × 90 天 = 3,600 行
├─ 02_sql/
│  ├─ rolling_alerts.sql                    # 7 日滚动均值 + 连续 3 天超限标记
│  ├─ risk_levels.sql                       # 红 / 橙 / 黄 / 绿分级
│  ├─ alert_events.csv                      # 滚动指标与超限明细
│  ├─ risk_levels.csv                       # 每店每日风险等级与触发原因
│  └─ health.db                             # 本地 SQLite 生成物（.gitignore 忽略）
├─ 03_excel/
│  ├─ daily_dashboard.xlsx                  # 日度看板
│  └─ weekly_dashboard.xlsx                 # 周度看板
├─ 04_docs/
│  ├─ data_dictionary.md                    # 字段与阈值口径
│  ├─ risk_rules.md                         # 分级规则与处置动作
│  ├─ sop.md                                # 每日 / 每周巡检 SOP
│  └─ weekly_report_template.md             # 风控周报模板
├─ 05_github/
│  └─ README.md                             # 本说明
├─ 06_compliance/
│  ├─ 01_ledger/
│  │  ├─ compliance_ledger.csv              # 项目 C：六层合规台账（45 行 × 16 字段）
│  │  └─ generate_compliance_ledger.py      # 台账生成与校验脚本
│  ├─ 02_calendar/
│  │  ├─ compliance_calendar.md             # 90 / 30 / 7 天合规日历（文本版）
│  │  └─ compliance_calendar.xlsx           # 合规日历（Excel 版）
│  ├─ 03_sop/
│  │  ├─ ledger_template.md                 # 台账字段模板
│  │  └─ registration_renewal_archive_sop.md # 注册—认证—续期—归档 SOP
│  └─ 04_policy/
│     └─ policy_impact_analysis.md          # GPSR 与欧代 / 英代政策影响分析
├─ 07_prd/
│  ├─ 01_doc/
│  │  └─ PRD.md                             # 项目 E：风控看板 1 页 PRD
│  └─ 02_wireframe/
│     └─ wireframe.html                      # 项目 E：单文件 HTML 线框图（四页流转）
├─ .gitignore                               # 忽略 health.db、.DS_Store 等本地文件
└─ README.md                                # 与 05_github/README.md 同步
```

---

## 三、项目 A：账号健康监控

### 3.1 数据与口径

- **样本规模**：40 个店铺（S01–S40）× 90 天（2026-01-01 ～ 2026-03-31），共 3,600 条日度快照。
- **核心指标**：AHR（0–1000）、ODR、迟发率、发货前取消率、有效追踪率、侵权投诉数。
- **计算方式**：以店铺 × 日度数据为基础，在 SQL 中计算 7 日滚动均值，并标记连续 3 天超限；比率字段在 SQL 中统一换算为小数口径。

### 3.2 三级预警规则

| 等级 | 判定条件（SQL 实现口径） | 处置时限 |
|---|---|---|
| **红色**（账户冻结风险） | AHR < 100 且当日 IP 投诉 ≥ 2；或 AHR 在 100–199 且当日 IP 投诉 ≥ 3 | 24 小时内闭环 |
| **橙色**（绩效指标违规） | ODR > 1%、迟发率 > 4%、取消率 > 2.5% 任一连续 3 天超限 | 48 小时内闭环 |
| **黄色**（接近红线预警） | VTR 连续 3 天 < 95%；或 ODR 7 日均值处于 0.8%–1% 临界区间 | 下一个工作日核查 |
| **绿色**（无风险命中） | 未命中以上任一条件 | 常规巡检 |

### 3.3 主要产出

| 产出 | 路径 | 说明 |
|---|---|---|
| 原始数据表 | `01_raw/store_health_raw.csv` | 3,600 行日度快照，项目 A 的唯一数据入口 |
| SQL 分析库与结果 | `02_sql/` | `health.db` 为本地数据库；两份 SQL 生成滚动指标与风险等级；两份 CSV 为导出结果 |
| Excel 看板 | `03_excel/` | 日度预警清单、店铺健康快照、周度统计与趋势图 |
| 文档体系 | `04_docs/` | 数据字典、分级规则、巡检 SOP、周报模板 |

---

## 四、项目 C：欧洲站合规台账与政策分析

### 4.1 六层台账结构

`06_compliance/01_ledger/compliance_ledger.csv` 使用 16 个字段固定六层关系：

```text
主体（entity_id / entity_name）
  └─ 店铺（store_id）
       └─ 站点（marketplace）
            └─ 品牌（brand_name）
                 └─ 资质（qualification_type / qualification_identifier）
                      └─ 税号（tax_id）
```

同时记录 `issue_date`、`expiry_date`、`renewal_cycle_days`、`early_warning_days`、`responsible_person`、`status`、`evidence_file` 与 `notes`，形成可预警、可续期、可归档的证据链。

- **规模**：3 个主体、15 个店铺（S01–S15）、45 条资质记录，每个店铺 3 类资质。
- **覆盖的 9 类资质**：英国 VAT、德国 VAT、法国 VAT、德国 EPR 包装（LUCID）、法国 EPR（UIN / PRO 合同）、德国 WEEE（ElektroG）、欧盟商标（EUTM）、马德里国际商标、欧代 / 英代（拆分登记，共 8 行）。
- **状态枚举**：未开始 / 进行中 / 待确认 / 已闭环 / 已逾期。

### 4.2 续期与预警口径

| 资质 | 口径锚点 | 预警窗口 |
|---|---|---|
| 英国 VAT | 年度 / 季度申报周期；英国注册门槛 £90,000 | 年度 60 天 / 季度 30 天 |
| 德国 VAT | 月度申报，次月 10 日前 | 15 天 |
| 法国 VAT | 月度申报，次月 24 日前 | 15 天 |
| 德国 EPR 包装（LUCID） | 每年 5 月 15 日前申报上一年度包装量 | 90 天 |
| 法国 EPR（UIN / PRO 合同） | UIN 无到期日；PRO 合同一年一签，不续费于 12 月 31 日失效 | 60 天 |
| 德国 WEEE（ElektroG） | 注册长期有效，按年度维护销量与回收数据 | 60 天 |
| 欧盟商标（EUTM） | 有效期 10 年 | 180 天 |
| 马德里国际商标 | 有效期 10 年，最早可提前 6 个月续展 | 180 天 |
| 欧代 / 英代 | 协议一年一签，提前 45 天续费 | 45 天 |

合规日历按 **≤ 90 天黄色、≤ 30 天橙色、≤ 7 天红色、已过期红色加急** 动态升降级；任一资质在取得有效凭证并通过复核前，不得标记为「已闭环」。

### 4.3 主要产出

| 产出 | 路径 | 说明 |
|---|---|---|
| 六层合规台账 | `06_compliance/01_ledger/compliance_ledger.csv` | 45 行 × 16 字段，覆盖 S01–S15 与 9 类资质 |
| 台账生成脚本 | `06_compliance/01_ledger/generate_compliance_ledger.py` | 纯 Python 生成、校验并回读 CSV；可复现基准日预警分布 |
| 合规日历 | `06_compliance/02_calendar/` | 文本版与 Excel 版，按月列出 90 / 30 / 7 天到期事项与建议动作 |
| 全周期 SOP | `06_compliance/03_sop/` | 注册、认证、续期、归档四阶段流程；台账字段模板与证据命名规范 |
| 政策影响分析 | `06_compliance/04_policy/policy_impact_analysis.md` | 欧盟 GPSR 全面执法与欧代 / 英代核验强化的影响、行动清单和闭环判定 |

### 4.4 政策分析要点

`policy_impact_analysis.md` 聚焦欧盟《通用产品安全法规》（GPSR）进入全面严格执法阶段后，对非欧盟制造商欧代、英国站英代、平台资质校验、FBA 备货与产品标签一致性的影响，并将行动项直接挂接到台账的 `responsible_person`、`status`、`evidence_file` 与 `notes` 字段。

---

## 五、快速开始

```bash
# 项目 A：使用 01_raw 数据重建 SQLite 与滚动指标
python - <<'PY'
import csv, sqlite3
con = sqlite3.connect("02_sql/health.db")
con.execute("""CREATE TABLE IF NOT EXISTS store_health (
    store_id TEXT, date TEXT, ahr INTEGER, odr REAL,
    late_shipment_rate REAL, cancellation_rate REAL,
    valid_tracking_rate REAL, ip_complaints INTEGER)""")
with open("01_raw/store_health_raw.csv", encoding="utf-8") as f:
    con.executemany("INSERT INTO store_health VALUES (?,?,?,?,?,?,?,?)",
                    list(csv.reader(f))[1:])
con.commit()
con.executescript(open("02_sql/rolling_alerts.sql", encoding="utf-8").read())
print(con.execute("SELECT COUNT(*) FROM rolling_alerts").fetchone()[0])
PY

# 项目 C：重新生成并校验六层合规台账
python 06_compliance/01_ledger/generate_compliance_ledger.py
```

> `02_sql/health.db` 为本地生成物，已在 `.gitignore` 中忽略；克隆仓库后可按上述步骤由 CSV 与 SQL 重建。Windows PowerShell 可将 Bash here-doc 改写为 `@'...'@ | python -`。

---

## 六、文档索引

| 文档 | 内容 |
|---|---|
| `04_docs/data_dictionary.md` | 项目 A 的 8 个字段含义、官方口径 / 阈值与数据来源类型 |
| `04_docs/risk_rules.md` | 项目 A 红 / 橙 / 黄分级规则、处置动作、责任人与时限 |
| `04_docs/sop.md` | 项目 A 每日 15 分钟巡检、每周复盘与升级机制 |
| `04_docs/weekly_report_template.md` | 项目 A 风控周报模板 |
| `06_compliance/03_sop/ledger_template.md` | 项目 C 台账字段模板与填报说明 |
| `06_compliance/03_sop/registration_renewal_archive_sop.md` | 项目 C 注册—认证—续期—归档全周期 SOP |
| `06_compliance/04_policy/policy_impact_analysis.md` | GPSR 与欧代 / 英代政策影响分析、内部行动清单 |
| `07_prd/01_doc/PRD.md` | 项目 E：规则配置、告警流转、指标口径、5 类角色 RBAC、灰度验证方案 |
| `07_prd/02_wireframe/wireframe.html` | 项目 E：预警列表 → 案件详情 → 处置动作 → 处置记录四页线框图 |
