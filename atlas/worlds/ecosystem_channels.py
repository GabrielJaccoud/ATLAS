"""Idealized classical optical and electromagnetic channel sensitivity.

Dimensionless optical depth and SNR, not tissue parameters; no measured
bio-photon data. Energy and hardware costs are not equalized.
"""
from __future__ import annotations

import argparse
import json
import math
import random
from pathlib import Path

from atlas.worlds.ecosystem import VERSION


def poisson(rng, rate):
    if rate<0 or rate>35:
        raise ValueError("Rate outside bounded laboratory model")
    limit=math.exp(-rate)
    product=rng.random()
    k=0
    while product>limit:
        product*=rng.random()
        k+=1
    return k


def optical(rng,bit,depth,signal=8.,background=.5):
    """On-off photon-count channel with exponential attenuation."""
    if depth<0 or background<=0 or signal<=0:
        raise ValueError("Invalid optical parameters")
    received=signal*math.exp(-depth)
    if received<1e-12:
        return rng.randrange(2)
    # Known synthetic channel parameters: equal-prior likelihood rule.
    threshold=received/math.log1p(received/background)
    return int(poisson(rng,background+bit*received)>threshold)


def electromagnetic(rng,bit,snr):
    """Antipodal symbols in additive Gaussian noise; normalized SNR."""
    if snr<0:
        raise ValueError("Negative SNR")
    value=(2*bit-1)*math.sqrt(2*snr)+rng.gauss(0,1)
    return int(value>=0)


def information(matrix):
    n=sum(sum(row) for row in matrix)
    return sum((v/n)*math.log2(v*n/(sum(matrix[i])*sum(row[j] for row in matrix)))
               for i,row in enumerate(matrix) for j,v in enumerate(row) if v)


def sweep(seed=131313,n=20000):
    truth=random.Random(seed)
    bits=[truth.randrange(2) for _ in range(n)]
    out=[]
    for name,params in (("optical",[0.,1.,2.,4.,10.]),
                        ("electromagnetic",[4.,1.,.25,.01,0.])):
        for x in params:
            rng=random.Random(seed+1)
            matrix=[[0,0],[0,0]]
            for b in bits:
                r=optical(rng,b,x) if name=="optical" else electromagnetic(rng,b,x)
                matrix[b][r]+=1
            record={"channel":name,"parameter":x,"samples":n,
                    "ber":(matrix[0][1]+matrix[1][0])/n,
                    "mutual_information_bits":information(matrix),"confusion":matrix}
            if name=="electromagnetic":
                record["ideal_ber"]=.5*math.erfc(math.sqrt(x))
            out.append(record)
    return {"version":VERSION,"seed":seed,"samples_per_condition":n,
            "synthetic":True,"matched_energy":False,"results":out}


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--output",default="channels-v0.13.json")
    p.add_argument("--samples",type=int,default=20000)
    a=p.parse_args()
    if a.samples<1:
        p.error("samples must be positive")
    Path(a.output).write_text(json.dumps(sweep(n=a.samples),indent=2)+"\n",encoding="utf-8")

if __name__=="__main__":
    main()
