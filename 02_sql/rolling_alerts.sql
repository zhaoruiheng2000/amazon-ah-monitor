-- rolling_alerts.sql
-- 输入：store_health（由 01_raw/store_health_raw.csv 导入）
-- 输出：物化表 rolling_alerts + 用于导出 alert_events.csv 的结果集
--
-- 口径说明：
--   01_raw 中四个率字段使用百分数口径（0.34 表示 0.34%，98.96 表示 98.96%）。
--   本任务给定的阈值是小数口径（0.01 = 1%，0.04 = 4%，0.025 = 2.5%，
--   0.95 = 95%），因此计算前统一除以 100.0，使滚动均值与阈值同口径。
--   7 日窗口最多取当前行及前 6 行；每个店铺前 6 天按已有行计算。
--   3 日违规必须凑满 3 行，因此每个店铺前 2 天的 breach 标记固定为 0。

DROP TABLE IF EXISTS rolling_alerts;

CREATE TABLE rolling_alerts AS
WITH base AS (
    SELECT
        store_id,
        date,
        ahr,
        ip_complaints,
        odr / 100.0                  AS odr,
        late_shipment_rate / 100.0   AS lsr,
        cancellation_rate / 100.0    AS cr,
        valid_tracking_rate / 100.0  AS vtr
    FROM store_health
),
metrics AS (
    SELECT
        store_id,
        date,
        ahr,
        ip_complaints,
        AVG(odr) OVER w7 AS odr_7d_avg,
        AVG(lsr) OVER w7 AS lsr_7d_avg,
        AVG(cr)  OVER w7 AS cr_7d_avg,
        AVG(vtr) OVER w7 AS vtr_7d_avg,
        CASE
            WHEN COUNT(*) OVER w3 = 3
             AND MIN(CASE WHEN odr > 0.01 THEN 1 ELSE 0 END) OVER w3 = 1
            THEN 1 ELSE 0
        END AS odr_breach_3d,
        CASE
            WHEN COUNT(*) OVER w3 = 3
             AND MIN(CASE WHEN lsr > 0.04 THEN 1 ELSE 0 END) OVER w3 = 1
            THEN 1 ELSE 0
        END AS lsr_breach_3d,
        CASE
            WHEN COUNT(*) OVER w3 = 3
             AND MIN(CASE WHEN cr > 0.025 THEN 1 ELSE 0 END) OVER w3 = 1
            THEN 1 ELSE 0
        END AS cr_breach_3d,
        CASE
            WHEN COUNT(*) OVER w3 = 3
             AND MIN(CASE WHEN vtr < 0.95 THEN 1 ELSE 0 END) OVER w3 = 1
            THEN 1 ELSE 0
        END AS vtr_breach_3d
    FROM base
    WINDOW
        w7 AS (PARTITION BY store_id ORDER BY date
               ROWS BETWEEN 6 PRECEDING AND CURRENT ROW),
        w3 AS (PARTITION BY store_id ORDER BY date
               ROWS BETWEEN 2 PRECEDING AND CURRENT ROW)
)
SELECT
    store_id,
    date,
    odr_7d_avg,
    lsr_7d_avg,
    cr_7d_avg,
    vtr_7d_avg,
    odr_breach_3d,
    lsr_breach_3d,
    cr_breach_3d,
    vtr_breach_3d,
    ip_complaints,
    ahr
FROM metrics
ORDER BY store_id, date;

-- 导出结果：均值保留 6 位小数；阈值判断在上方使用未舍入值完成。
SELECT
    store_id,
    date,
    ROUND(odr_7d_avg, 6) AS odr_7d_avg,
    ROUND(lsr_7d_avg, 6) AS lsr_7d_avg,
    ROUND(cr_7d_avg, 6)  AS cr_7d_avg,
    ROUND(vtr_7d_avg, 6) AS vtr_7d_avg,
    odr_breach_3d,
    lsr_breach_3d,
    cr_breach_3d,
    vtr_breach_3d,
    ip_complaints,
    ahr
FROM rolling_alerts
ORDER BY store_id, date;
