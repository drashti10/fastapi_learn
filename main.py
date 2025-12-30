import random
from fastapi import FastAPI, HTTPException, Request, Response
from datetime import datetime
app = FastAPI(root_path="/api/v1")
from typing import Any

data : Any = [
    {
        "campaign_id": 1,
        "name": "Summer Launch",
        "due_date": datetime.now(),
        "created_at": datetime.now()
    },
    {
        "campaign_id": 2,
        "name": "Black Friday",
        "due_date": datetime.now(),
        "created_at": datetime.now()
    }
    ]

@app.get("/")
async def root():
    return {"message" :"Hello Drash"}

@app.get("/campaigns")
async def read_campaigns():
    return {
        "campaigns" : data
    }


@app.get("/campaigns/{id}")

async def read_camp(id:int):
    for campaign in data:
        if campaign.get("campaign_id") == id:
            return {"campaign" : campaign}
    
    raise HTTPException(status_code=404)

@app.post("/campaigns", status_code=201)
async def create_camp(body:dict[str,Any]):
   
    new : Any = {
         "campaign_id": random.randint(10,100),
        "name": body.get("name"),
        "due_date": body.get("due_date"),
        "created_at": datetime.now()
    }

    data.append(new)
    return {"campaign":new}

@app.put("/campaigns/{id}",)
async def update(id: int ,body : dict[str, Any]):
    for index, campaign in enumerate(data):
        if campaign.get("campaign_id") == id:
            updated : Any = {
                "campaign_id": id,
                "name": body.get("name"),
                "due_date": body.get("due_date"),
                "created_at": campaign.get("created_at")
            }
            data[index] = updated
            return {"campaign" :updated}
    raise HTTPException(status_code=404)

@app.delete("/campaigns/{id}",)
async def delete(id: int ):
    for index, campaign in enumerate(data):
        if campaign.get("campaign_id") == id:
         data.pop(index)
         return Response(status_code=204)
    raise HTTPException(status_code=404)


    