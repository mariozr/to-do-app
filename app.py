from fastapi import FastAPI, Form, Request
from fastapi.responses import HTMLResponse, RedirectResponse, PlainTextResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
import uuid
import urllib.parse

app = FastAPI(title="Premium Todo App")

# Mount static folder for CSS
app.mount("/static", StaticFiles(directory="static"), name="static")

# Templates setup
templates = Jinja2Templates(directory="templates")

# In-memory storage for tasks
# Expected task structure: {"id": str, "title": str, "completed": bool}
tasks = []

# List of typical supermarket items
SUPERMARKET_ITEMS = [
    "Leche", "Huevos", "Pan", "Manzanas", "Plátanos", 
    "Tomates", "Cebollas", "Arroz", "Pasta", "Pollo", 
    "Carne molida", "Queso", "Yogur", "Café", "Jabón"
]

@app.get("/", response_class=HTMLResponse)
async def read_items(request: Request):
    return templates.TemplateResponse("index.html", {
        "request": request, 
        "tasks": tasks,
        "supermarket_items": SUPERMARKET_ITEMS
    })

@app.post("/add")
async def add_task(title: str = Form(...)):
    if title.strip():
        new_task = {
            "id": str(uuid.uuid4()),
            "title": title.strip(),
            "completed": False
        }
        tasks.append(new_task)
    return RedirectResponse(url="/", status_code=303)

@app.get("/toggle/{task_id}")
async def toggle_task(task_id: str):
    for task in tasks:
        if task["id"] == task_id:
            task["completed"] = not task["completed"]
            break
    return RedirectResponse(url="/", status_code=303)

@app.get("/delete/{task_id}")
async def delete_task(task_id: str):
    global tasks
    tasks = [task for task in tasks if task["id"] != task_id]
    return RedirectResponse(url="/", status_code=303)

@app.get("/export", response_class=PlainTextResponse)
async def export_tasks():
    content = "Mi Lista de Compras / Tareas\n"
    content += "=" * 30 + "\n\n"
    for task in tasks:
        status = "[x]" if task["completed"] else "[ ]"
        content += f"{status} {task['title']}\n"
    
    headers = {"Content-Disposition": "attachment; filename=lista_de_compras.txt"}
    return PlainTextResponse(content, headers=headers)

@app.get("/whatsapp")
async def share_whatsapp():
    content = "Mi Lista de Compras / Tareas\n"
    content += "==============================\n\n"
    for task in tasks:
        # Use unicode escapes for emojis to avoid file encoding issues on Windows
        status = "\u2705" if task["completed"] else "\u2B1C"
        content += f"{status} {task['title']}\n"
    
    encoded_text = urllib.parse.quote(content)
    whatsapp_url = f"https://wa.me/?text={encoded_text}"
    return RedirectResponse(url=whatsapp_url, status_code=303)

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("app:app", host="127.0.0.1", port=8001, reload=True)
