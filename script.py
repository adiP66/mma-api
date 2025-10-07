from fastapi import FastAPI, Path, Query, HTTPException
from pydantic import BaseModel, Field
from typing import Optional
from starlette import status
import pandas as pd
import numpy as np
from fastapi.responses import StreamingResponse
from thefuzz import fuzz
from thefuzz import process



app = FastAPI()

df = pd.read_csv("ufc_fights_ml.csv")




#convert date col to datetime 
df['event_date'] = pd.to_datetime(df['event_date'])

df['year'] = df['event_date'].dt.year
df['month'] = df['event_date'].dt.month

#getting names of all fighters into a single series
all_known_fighters = pd.concat([df['fighter_a_name'], df['fighter_b_name']])

def find_closest_name(input_name):


    best_match, score, index = process.extractOne(input_name, all_known_fighters)
    return best_match, score



@app.get('/dataset')
async def whole_dataset():
    df_return = df.to_json()
    return df_return

@app.get('/dataset/year/')
async def return_year_data(year: int = Query(gt=1990, lt=2030)):
    df_return = df.loc[df['year'] == int(year)].to_json()

    return df_return


@app.get('/dataset/month_year/')
async def return_month_year_data(year: int = Query(gt=1990, lt =2030), month: int = Query(gt=1, lt=13)):
    df_return = df.loc[(df['year'] == int(year)) & (df['month'] == int(month))].to_json()
    return df_return


@app.get("/dataset/fights/{name}")
async def get_fights_by_name(name : str):
    best_match, score = find_closest_name(name)
    if score < 60:
        return {"message": "Please enter correct fighter name"}
    else:
        return df.loc[(df['fighter_a_name'] == best_match)  | (df['fighter_b_name'] == best_match)].to_json()
    

@app.get("/dataset/all_fighter_names")
async def get_all_fighters():
    all_known_fighters.drop_duplicates(inplace=True)
    return all_known_fighters.to_json(orient='records')




















    
