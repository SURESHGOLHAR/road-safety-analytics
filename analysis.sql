SELECT weather,road,period,count(*) AS incidents,
 round(100.0*sum(CASE WHEN severity!='Minor' THEN 1 ELSE 0 END)/count(*),2) AS severe_pct
FROM facts GROUP BY weather,road,period ORDER BY severe_pct DESC;
WITH hourly AS (SELECT weather,hour,count(*) AS incidents FROM facts GROUP BY weather,hour)
SELECT *, dense_rank() OVER (PARTITION BY weather ORDER BY incidents DESC) AS frequency_rank
FROM hourly ORDER BY weather,frequency_rank,hour;
SELECT area,lat,lon,severity,count(*) AS incidents
FROM facts GROUP BY area,lat,lon,severity ORDER BY area,severity;
