# 风险分级规则表

适用对象：amazon-ah-monitor 店铺账户健康日度监控，数据表 `store_health_raw`（店铺 × 日度快照，每店铺每日一行）。SQL 中比率字段按小数口径书写（1% = 0.01）；若以百分数存储，阈值相应替换为 1 / 4 / 2.5 / 95 / 0.8–1。

## 口径说明

- AHR（Account Health Rating，账户健康评级）：0–1000 分。
- ODR（Order Defect Rate，订单缺陷率）：滚动 60 天口径。
- 取消率（发货前取消率）：滚动 7 天口径。
- VTR（Valid Tracking Rate，有效追踪率）：滚动 30 天口径。
- “连续 N 天”：截至当日、最近 N 个日度快照全部满足条件（下表 SQL 以 `MIN(近 N 天)` 与阈值比较实现）；要求快照齐全，缺日按数据故障另行处理，不参与分级判定。
- 阈值口径与统计逻辑来源：Amazon Seller Central 公开页面及 Feedvisor 2026 行业公开资料。

## 预警分级规则

| 预警等级 | 触发条件（SQL 口径） | 对应处置动作 | 责任人 | 响应时限 |
|---|---|---|---|---|
| **红色** | `-- 作用域：date = CURRENT_DATE 当日快照`<br>`( ahr < 100 AND ip_complaints >= 2 )`<br>`OR ( ahr BETWEEN 100 AND 199 AND ip_complaints >= 3 )` | ① 立即下架高风险 ASIN<br>② 暂停相关自发货<br>③ 2 小时内拉应急群<br>④ 24 小时内提交 POA 初稿 | 账户健康负责人（主责）<br>运营经理（协同执行 ①②） | 下架 / 停发：立即<br>应急群：≤ 2 小时<br>POA 初稿：≤ 24 小时 |
| **橙色** | `-- 连续 3 天：近 3 个日度快照均超限`<br>`SELECT store_id FROM store_health_raw`<br>`WHERE date >= CURRENT_DATE - 2`<br>`GROUP BY store_id`<br>`HAVING ( MIN(odr) > 0.01`<br>`OR MIN(late_shipment_rate) > 0.04`<br>`OR MIN(cancellation_rate) > 0.025 )` | ① 48 小时内定位问题 ASIN / 物流商 / 批次<br>② 出具纠正措施<br>③ 通知运营主管 | 店铺运营专员<br>（升级对象：运营主管） | ≤ 48 小时（完成 ①–③） |
| **黄色** | `-- AVG(odr)：ODR 日度快照的滚动 7 天均值`<br>`SELECT store_id FROM store_health_raw`<br>`WHERE date >= CURRENT_DATE - 6`<br>`GROUP BY store_id`<br>`HAVING MIN(CASE WHEN date >= CURRENT_DATE - 2 THEN vtr END) < 0.95`<br>`OR ( AVG(odr) BETWEEN 0.008 AND 0.01`<br>`AND MIN(CASE WHEN date >= CURRENT_DATE - 2 THEN odr END) <= 0.01 )` | ① 下一个工作日核查追踪号上传和承运商表现<br>② 纳入周报跟踪 | 履约 / 物流专员 | 下一个工作日内完成核查<br>周报跟踪至指标达标 |
