from contextlib import asynccontextmanager
from fastapi import Depends, FastAPI, HTTPException
from datetime import date, datetime, timezone
from typing import Annotated, Any, TypeVar, Generic
from sqlmodel import Field, Session, SQLModel, create_engine, select

from pydantic import BaseModel
class Campaign(SQLModel , table = True):
    campaign_id : int | None = Field(default=None , primary_key=True)
    name : str = Field(index=True)
    due_date : datetime | None  = Field (default=None, index=True)
    created_at : datetime = Field(default_factory=lambda : datetime.now(timezone.utc), nullable = True , index = True)


sql_file = "database.db"
sql_url = f"sqlite:///{sql_file}"
args = {"check_same_thread":False}
engine = create_engine(sql_url,connect_args = args)

def create_db():
    SQLModel.metadata.create_all(engine)

def get_session():
    with Session(engine) as session:
        yield session

SessionDep = Annotated[Session, Depends(get_session)]

@asynccontextmanager
async def lifespan(app:FastAPI):
    create_db()
    with Session(engine) as session:
        if not session.exec(select(Campaign)).first():
            session.add_all([
                Campaign(name="Summer Launch", due_date=datetime.now()),
                Campaign(name="Black Friday", due_date=datetime.now()),
            ])
            session.commit()
    yield

app = FastAPI(root_path="/api/v1",lifespan = lifespan)


# data : Any = [
#     {
#         "campaign_id": 1,
#         "name": "Summer Launch",
#         "due_date": datetime.now(),
#         "created_at": datetime.now()
#     },
#     {
#         "campaign_id": 2,
#         "name": "Black Friday",
#         "due_date": datetime.now(),
#         "created_at": datetime.now()
#     }
#     ]
T= TypeVar("T")
class Response(BaseModel, Generic[T]):
    data: T

@app.get("/")
async def root():
    return {"message" :"Hello Drash"}

# @app.get("/campaigns")
# async def read_campaigns():
#     return {
#         "campaigns" : data
#     } 

@app.get("/campaigns", response_model=Response[list[Campaign]])
async def read_campaigns(session: SessionDep):
    data = session.exec(select(Campaign)).all()
    return {
        "data" : data
    }
# @app.get("/campaigns/{id}")

# async def read_camp(id:int):
#     for campaign in data:
#         if campaign.get("campaign_id") == id:
#             return {"campaign" : campaign}
    
#     raise HTTPException(status_code=404)

@app.get("/campaigns/{id}", response_model=Response[Campaign])
async def read_camp(id:int, session: SessionDep):
    data = session.get(Campaign, id)
    if not data:
        raise HTTPException(status_code=404)
    return {"data": data}
  

# @app.post("/campaigns", status_code=201)
# async def create_camp(body:dict[str,Any]):
   
#     new : Any = {
#          "campaign_id": random.randint(10,100),
#         "name": body.get("name"),
#         "due_date": body.get("due_date"),
#         "created_at": datetime.now()
#     }

#     data.append(new)
#     return {"campaign":new}

class Campcreate(SQLModel):
    name:str
    due_date: datetime | None = None

@app.post("/campaigns", response_model=Response[Campaign], status_code=201)
async def create_camp(campaign:Campcreate,session: SessionDep):
    db_campaign = Campaign.model_validate(campaign)
    session.add(db_campaign)
    session.commit()
    session.refresh(db_campaign)
    return {"data": db_campaign}

# @app.put("/campaigns/{id}",)
# async def update(id: int ,body : dict[str, Any]):
#     for index, campaign in enumerate(data):
#         if campaign.get("campaign_id") == id:
#             updated : Any = {
#                 "campaign_id": id,
#                 "name": body.get("name"),
#                 "due_date": body.get("due_date"),
#                 "created_at": campaign.get("created_at")
#             }
#             data[index] = updated
#             return {"campaign" :updated}
#     raise HTTPException(status_code=404)
@app.put("/campaigns/{id}", response_model=Response[Campaign])
async def update(camp_id: int , campaign: Campcreate, session: SessionDep):
    data = session.get(Campaign, camp_id)
    if not data:
        raise HTTPException(status_code=404)
    data.name = campaign.name
    data.due_date = campaign.due_date
    session.add(data)
    session.commit()
    session.refresh(data)
    return {"data": data}

# @app.delete("/campaigns/{id}",)
# async def delete(id: int ):
#     for index, campaign in enumerate(data):
#         if campaign.get("campaign_id") == id:
#          data.pop(index)
#          return Response(status_code=204)
#     raise HTTPException(status_code=404)

@app.delete("/campaigns/{id}", status_code=204)
async def deletecamp(camp_id:int , session: SessionDep):
    data = session.get(Campaign, camp_id)
    if not data:
        raise HTTPException(status_code=404)
    session.delete(data)
    session.commit()
  


    