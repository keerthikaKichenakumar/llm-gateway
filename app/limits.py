import os,time
from collections import defaultdict,deque
from fastapi import HTTPException
windows=defaultdict(deque);spent=defaultdict(float)
def rate_limit(client):
    q=windows[client];now=time.time()
    while q and now-q[0]>60:q.popleft()
    if len(q)>=int(os.getenv("MAX_REQUESTS_PER_MINUTE","20")):raise HTTPException(429,"Rate limit exceeded")
    q.append(now)
def estimate_cost(provider,input_tokens,output_tokens):
    prefix=provider.upper()
    i=float(os.getenv(f"{prefix}_INPUT_USD_PER_1M","0"))
    o=float(os.getenv(f"{prefix}_OUTPUT_USD_PER_1M","0"))
    return input_tokens*i/1_000_000+output_tokens*o/1_000_000
