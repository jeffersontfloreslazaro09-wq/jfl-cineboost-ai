from fastapi import FastAPI, UploadFile, File
from fastapi.responses import HTMLResponse, FileResponse
import cv2
import numpy as np
from moviepy.editor import VideoFileClip

app = FastAPI()

UPLOAD_PATH = "input.mp4"
OUTPUT_PATH = "output.mp4"

def mejorar_frame(frame):
    kernel = np.array([[0,-1,0],[-1,5,-1],[0,-1,0]])
    sharp = cv2.filter2D(frame, -1, kernel)

    alpha = 1.5
    beta = 20
    contrast = cv2.convertScaleAbs(sharp, alpha=alpha, beta=beta)

    b, g, r = cv2.split(contrast)
    b = cv2.add(b, 20)
    r = cv2.add(r, 30)
    cinematic = cv2.merge((b, g, r))

    cinematic = cv2.convertScaleAbs(cinematic, alpha=1.15, beta=-15)

    return cinematic

def procesar_video(input_path, output_path):
    clip = VideoFileClip(input_path)

    def process_frame(frame):
        frame = cv2.cvtColor(frame, cv2.COLOR_RGB2BGR)
        frame = mejorar_frame(frame)
        return cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)

    new_clip = clip.fl_image(process_frame)
    new_clip.write_videofile(output_path, codec="libx264", bitrate="8000k")

@app.get("/", response_class=HTMLResponse)
def home():
    return """
    <html>
    <body style="background:black;color:white;text-align:center;">
    <h1>🎬 JFL CineBoost AI</h1>
    <p>Convierte tus videos en cine con IA</p>
    <form action="/mejorar-video" method="post" enctype="multipart/form-data">
    <input type="file" name="file">
    <button type="submit">Mejorar Video</button>
    </form>
    </body>
    </html>
    """

@app.post("/mejorar-video")
async def mejorar_video(file: UploadFile = File(...)):
    with open(UPLOAD_PATH, "wb") as f:
        f.write(await file.read())

    procesar_video(UPLOAD_PATH, OUTPUT_PATH)

    return FileResponse(OUTPUT_PATH, media_type="video/mp4")
