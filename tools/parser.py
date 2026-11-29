
import pymupdf
from shared import root_dir
from langchain_core.tools import tool

def clean_text(txt:str) -> str:
    import re
    rm_punctuations = r"[^\w\s]"
    rm_mentions_hastags = r"[@#]\S+"

    removals = [rm_mentions_hastags,rm_punctuations, r"\n"]

    for rm in removals:
        txt = re.sub(rm, '' ,txt)

    return txt

# @tool
def parse_pdf(file_path:str) -> str:
    """
        This function reads a file whose file_path is given as parameter
    """
    # Open the PDF file
    doc = pymupdf.open(f"{root_dir}\\{file_path}")
    
    # Initialize an empty string to hold the extracted text
    extracted_text = ""

    #Dict content
    content = {}
    
    # Iterate through each page in the PDF
    print(f"Reading Doc {file_path} ......")
   
    for page in doc:
        
        data = page.get_text("dict")

        text = page.get_text("text")
        extracted_text += f"\n{text}"

        sizes = set()

        for block in data["blocks"]:
            if "lines" not in block:
                continue 

            for line in block["lines"]:
                for span in line["spans"]:
                    sizes.add(span["size"])
                    is_bold = (span["flags"] & 16)

                    if is_bold:
                        if int(span["size"]) > 10:
                            heading = span["text"]
                            content[heading] = ""
                    else:
                        content[heading]+= f"\n{span['text']}"

    # Close the PDF document
    doc.close()

    for k in content.keys():
        content[k] = clean_text(content.get(k))
    
    return content

if __name__ == "__main__":
    pdf_path = f"docs\\Resume-4-10-26.pdf"
    txt, contents = parse_pdf(pdf_path)

    import re

    phone_exp = r'(\+?\d[\d\s()-]{8,}\d)'
    email_exp = r'[\w.+-]+@[\w.-]+\.[a-zA-Z]{2,}'

    phone_no = re.search(
        phone_exp,
        txt
    ).group()

    email = re.search(
        email_exp,
        txt
    ).group()

    #clean
    for k in contents.keys():
        contents[k] = clean_text(contents.get(k))

    print(phone_no, email, contents,sep = "\n")