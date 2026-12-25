"""Bounded, non-executable mathematical prototype language for NEXUS.

A prototype is JSON data compiled into closures over four observable features.
There is no eval, user code, filesystem, network, recursion beyond the budget
or arbitrary constants. Novelty means a nonlinear structure in this grammar.
"""
from __future__ import annotations

from dataclasses import dataclass
from math import isfinite
from typing import Callable

MAX_NODES=23
MAX_DEPTH=5
OPS=("avg","min","max","mul","diff","gate")
NONLINEAR={"min","max","mul","gate"}
CONSTANTS=(-1,-.5,0,.25,.5,1)
LIMIT=64.


@dataclass(frozen=True)
class Prototype:
    tree: tuple
    nodes: int
    nonlinear: bool
    fn: Callable

    def __call__(self,x):
        return self.fn(x)


def clamp(v):
    return max(-LIMIT,min(LIMIT,v))


def compile_tree(tree):
    budget=0
    nonlinear=False
    def visit(t,depth):
        nonlocal budget,nonlinear
        budget+=1
        if budget>MAX_NODES or depth>MAX_DEPTH or not isinstance(t,(tuple,list)) or not t:
            raise ValueError("Prototype exceeds grammar limits")
        op=t[0]
        if not isinstance(op,str):
            raise ValueError("Invalid operation")
        if op=="x" and len(t)==2 and type(t[1]) is int and 0<=t[1]<4:
            i=t[1]
            return (op,i),lambda x:x[i]
        if op=="c" and len(t)==2 and type(t[1]) in (int,float) and t[1] in CONSTANTS:
            c=float(t[1])
            return (op,c),lambda x:c
        arity=3 if op=="gate" else 2
        if op not in OPS or len(t)!=arity+1:
            raise ValueError("Unknown operation or arity")
        nonlinear|=op in NONLINEAR
        parsed=[visit(arg,depth+1) for arg in t[1:]]
        a,b=(v[1] for v in parsed[:2])
        if op=="avg":
            def fn(x):
                return clamp((a(x)+b(x))/2)
        elif op=="min":
            def fn(x):
                return min(a(x),b(x))
        elif op=="max":
            def fn(x):
                return max(a(x),b(x))
        elif op=="mul":
            def fn(x):
                return clamp(a(x)*b(x))
        elif op=="diff":
            def fn(x):
                return clamp(a(x)-b(x))
        else:
            c=parsed[2][1]
            def fn(x):
                return b(x) if a(x)>=0 else c(x)
        return (op,*(v[0] for v in parsed)),fn
    canonical,fn=visit(tree,1)
    def bounded(x):
        if len(x)!=4 or any(type(v) not in (int,float) or not isfinite(v) for v in x):
            raise ValueError("Four finite observations required")
        return clamp(fn(tuple(clamp(v) for v in x)))
    return Prototype(canonical,budget,nonlinear,bounded)


def blend(weights):
    """Represent registered v0.19 weighted rule as separate closed evaluator."""
    from atlas.worlds.creative_synthesis import checked_weights
    w=checked_weights(weights)
    total=sum(w)
    return Prototype(("weights",*w),sum(v>0 for v in w),False,
                     lambda x:sum(a*b for a,b in zip(w,x,strict=True))/total)


def compile_recipe(tree):
    if isinstance(tree,(tuple,list)) and len(tree)==5 and tree[0]=="weights":
        return blend(tree[1:])
    return compile_tree(tree)


def random_tree(r,depth=1):
    if depth>=3 or (depth>1 and r.random()<.42):
        return ("x",r.randrange(4)) if r.random()<.9 else ("c",r.choice(CONSTANTS))
    op=r.choice(OPS)
    return (op,*(random_tree(r,depth+1) for _ in range(3 if op=="gate" else 2)))


def mutate(r,recipe):
    # Combine a tested subtree with a fresh observable/constant. Limit depth
    # and node count; invalid offspring are discarded, not executed.
    if recipe[0]=="weights":
        recipe=("x",max(range(4),key=lambda i:recipe[i+1]))
    for _ in range(12):
        op=r.choice(OPS)
        a,b=("x",r.randrange(4)),recipe
        if r.random()<.5:
            a,b=b,a
        x=(op,a,b,("x",r.randrange(4))) if op=="gate" else (op,a,b)
        try:
            return compile_tree(x).tree
        except ValueError:
            pass
    return random_tree(r)
