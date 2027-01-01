"""Data quality and drift monitoring."""
from __future__ import annotations
import math
from dataclasses import dataclass
def mean(values:list[float])->float: return sum(values)/len(values) if values else 0.0
def missing_rate(values:list)->float: return sum(v is None for v in values)/len(values) if values else 0.0
def population_stability_index(expected:list[float],actual:list[float],bins:int=5)->float:
    if not expected or not actual: raise ValueError("empty distribution")
    lo,hi=min(expected+actual),max(expected+actual)
    if lo==hi: return 0.0
    width=(hi-lo)/bins; psi=0.0
    for i in range(bins):
        start=lo+i*width; end=start+width
        e=sum(start<=v<end or (i==bins-1 and v==end) for v in expected)/len(expected)
        a=sum(start<=v<end or (i==bins-1 and v==end) for v in actual)/len(actual)
        e=max(e,0.0001); a=max(a,0.0001); psi+=(a-e)*math.log(a/e)
    return round(psi,6)
@dataclass
class MonitorReport:
    psi:float; drift_level:str; missing_rate:float; alerts:list[str]
def monitor(reference:list[float],current:list)->MonitorReport:
    clean=[float(v) for v in current if v is not None]; psi=population_stability_index(reference,clean)
    level="stable" if psi<0.1 else "moderate" if psi<0.25 else "significant"
    miss=missing_rate(current); alerts=[]
    if level!="stable": alerts.append(f"drift:{level}")
    if miss>0.05: alerts.append("missing_data")
    return MonitorReport(psi,level,round(miss,4),alerts)
