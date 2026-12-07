from fastapi import APIRouter, Response
from shared import root_dir
from agents import run_parser
import os
import json
import logging

resume_builder = APIRouter()

@resume_builder.get("/")
def health():
    return Response(
        "Works Perfectly fine mate",
        202
    )

# @resume_builder.post("/build_resume")
# async def build_resume(resume_id:str, resume_doc: dict)