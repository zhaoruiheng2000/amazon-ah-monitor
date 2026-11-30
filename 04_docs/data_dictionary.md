# store_health_raw.csv 数据字典

适用文件：`store_health_raw.csv` —— amazon-ah-monitor 店铺账户健康监控原始数据表，每店铺每日一行。各字段含义、官方口径与数据来源类型如下：

| 字段名 | 中文含义 | 官方口径 / 阈值（真实来源） | 本数据集来源类型 |
|---|---|---|---|
| `store_id` | 店铺唯一标识符 | —（标识字段，无官方阈值） | 合成分布，锚定上述官方阈值 |
| `date` | 数据日期（日度快照日，格式 YYYY-MM-DD） | —（时间字段，无官方阈值） | 合成分布，锚定上述官方阈值 |
| `ahr` | 账户健康评级（Account Health Rating，Amazon 对账户综合健康度的打分） | 0–1000 分制；≥200 健康（Healthy）；100–199 风险（At Risk）；<100 不健康（Critical）（Amazon Seller Central「账户状况」页 Account Health Rating 官方口径） | 合成分布，锚定上述官方阈值 |
| `odr` | 订单缺陷率（Order Defect Rate，含差评、A-to-Z 索赔、信用卡拒付的订单占比） | 官方目标 < 1%，超出将触发账户状况审查（Amazon Seller Central 订单缺陷率政策页） | 合成分布，锚定上述官方阈值 |
| `late_shipment_rate` | 迟发率（Late Shipment Rate，超过承诺发货时间才确认发货的订单占比） | 官方目标 < 4%（Amazon Seller Central 迟发率政策页） | 合成分布，锚定上述官方阈值 |
| `cancellation_rate` | 取消率（Pre-fulfillment Cancel Rate，发货前卖家主动取消的订单占比） | 官方目标 < 2.5%（Amazon Seller Central 预履行取消率政策页） | 合成分布，锚定上述官方阈值 |
| `vtr` | 有效追踪率（Valid Tracking Rate，携带可验证追踪号的 FBM 发货订单占比） | 官方目标 > 95%（Amazon Seller Central 有效追踪率政策页） | 合成分布，锚定上述官方阈值 |
| `ip_complaints` | 侵权投诉（收到的知识产权投诉计数） | 官方无固定百分比阈值，每一笔均计入政策合规违规并拉低 AHR，未处理可致下架/停用；对应官方字段 `receivedIntellectualPropertyComplaints`（Seller Central 账户状况页「Product Policy Compliance → Received Intellectual Property Complaints」板块，SP-API 卖家绩效报告同名字段） | 合成分布，锚定上述官方阈值 |

## 数据真实性声明

store_id、date 及各项指标的日度数值为按官方阈值锚定生成的合成数据；阈值口径和统计逻辑来自 Amazon Seller Central 公开页面及 Feedvisor 2026 行业公开资料。本数据集不包含任何真实卖家、真实订单或 PII。
