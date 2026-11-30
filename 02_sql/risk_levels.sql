-- risk_levels.sql
-- 输入：rolling_alerts（由 rolling_alerts.sql 生成）
-- 输出：store_id, date, risk_level, trigger_reason
-- 风险优先级：红色 > 橙色 > 黄色 > 绿色
-- 红色：AHR < 100 且 IP 投诉 >= 2；或 AHR 在 100-199 且 IP 投诉 >= 3
-- 橙色：ODR / 迟发率 / 取消率任一连续 3 天超阈值
-- 黄色：VTR 连续 3 天低于 95%，或 ODR 7 日均值处于 (0.008, 0.01)

WITH flagged AS (
    SELECT
        store_id,
        date,
        ahr,
        ip_complaints,
        odr_7d_avg,
        odr_breach_3d,
        lsr_breach_3d,
        cr_breach_3d,
        vtr_breach_3d,
        (ahr < 100 AND ip_complaints >= 2)                    AS red_low_ahr,
        (ahr BETWEEN 100 AND 199 AND ip_complaints >= 3)      AS red_mid_ahr,
        (odr_breach_3d = 1 OR lsr_breach_3d = 1
         OR cr_breach_3d = 1)                                 AS orange_hit,
        (vtr_breach_3d = 1
         OR (odr_7d_avg > 0.008 AND odr_7d_avg < 0.01))       AS yellow_hit
    FROM rolling_alerts
),
classified AS (
    SELECT
        store_id,
        date,
        CASE
            WHEN red_low_ahr OR red_mid_ahr THEN '红色'
            WHEN orange_hit                   THEN '橙色'
            WHEN yellow_hit                   THEN '黄色'
            ELSE                                   '绿色'
        END AS risk_level,
        CASE
            WHEN red_low_ahr THEN 'AHR<100且IP投诉>=2'
            WHEN red_mid_ahr THEN 'AHR在100-199且IP投诉>=3'
            WHEN orange_hit THEN
                RTRIM(
                    CASE WHEN odr_breach_3d = 1 THEN 'ODR连续3天>1%; ' ELSE '' END ||
                    CASE WHEN lsr_breach_3d = 1 THEN '迟发率连续3天>4%; ' ELSE '' END ||
                    CASE WHEN cr_breach_3d = 1  THEN '取消率连续3天>2.5%; ' ELSE '' END,
                    '; '
                )
            WHEN yellow_hit THEN
                RTRIM(
                    CASE WHEN vtr_breach_3d = 1 THEN 'VTR连续3天<95%; ' ELSE '' END ||
                    CASE WHEN odr_7d_avg > 0.008 AND odr_7d_avg < 0.01
                         THEN 'ODR 7日均值接近红线(0.008-0.01); ' ELSE '' END,
                    '; '
                )
            ELSE '无风险命中'
        END AS trigger_reason
    FROM flagged
)
SELECT
    store_id,
    date,
    risk_level,
    trigger_reason
FROM classified
ORDER BY store_id, date;
