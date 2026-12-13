select sum(n), round(sum(km)/sum(n),1), max(peak)
from daily where m >= ?;
