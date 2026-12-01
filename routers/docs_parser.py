from fastapi import APIRouter, Response
from shared import root_dir
from agents import run_parser
import os
import json
import logging

doc_router = APIRouter()

@doc_router.get("/")
def health():
    return Response(
        "Works Perfectly fine mate",
        202
    )

@doc_router.get("/all_resumes")
def viewResumes():

    file_names  = os.listdir(path = f"""{root_dir}\\docs""")

    return file_names

@doc_router.get("/parse_info")
async def parse_info(resume_id : str):
    if not resume_id:
        return Response(
            "Resume Id is not fetched properly.. Please try again",
            500
        )

    # try:
    is_exists = os.path.exists(f"{root_dir}\\.memory\\{resume_id.split('.')[0]}.json")
    logging.info(f"Checking if the parsed data exists in memory: {is_exists}")
    if is_exists:
        with open(f"{root_dir}\\.memory\\{resume_id.split('.')[0]}.json", "r") as f:
            return json.loads(f.read())
        
    response = await run_parser(
        resume_id= resume_id
    )

    with open(f"{root_dir}\\.memory\\{resume_id.split('.')[0]}.json", "w", encoding = "utf-8") as f:
        f.write(json.dumps(response))

    return response
    # except  Exception as e:
    #     return Response(
    #         f"Kuch toh garbad hai daya .... \nThe Garbad: {e}",
    #         502
    #     )