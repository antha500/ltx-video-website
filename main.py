
from fastapi import FastAPI
from fastapi.responses import HTMLResponse
from pydantic import BaseModel
import os
import httpx

app = FastAPI()

HTML = """
<!DOCTYPE html>
<html>
<head>
<title>AI Video Generator</title>
<meta name="viewport" content="width=device-width, initial-scale=1">
<style>
body {
 background:#101018;
 color:white;
 font-family:Arial;
 text-align:center;
 padding:40px 15px;
}
.container {
 max-width:700px;
 margin:auto;
 background:#1d1d2a;
 padding:25px;
 border-radius:18px;
}
textarea {
 width:95%;
 height:120px;
 padding:12px;
 border-radius:10px;
 font-size:16px;
}
button {
 background:#7657ff;
 color:white;
 border:0;
 padding:15px 30px;
 border-radius:10px;
 margin:15px;
 cursor:pointer;
}
video {width:100%;margin-top:20px;}
</style>
</head>
<body>
<div class="container">
<h1>AI Video Generator</h1>
<p>Create videos from your imagination</p>
<textarea id="prompt" placeholder="Describe your video..."></textarea>
<br>
<button onclick="generate()">Generate Video</button>
<p id="status">Ready to generate</p>
<div id="result"></div>
</div>
<script>
async function generate() {
 const prompt=document.getElementById("prompt").value.trim();
 const status=document.getElementById("status");
 if(!prompt){status.innerText="Enter a prompt";return;}
 status.innerText="Submitting...";
 try {
  const response=await fetch("/generate",{
   method:"POST",
   headers:{"Content-Type":"application/json"},
   body:JSON.stringify({prompt})
  });
  const data=await response.json();
  if(!response.ok) throw new Error(data.detail || "Request failed");
  status.innerText=data.message || "Request submitted";
 } catch(e) {
  status.innerText="Error: "+e.message;
 }
}
</script>
</body>
</html>
"""

class Request(BaseModel):
    prompt: str

@app.get("/", response_class=HTMLResponse)
async def home():
    return HTML

@app.post("/generate")
async def generate(req: Request):
    endpoint = os.getenv("GPU_API_URL")
    if not endpoint:
        return {"message": "Website is working! GPU server is not connected yet."}
    async with httpx.AsyncClient(timeout=60) as client:
        response = await client.post(
            endpoint.rstrip("/") + "/generate",
            json={"prompt": req.prompt}
        )
        response.raise_for_status()
        return response.json()
