from fastapi import APIRouter, Response, Request, HTTPException
from shared import root_dir
from agents import run_parser
import os
import json
import logging
from datetime import datetime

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
    print(f"{root_dir}\\.memory\\{resume_id.split('.')[0]}.json")
    is_exists = os.path.exists(f"{root_dir}\\.memory\\{resume_id.split('.')[0]}.json")
    print(f"Checking if the parsed data exists in memory: {is_exists}")
    if is_exists:
        with open(f"{root_dir}\\.memory\\{resume_id.split('.')[0]}.json", "r", encoding="utf-8") as f:
            response = json.loads(f.read())
            print(f"Found parsed data in memory for resume: {resume_id} of type {type(response)}")
            print(f"Response: {response}")
            return response
        
    response = await run_parser(
        resume_id= resume_id
    )

    with open(f"{root_dir}\\.memory\\{resume_id.split('.')[0]}.json", "w", encoding = "utf-8") as f:
        f.write(json.dumps(response))

    return response
    # except  Exception as e:
    #     return Response(
    #         f"Kuch toh garbad hai daya .... \nThe Garbad: {e}\nTraceback: {e.__traceback__}",
    #         502
    #     )


@doc_router.post("/upload_resume")
async def upload_resume(req: Request):
    import pymupdf
    data = await req.form()


    file = data.get("file")

    try:
        file_bytes = await file.read()

        pdf = pymupdf.open(
            stream=file_bytes, filetype="pdf"
            )

        if pdf.needs_pass:
            raise HTTPException(400, "Password-procted-PDFs")

        file_name = f"Resume_{datetime.now().strftime('%Y-%m-%d')}.pdf"

        file_path = f"{root_dir}\\docs\\{file_name}"

        pdf.save(
            str(file_path)
        )

        total_pages = len(pdf)

        pdf.close()

        return {
            "Success": True,
            "filename": file_name,
            "total_pages": total_pages
        }
    except Exception as e:
        logging.error(f"Error while uploading resume: {e}")
        raise HTTPException(500, f"Error while uploading resume: {e}")

@doc_router.post("/save_resume")
async def save_resume(request: Request, resume_id:str):
    data = await request.json()

    print("Saving resume data to memory...")

    try:
        with open(f"{root_dir}\\.memory\\{resume_id.split('.')[0]}.json", "w", encoding = "utf-8") as f:
                f.write(json.dumps(data))
        return Response(
            f"Resume data saved successfully for resume_id: {resume_id}",
            200
        )
    except Exception as e:
        logging.error(f"Error while saving resume: {e}")
        raise HTTPException(500, f"Error while saving resume: {e}")
    