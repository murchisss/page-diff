from fastapi import FastAPI, Request, Form
from fastapi.templating import Jinja2Templates
from fastapi.responses import RedirectResponse
from fastapi.staticfiles import StaticFiles
from fastapi import status

from bs4 import BeautifulSoup
import base64
import difflib

app = FastAPI()
templates = Jinja2Templates(directory="app/templates")

app.mount("/static", StaticFiles(directory="app/static"), name="static")


def extract_h1(html: str) -> str:
    soup = BeautifulSoup(html, "html.parser")
    h1 = soup.find("h1")
    return h1.get_text(strip=True) if h1 else ""


def compare_h1(ref_html: str, comp_html: str) -> str:
    ref_h1 = extract_h1(ref_html)
    comp_h1 = extract_h1(comp_html)
    if ref_h1 == comp_h1:
        return "H1 совпадают"
    else:
        diff = '\n'.join(
            difflib.ndiff([ref_h1], [comp_h1])
        )
        return f"Различия в H1:\n{diff}"


def compare_images(ref_img_b64: str, comp_img_b64: str) -> str:
    # Очень простой пример сравнения base64 строк
    if ref_img_b64 == comp_img_b64:
        return "Изображения совпадают"
    else:
        return "Изображения отличаются"


@app.get("/")
async def get_form(request: Request):
    context = {
        "request": request,
        "reference_url": "",
        "reference_html": "",
        "compare_html": "",
        "reference_img_base64": "",
        "compare_img_base64": "",
        "diff_h1": None,
        "img_diff": None,
        "error": None,
    }
    return templates.TemplateResponse("index.html", context)


@app.post("/")
async def post_form(
    request: Request,
    reference_url: str = Form(""),
    reference_html: str = Form(""),
    compare_html: str = Form(""),
    reference_img_base64: str = Form(""),
    compare_img_base64: str = Form(""),
):
    error = None
    diff_h1 = None
    img_diff = None

    try:
        diff_h1 = compare_h1(reference_html, compare_html)
        img_diff = compare_images(reference_img_base64, compare_img_base64)
    except Exception as e:
        error = f"Ошибка при сравнении: {str(e)}"

    context = {
        "request": request,
        "reference_url": reference_url,
        "reference_html": reference_html,
        "compare_html": compare_html,
        "reference_img_base64": reference_img_base64,
        "compare_img_base64": compare_img_base64,
        "diff_h1": diff_h1,
        "img_diff": img_diff,
        "error": error,
    }
    return templates.TemplateResponse("index.html", context)
