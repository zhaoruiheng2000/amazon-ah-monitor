#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""生成 Amazon 六层合规台账：15 个店铺 x 3 类资质 = 45 行。

字段层：主体 - 店铺 - 站点 - 品牌 - 资质 - 税号。
基准日期：2026-11-30（到期预警与逾期状态均以此日计算）。
"""

from __future__ import annotations

import csv
from collections import Counter, defaultdict
from datetime import date
from pathlib import Path

TODAY = date(2026, 11, 30)
OUT_PATH = Path(__file__).resolve().parent / "compliance_ledger.csv"
PROJECT_ROOT = Path(__file__).resolve().parents[2]

HEADER = [
    "entity_id",
    "entity_name",
    "store_id",
    "marketplace",
    "brand_name",
    "qualification_type",
    "qualification_identifier",
    "tax_id",
    "issue_date",
    "expiry_date",
    "renewal_cycle_days",
    "early_warning_days",
    "responsible_person",
    "status",
    "evidence_file",
    "notes",
]

STATUS_ENUM = {"未开始", "进行中", "待确认", "已闭环", "已逾期"}

ENTITIES = {
    "E01": "深圳岚序跨境电子商务有限公司",
    "E02": "岚序（香港）国际贸易有限公司",
    "E03": "LANSYU GLOBAL TRADING LIMITED",
}

STORE_ENTITY = {
    **{f"S{i:02d}": "E01" for i in range(1, 6)},
    **{f"S{i:02d}": "E02" for i in range(6, 11)},
    **{f"S{i:02d}": "E03" for i in range(11, 16)},
}

STORE_BRAND = {
    "S01": "AURELIS", "S02": "AURELIS", "S03": "AURELIS",
    "S04": "NORVANE", "S05": "NORVANE", "S06": "NORVANE",
    "S07": "LUMECRAFT", "S08": "LUMECRAFT", "S09": "LUMECRAFT",
    "S10": "VERDANTIA", "S11": "VERDANTIA", "S12": "VERDANTIA",
    "S13": "KIVANO", "S14": "KIVANO", "S15": "KIVANO",
}

# 每个主体在三个市场的税务登记号（虚构，仅供台账演示）。
TAX_IDS = {
    "E01": {
        "GB": "GB372814956",
        "DE": "DE328764915",
        "FR": "FR42837194625",
    },
    "E02": {
        "GB": "GB518403627",
        "DE": "DE291675408",
        "FR": "FR37902458613",
    },
    "E03": {
        "GB": "GB764219583",
        "DE": "DE417582309",
        "FR": "FR29781365240",
    },
}

MARKET_TAX_COUNTRY = {
    "amazon.co.uk": "GB",
    "amazon.de": "DE",
    "amazon.fr": "FR",
}

EVIDENCE_CODE = {
    "英国 VAT": "VAT_GB",
    "德国 VAT": "VAT_DE",
    "法国 VAT": "VAT_FR",
    "德国 EPR 包装（LUCID）": "LUCID",
    "法国 EPR（UIN / PRO 合同）": "EPR_FR",
    "德国 WEEE（ElektroG）": "WEEE_DE",
    "欧盟商标（EUTM）": "EUTM",
    "马德里国际商标": "MADRID",
    "欧代": "EU_AR",
    "英代": "UK_AR",
}

CORE_TYPES = [
    "英国 VAT",
    "德国 VAT",
    "法国 VAT",
    "德国 EPR 包装（LUCID）",
    "法国 EPR（UIN / PRO 合同）",
    "德国 WEEE（ElektroG）",
    "欧盟商标（EUTM）",
    "马德里国际商标",
]

# 字段顺序：store_id, marketplace, qualification_type, qualification_identifier,
# issue_date, expiry_date, renewal_cycle_days, early_warning_days,
# responsible_person, status, notes
RAW_ROWS = [
    # ---------------- S01 ----------------
    ("S01", "amazon.co.uk", "英国 VAT", "GB372814956",
     "2026-01-31", "2027-01-31", 365, 60, "张三", "已闭环",
     "年度申报；英国注册门槛 £90,000；2026 年度申报已闭环，下一周期按到期日前 60 天复核。"),
    ("S01", "amazon.de", "欧盟商标（EUTM）", "EUTM 019284736",
     "2019-06-18", "2029-06-18", 3650, 180, "张三", "已闭环",
     "欧盟商标有效期 10 年；覆盖欧盟全部站点，主站 amazon.de；到期前 6 个月启动续展。"),
    ("S01", "amazon.de", "欧代", "EU-AR-2026-018",
     "2025-12-06", "2026-12-06", 365, 45, "张三", "待确认",
     "欧代协议一年一签；提前 45 天续费；授权覆盖德国站，当前等待续签确认。"),

    # ---------------- S02 ----------------
    ("S02", "amazon.de", "德国 VAT", "DE291675408",
     "2019-09-12", "2026-12-10", 30, 15, "李四", "待确认",
     "德国 VAT 月度申报，次月 10 日前；11 月申报数据待确认，到期日为 2026-12-10。"),
    ("S02", "amazon.de", "德国 EPR 包装（LUCID）", "DE-LUCID-318764920571",
     "2022-02-14", "2027-05-15", 365, 90, "李四", "已闭环",
     "德国 EPR 包装（LUCID）：每年 5 月 15 日前申报上一年度包装量；2026 年申报已闭环，下一周期按年度监控。"),
    ("S02", "amazon.co.uk", "英代", "UK-AR-2026-024",
     "2026-01-10", "2027-01-10", 365, 45, "李四", "待确认",
     "英代协议一年一签；提前 45 天续费；授权覆盖英国站，当前已进入续签确认窗口。"),

    # ---------------- S03 ----------------
    ("S03", "amazon.fr", "法国 VAT", "FR42837194625",
     "2019-10-03", "2026-12-24", 30, 15, "王芳", "待确认",
     "法国 VAT 月度申报，次月 24 日前；11 月申报待确认，到期日为 2026-12-24。"),
    ("S03", "amazon.fr", "法国 EPR（UIN / PRO 合同）", "UIN FR231847569 / PRO FR-PRO-2026-0412",
     "2021-11-15", "2026-12-31", 365, 60, "王芳", "待确认",
     "法国 EPR：UIN 本身无到期日；PRO 合同一年一签，不续费于 12 月 31 日失效。当前 PRO 合同续签待确认。"),
    ("S03", "amazon.fr", "欧盟商标（EUTM）", "EUTM 018765412",
     "2016-12-04", "2026-12-04", 3650, 180, "王芳", "待确认",
     "欧盟商标有效期 10 年；覆盖欧盟全部站点，主站 amazon.fr；最早可提前 6 个月续展，当前距到期 4 天，需立即确认。"),

    # ---------------- S04 ----------------
    ("S04", "amazon.co.uk", "英国 VAT", "GB372814956",
     "2020-04-01", "2026-12-14", 90, 30, "赵敏", "进行中",
     "季度申报；英国注册门槛 £90,000；Q4 申报正在整理，到期日为 2026-12-14。"),
    ("S04", "amazon.de", "德国 WEEE（ElektroG）", "WEEE-Reg.-Nr. DE 76421903",
     "2021-01-20", "2027-06-30", 365, 60, "赵敏", "已闭环",
     "德国 WEEE（ElektroG）：注册长期有效，按年度维护销量与回收数据；WEEE-Reg.-Nr. DE 76421903 已核验。"),
    ("S04", "amazon.co.uk", "马德里国际商标", "IR 1652438",
     "2017-02-20", "2027-02-20", 3650, 180, "赵敏", "进行中",
     "马德里国际商标，有效期 10 年；指定英国及欧盟；最早可提前 6 个月续展，预警窗口 180 天。"),

    # ---------------- S05 ----------------
    ("S05", "amazon.de", "德国 VAT", "DE291675408",
     "2020-02-20", "2027-01-10", 30, 15, "陈晨", "已闭环",
     "德国 VAT 月度申报，次月 10 日前；11 月申报已提交，下一申报到期日为 2027-01-10。"),
    ("S05", "amazon.de", "德国 EPR 包装（LUCID）", "DE-LUCID-291047635820",
     "2021-07-01", "2027-05-15", 365, 90, "陈晨", "已闭环",
     "德国 EPR 包装（LUCID）：每年 5 月 15 日前申报上一年度包装量；当前年度申报已闭环。"),
    ("S05", "amazon.co.uk", "英代", "UK-AR-2026-031",
     "2026-02-28", "2027-02-28", 365, 45, "陈晨", "已闭环",
     "英代协议一年一签；提前 45 天续费；授权覆盖英国站，当前授权有效，续签尚未启动。"),

    # ---------------- S06 ----------------
    ("S06", "amazon.fr", "法国 VAT", "FR37902458613",
     "2020-07-15", "2027-01-24", 30, 15, "刘洋", "已闭环",
     "法国 VAT 月度申报，次月 24 日前；11 月申报已提交，下一申报到期日为 2027-01-24。"),
    ("S06", "amazon.fr", "法国 EPR（UIN / PRO 合同）", "UIN FR884215603 / PRO FR-PRO-2026-0518",
     "2022-03-18", "2026-12-31", 365, 60, "刘洋", "待确认",
     "法国 EPR：UIN 本身无到期日；PRO 合同一年一签，不续费于 12 月 31 日失效。当前 PRO 合同续签待确认。"),
    ("S06", "amazon.de", "欧盟商标（EUTM）", "EUTM 019103488",
     "2021-03-22", "2031-03-22", 3650, 180, "刘洋", "已闭环",
     "欧盟商标有效期 10 年；覆盖欧盟全部站点，主站 amazon.de；到期前 6 个月启动续展。"),

    # ---------------- S07 ----------------
    ("S07", "amazon.co.uk", "英国 VAT", "GB518403627",
     "2021-09-01", "2027-02-28", 90, 30, "孙悦", "已闭环",
     "季度申报；英国注册门槛 £90,000；本期申报已闭环，下一季度申报截止日为 2027-02-28。"),
    ("S07", "amazon.de", "德国 WEEE（ElektroG）", "WEEE-Reg.-Nr. DE 58104726",
     "2022-09-14", "2027-03-31", 365, 60, "孙悦", "已闭环",
     "德国 WEEE（ElektroG）：注册长期有效，按年度维护销量与回收数据；当前年度数据已核验。"),
    ("S07", "amazon.de", "欧代", "EU-AR-2026-027",
     "2025-12-18", "2026-12-18", 365, 45, "孙悦", "待确认",
     "欧代协议一年一签；提前 45 天续费；授权覆盖德国站，当前等待续签确认。"),

    # ---------------- S08 ----------------
    ("S08", "amazon.de", "德国 VAT", "DE291675408",
     "2021-05-06", "2026-12-10", 30, 15, "周宁", "进行中",
     "德国 VAT 月度申报，次月 10 日前；11 月申报正在整理，到期日为 2026-12-10。"),
    ("S08", "amazon.de", "德国 EPR 包装（LUCID）", "DE-LUCID-407192638510",
     "2023-01-09", "2027-05-15", 365, 90, "周宁", "已闭环",
     "德国 EPR 包装（LUCID）：每年 5 月 15 日前申报上一年度包装量；年度申报已闭环。"),
    ("S08", "amazon.de", "马德里国际商标", "IR 1784305",
     "2020-07-11", "2030-07-11", 3650, 180, "周宁", "已闭环",
     "马德里国际商标，有效期 10 年；指定欧盟；最早可提前 6 个月续展，预警窗口 180 天。"),

    # ---------------- S09 ----------------
    ("S09", "amazon.fr", "法国 VAT", "FR37902458613",
     "2021-02-25", "2026-12-24", 30, 15, "张三", "进行中",
     "法国 VAT 月度申报，次月 24 日前；11 月申报正在复核，到期日为 2026-12-24。"),
    ("S09", "amazon.fr", "法国 EPR（UIN / PRO 合同）", "UIN FR905317824 / PRO FR-PRO-2026-0630",
     "2020-09-01", "2027-12-31", 365, 60, "张三", "已闭环",
     "法国 EPR：UIN 本身无到期日；PRO 合同一年一签，不续费于 12 月 31 日失效。当前年度 PRO 合同有效。"),
    ("S09", "amazon.co.uk", "英代", "UK-AR-2026-038",
     "2026-03-15", "2027-03-15", 365, 45, "张三", "已闭环",
     "英代协议一年一签；提前 45 天续费；授权覆盖英国站，当前授权有效。"),

    # ---------------- S10 ----------------
    ("S10", "amazon.co.uk", "英国 VAT", "GB518403627",
     "2026-03-15", "2027-03-15", 365, 60, "李四", "已闭环",
     "年度申报；英国注册门槛 £90,000；本年度申报已闭环，下一周期按到期日前 60 天复核。"),
    ("S10", "amazon.fr", "欧盟商标（EUTM）", "EUTM 018552907",
     "2016-10-30", "2026-10-30", 3650, 180, "李四", "已逾期",
     "欧盟商标有效期 10 年；该商标已于 2026-10-30 到期，未完成续展，现处于 EUIPO 6 个月宽限期，需立即补办。"),
    ("S10", "amazon.de", "欧代", "EU-AR-2025-044",
     "2026-01-20", "2027-01-20", 365, 45, "李四", "已闭环",
     "欧代协议一年一签；提前 45 天续费；授权覆盖德国站，当前授权有效，距预警窗口尚余 6 天。"),

    # ---------------- S11 ----------------
    ("S11", "amazon.de", "德国 VAT", "DE417582309",
     "2022-11-18", "2027-01-10", 30, 15, "王芳", "已闭环",
     "德国 VAT 月度申报，次月 10 日前；11 月申报已提交，下一申报到期日为 2027-01-10。"),
    ("S11", "amazon.de", "德国 WEEE（ElektroG）", "WEEE-Reg.-Nr. DE 41758209",
     "2023-04-11", "2027-12-31", 365, 60, "王芳", "未开始",
     "德国 WEEE（ElektroG）：注册长期有效，按年度维护销量与回收数据；2027 年度数据申报尚未启动。"),
    ("S11", "amazon.fr", "马德里国际商标", "IR 1839072",
     "2022-05-08", "2032-05-08", 3650, 180, "王芳", "已闭环",
     "马德里国际商标，有效期 10 年；指定欧盟及英国；最早可提前 6 个月续展，预警窗口 180 天。"),

    # ---------------- S12 ----------------
    ("S12", "amazon.fr", "法国 VAT", "FR29781365240",
     "2022-08-08", "2027-01-24", 30, 15, "赵敏", "已闭环",
     "法国 VAT 月度申报，次月 24 日前；11 月申报已提交，下一申报到期日为 2027-01-24。"),
    ("S12", "amazon.fr", "法国 EPR（UIN / PRO 合同）", "UIN FR447201986 / PRO FR-PRO-2026-0725",
     "2023-05-26", "2026-12-31", 365, 60, "赵敏", "进行中",
     "法国 EPR：UIN 本身无到期日；PRO 合同一年一签，不续费于 12 月 31 日失效。当前 PRO 合同续签进行中。"),
    ("S12", "amazon.co.uk", "英代", "UK-AR-2026-045",
     "2025-12-29", "2026-12-29", 365, 45, "赵敏", "待确认",
     "英代协议一年一签；提前 45 天续费；授权覆盖英国站，当前距到期 29 天，续签待确认。"),

    # ---------------- S13 ----------------
    ("S13", "amazon.co.uk", "英国 VAT", "GB764219583",
     "2022-06-15", "2027-01-13", 90, 30, "陈晨", "进行中",
     "季度申报；英国注册门槛 £90,000；Q4 申报正在准备，到期日为 2027-01-13。"),
    ("S13", "amazon.de", "欧盟商标（EUTM）", "EUTM 017984320",
     "2017-01-15", "2027-01-15", 3650, 180, "陈晨", "进行中",
     "欧盟商标有效期 10 年；覆盖欧盟全部站点，主站 amazon.de；已进入提前 6 个月续展窗口。"),
    ("S13", "amazon.co.uk", "马德里国际商标", "IR 1712659",
     "2018-09-30", "2028-09-30", 3650, 180, "陈晨", "已闭环",
     "马德里国际商标，有效期 10 年；指定英国及欧盟；最早可提前 6 个月续展，预警窗口 180 天。"),

    # ---------------- S14 ----------------
    ("S14", "amazon.de", "德国 VAT", "DE417582309",
     "2023-03-09", "2026-12-10", 30, 15, "刘洋", "进行中",
     "德国 VAT 月度申报，次月 10 日前；11 月申报正在整理，到期日为 2026-12-10。"),
    ("S14", "amazon.de", "德国 EPR 包装（LUCID）", "DE-LUCID-528604173912",
     "2024-04-22", "2027-05-15", 365, 90, "刘洋", "已闭环",
     "德国 EPR 包装（LUCID）：每年 5 月 15 日前申报上一年度包装量；2026 年申报已闭环。"),
    ("S14", "amazon.de", "欧代", "EU-AR-2026-052",
     "2026-01-20", "2027-01-20", 365, 45, "刘洋", "已闭环",
     "欧代协议一年一签；提前 45 天续费；授权覆盖德国站，当前授权有效，距预警窗口尚余 6 天。"),

    # ---------------- S15 ----------------
    ("S15", "amazon.fr", "法国 VAT", "FR29781365240",
     "2023-06-19", "2026-12-24", 30, 15, "孙悦", "待确认",
     "法国 VAT 月度申报，次月 24 日前；11 月申报数据待确认，到期日为 2026-12-24。"),
    ("S15", "amazon.fr", "法国 EPR（UIN / PRO 合同）", "UIN FR639842017 / PRO FR-PRO-2026-0811",
     "2024-10-08", "2027-12-31", 365, 60, "孙悦", "未开始",
     "法国 EPR：UIN 本身无到期日；PRO 合同一年一签，不续费于 12 月 31 日失效。2027 年度续签尚未启动。"),
    ("S15", "amazon.fr", "欧盟商标（EUTM）", "EUTM 019376204",
     "2023-09-09", "2033-09-09", 3650, 180, "孙悦", "已闭环",
     "欧盟商标有效期 10 年；覆盖欧盟全部站点，主站 amazon.fr；到期前 6 个月启动续展。"),
]


def add_years(value: date, years: int) -> date:
    """Return the same calendar date N years later (supports 29 Feb fallback)."""
    try:
        return value.replace(year=value.year + years)
    except ValueError:
        return value.replace(year=value.year + years, day=28)


def build_rows() -> list[dict[str, object]]:
    records: list[dict[str, object]] = []
    for raw in RAW_ROWS:
        (store_id, marketplace, qualification_type, qualification_identifier,
         issue_text, expiry_text, renewal_cycle_days, early_warning_days,
         responsible_person, status, notes) = raw

        entity_id = STORE_ENTITY[store_id]
        issue_date = date.fromisoformat(issue_text)
        expiry_date = date.fromisoformat(expiry_text)

        records.append({
            "entity_id": entity_id,
            "entity_name": ENTITIES[entity_id],
            "store_id": store_id,
            "marketplace": marketplace,
            "brand_name": STORE_BRAND[store_id],
            "qualification_type": qualification_type,
            "qualification_identifier": qualification_identifier,
            "tax_id": TAX_IDS[entity_id][MARKET_TAX_COUNTRY[marketplace]],
            "issue_date": issue_date,
            "expiry_date": expiry_date,
            "renewal_cycle_days": renewal_cycle_days,
            "early_warning_days": early_warning_days,
            "responsible_person": responsible_person,
            "status": status,
            "evidence_file": f"{store_id}_{EVIDENCE_CODE[qualification_type]}_{expiry_date.year}.pdf",
            "notes": notes,
        })

    # 输出时按店铺编号排序，店铺内保持人工编排的资质顺序。
    records.sort(key=lambda row: str(row["store_id"]))
    return records


def validate(records: list[dict[str, object]]) -> None:
    assert len(records) == 45, f"总行数应为 45，实际为 {len(records)}"
    assert 40 <= len(records) <= 50
    assert set(records[0]) == set(HEADER)

    for row in records:
        missing = [key for key in HEADER if row[key] is None or str(row[key]).strip() == ""]
        assert not missing, f"{row['store_id']} 缺字段: {missing}"
        assert row["status"] in STATUS_ENUM
        assert isinstance(row["renewal_cycle_days"], int) and row["renewal_cycle_days"] > 0
        assert isinstance(row["early_warning_days"], int) and row["early_warning_days"] > 0
        assert row["early_warning_days"] <= row["renewal_cycle_days"]
        assert row["expiry_date"] > row["issue_date"], row["qualification_identifier"]
        assert row["tax_id"].startswith({"amazon.co.uk": "GB", "amazon.de": "DE",
                                        "amazon.fr": "FR"}[row["marketplace"]])

    stores = sorted({row["store_id"] for row in records})
    assert stores == [f"S{i:02d}" for i in range(1, 16)], stores
    per_store = defaultdict(list)
    for row in records:
        per_store[row["store_id"]].append(row)
    for store in stores:
        assert len(per_store[store]) >= 2
        assert len({row["qualification_type"] for row in per_store[store]}) >= 2

    # 同一主体在同一国家共用 VAT 号，因此 VAT 资质标识允许跨店铺重复；
    # 其余资质标识必须唯一。证据文件必须按店铺一一对应。
    non_vat_identifiers = [
        row["qualification_identifier"] for row in records
        if row["qualification_type"] not in {"英国 VAT", "德国 VAT", "法国 VAT"}
    ]
    assert len(set(non_vat_identifiers)) == len(non_vat_identifiers)
    assert len({row["evidence_file"] for row in records}) == len(records)

    counts = Counter(row["qualification_type"] for row in records)
    for qualification_type in CORE_TYPES:
        assert counts[qualification_type] >= 2, (qualification_type, counts[qualification_type])
    assert counts["欧代"] >= 2 and counts["英代"] >= 2
    assert counts["欧代"] + counts["英代"] >= 4

    for row in records:
        qtype = row["qualification_type"]
        notes = str(row["notes"])
        expiry = row["expiry_date"]
        issue = row["issue_date"]

        if qtype == "英国 VAT":
            assert row["renewal_cycle_days"] in {90, 365}
            assert "£90,000" in notes
        elif qtype == "德国 VAT":
            assert row["renewal_cycle_days"] == 30
            assert "月度申报" in notes and "次月 10 日前" in notes
        elif qtype == "法国 VAT":
            assert row["renewal_cycle_days"] == 30
            assert "月度申报" in notes and "次月 24 日前" in notes
        elif qtype == "德国 EPR 包装（LUCID）":
            assert row["renewal_cycle_days"] == 365
            assert (expiry.month, expiry.day) == (5, 15), expiry
            assert "每年 5 月 15 日前申报上一年度包装量" in notes
        elif qtype == "法国 EPR（UIN / PRO 合同）":
            assert row["renewal_cycle_days"] == 365
            assert expiry in {date(2026, 12, 31), date(2027, 12, 31)}, expiry
            assert "UIN 本身无到期日" in notes
            assert "PRO 合同一年一签" in notes and "12 月 31 日失效" in notes
        elif qtype == "德国 WEEE（ElektroG）":
            assert row["renewal_cycle_days"] == 365
            assert "ElektroG" in notes
        elif qtype == "欧盟商标（EUTM）":
            assert row["renewal_cycle_days"] == 3650
            assert add_years(issue, 10) == expiry
            assert 2026 <= expiry.year <= 2036
            assert "有效期 10 年" in notes
        elif qtype == "马德里国际商标":
            assert row["renewal_cycle_days"] == 3650
            assert row["early_warning_days"] == 180
            assert add_years(issue, 10) == expiry
            assert "最早可提前 6 个月续展" in notes
        elif qtype in {"欧代", "英代"}:
            assert row["renewal_cycle_days"] == 365
            assert row["early_warning_days"] == 45
        else:
            raise AssertionError(f"未知资质类型: {qtype}")

    # 到期日与状态：所有早于基准日的资质必须标为“已逾期”，反之不得标逾期。
    expired = [row for row in records if row["expiry_date"] < TODAY]
    assert expired, "至少需要 1 项已过期资质"
    assert all(row["status"] == "已逾期" for row in expired)
    assert all(row["status"] != "已逾期" for row in records if row["expiry_date"] >= TODAY)

    def days_until(row: dict[str, object]) -> int:
        return (row["expiry_date"] - TODAY).days

    within_7 = [row for row in records if 0 < days_until(row) <= 7]
    within_30 = [row for row in records if 0 < days_until(row) <= 30]
    within_90 = [row for row in records if 0 < days_until(row) <= 90]
    assert len(within_7) >= 1
    assert len(within_30) >= 2
    assert len(within_90) >= 3
    assert len(expired) >= 1


def write_csv(records: list[dict[str, object]]) -> None:
    OUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    with OUT_PATH.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=HEADER, lineterminator="\n")
        writer.writeheader()
        for row in records:
            writer.writerow({key: row[key] for key in HEADER})


def read_back() -> list[list[str]]:
    with OUT_PATH.open("r", encoding="utf-8", newline="") as handle:
        reader = csv.reader(handle)
        header = next(reader)
        rows = list(reader)
    assert header == HEADER, header
    assert len(rows) == 45, len(rows)
    assert all(len(row) == len(HEADER) for row in rows)
    assert all(all(cell.strip() for cell in row) for row in rows)
    return rows


def main() -> None:
    records = build_rows()
    validate(records)
    write_csv(records)
    csv_rows = read_back()

    counts = Counter(str(row["qualification_type"]) for row in records)
    within_7 = [row for row in records if 0 < (row["expiry_date"] - TODAY).days <= 7]
    within_30 = [row for row in records if 0 < (row["expiry_date"] - TODAY).days <= 30]
    within_90 = [row for row in records if 0 < (row["expiry_date"] - TODAY).days <= 90]
    expired = [row for row in records if row["expiry_date"] < TODAY]

    print("前 8 行（CSV 原始内容，含表头）:")
    with OUT_PATH.open("r", encoding="utf-8", newline="") as handle:
        for number, line in enumerate(handle):
            if number > 8:
                break
            print(f"{number:02d}  {line.rstrip()}")
    print(f"\n总行数: {len(csv_rows)}")
    print(f"店铺数: {len({row['store_id'] for row in records})}（S01–S15，每个店铺 3 类资质）")
    print(f"主体数: {len({row['entity_id'] for row in records})}")
    print("\n资质类型覆盖（9 类，欧代/英代拆分统计）:")
    for qualification_type in CORE_TYPES:
        print(f"- {qualification_type}: {counts[qualification_type]} 行")
    print(f"- 欧代: {counts['欧代']} 行")
    print(f"- 英代: {counts['英代']} 行（欧代+英代共 {counts['欧代'] + counts['英代']} 行）")
    print("\n到期分布（基准日 2026-11-30）:")
    print(f"- 未来 7 天内: {len(within_7)} 项")
    print(f"- 未来 30 天内: {len(within_30)} 项")
    print(f"- 未来 90 天内: {len(within_90)} 项")
    print(f"- 已过期（已逾期）: {len(expired)} 项")
    print("\n文件已保存到: 06_compliance/01_ledger/compliance_ledger.csv")
    print(f"绝对路径: {OUT_PATH}")


if __name__ == "__main__":
    main()
