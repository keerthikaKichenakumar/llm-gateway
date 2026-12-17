from fastapi import FastAPI,HTTPException,Header
from pydantic import BaseModel,Field
import os
from .providers import call,PROVIDERS
from .limits import rate_limit,estimate_cost,spent
app=FastAPI(title="Multi-Provider LLM Gateway")
class Request(BaseModel):
    messages:list[dict]
    provider:str="auto"
    max_tokens:int=Field(default=800,ge=1,le=4000)
@app.get("/health")
def health():return {"status":"ok","providers":list(PROVIDERS)}
@app.get("/usage")
def usage():return dict(spent)
@app.post("/v1/chat/completions")
def completion(body:Request,x_client_id:str=Header(default="local-client")):
    rate_limit(x_client_id)
    budget=float(os.getenv("DAILY_BUDGET_USD","2"))
    if spent[x_client_id]>=budget:raise HTTPException(402,"Configured usage budget reached")
    order=list(PROVIDERS) if body.provider=="auto" else [body.provider]
    if any(p not in PROVIDERS for p in order):raise HTTPException(400,"provider must be auto, groq, openai or anthropic")
    errors=[]
    for provider in order:
        try:
            result=call(provider,body.messages,body.max_tokens)
            cost=estimate_cost(provider,result["input_tokens"],result["output_tokens"])
            spent[x_client_id]+=cost
            result.update({"estimated_cost_usd":round(cost,8),"client_total_estimated_usd":round(spent[x_client_id],8),
                           "failover_count":len(errors)})
            return result
        except Exception as e:errors.append({"provider":provider,"error":str(e)[:200]})
    raise HTTPException(502,detail={"message":"No provider succeeded","errors":errors})
