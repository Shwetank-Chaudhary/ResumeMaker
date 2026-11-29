from fastapi import APIRouter, Response
from shared import root_dir
from agents import run_parser

doc_router = APIRouter()

@doc_router.get("/")
def health():
    return Response(
        "Works Perfectly fine mate",
        202
    )

@doc_router.get("/all_resumes")
def viewResumes():
    import os

    file_names  = os.listdir(path = f"""{root_dir}\\docs""")

    return file_names

@doc_router.get("/parse_info")
async def parse_info(resume_id : str):
    if not resume_id:
        return Response(
            "Resume Id is not fetched properly.. Please try again",
            500
        )

    try:
        response = await run_parser(
            resume_id= resume_id
        )
        return response
    except  Exception as e:
        return Response(
            f"Kuch toh garbad hai daya .... \nThe Garbad: {e}",
            502
        )