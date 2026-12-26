"""Offline scenarios only. No provisioning or provider integrations."""
import argparse
from datetime import date
import json
import math
from pathlib import Path
from typing import Any


def scenario(card: str,price: dict[str,Any],tokens: int|None,epochs: int,cap: int) -> dict:
    if card not in {"3090","4090"} or type(epochs)!=int or not 1<=epochs<=100 or type(cap)!=int or cap<0:
        raise ValueError("invalid scenario")
    if tokens is not None and (type(tokens)!=int or tokens<0):
        raise ValueError("invalid tokens")
    fields=("usd_hour","vnd_usd","tokens_per_second","setup","download","evaluation","save","upload",
            "storage_vnd","payment_vnd","transfer_vnd","disk_gib")
    for k in fields:
        x=price.get(k)
        if x is not None and (type(x) not in (int,float) or not math.isfinite(x) or x<0):
            raise ValueError("invalid cost input")
    missing=[k for k in (*fields,"source","date","speed_source") if price.get(k) in ("",None)]
    if not tokens:
        missing.append("eligible_token_count")
    for key in ("tokens_per_second","usd_hour","vnd_usd","disk_gib"):
        if price.get(key)==0:
            raise ValueError("nonpositive price or throughput")
    result=dict(card=card,epochs=epochs,cap=cap,measured_tokens=tokens,inputs=price,missing=missing,
                spend_authorized=False,total_vnd=None,short_vnd=None,training_hours=None,pilot_tokens=None)
    if missing:
        return result
    if date.fromisoformat(price["date"])>date.today():
        raise ValueError("future quote")
    hours=tokens*epochs/price["tokens_per_second"]/3600
    other=sum(price[k] for k in ("setup","download","evaluation","save","upload"))/60
    fees=sum(price[k] for k in ("storage_vnd","payment_vnd","transfer_vnd"))
    rate=price["usd_hour"]*price["vnd_usd"]
    total=math.ceil(1.2*((hours+other)*rate+fees))
    available=max(0,(cap/1.2-fees)/rate-other)
    return dict(result,training_hours=hours,total_vnd=total,short_vnd=max(0,total-cap),
                pilot_tokens=math.floor(available*3600*price["tokens_per_second"]/epochs))


if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("--prices",type=Path,default=Path("docs/coach-roadmap/v6/prices.json"))
    p.add_argument("--cap",type=int,default=100000)
    p.add_argument("--epochs",type=int,default=1)
    p.add_argument("--tokens",type=int)
    a=p.parse_args()
    prices=json.loads(a.prices.read_text("utf8"))
    print(json.dumps([scenario(k,prices[k],a.tokens,a.epochs,a.cap) for k in ("3090","4090")]))
