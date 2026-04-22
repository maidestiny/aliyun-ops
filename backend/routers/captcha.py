import random
import string
import io
from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import StreamingResponse
from sqlalchemy.orm import Session
from models.database import get_db

router = APIRouter()

captcha_store = {}

def generate_captcha_text(length=4):
    chars = string.ascii_uppercase + string.digits
    return ''.join(random.choice(chars) for _ in range(length))

def create_captcha_image(text, width=120, height=40):
    from PIL import Image, ImageDraw, ImageFont
    import random
    
    image = Image.new('RGB', (width, height), color=(240, 240, 240))
    draw = ImageDraw.Draw(image)
    
    try:
        font = ImageFont.truetype("arial.ttf", 28)
    except:
        try:
            font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 28)
        except:
            font = ImageFont.load_default()
    
    for _ in range(100):
        x = random.randint(0, width)
        y = random.randint(0, height)
        draw.point((x, y), fill=(200, 200, 200))
    
    for i in range(5):
        x1 = random.randint(0, width)
        y1 = random.randint(0, height)
        x2 = random.randint(0, width)
        y2 = random.randint(0, height)
        draw.line([(x1, y1), (x2, y2)], fill=(180, 180, 180), width=1)
    
    text_width = len(text) * 22
    text_height = 28
    x = (width - text_width) // 2
    y = (height - text_height) // 2
    
    for i, char in enumerate(text):
        offset_x = random.randint(-2, 2)
        offset_y = random.randint(-2, 2)
        color = (random.randint(0, 100), random.randint(0, 100), random.randint(0, 100))
        draw.text((x + i * 22 + offset_x, y + offset_y), char, font=font, fill=color)
    
    img_byte_arr = io.BytesIO()
    image.save(img_byte_arr, format='PNG')
    img_byte_arr.seek(0)
    
    return img_byte_arr

@router.get("/generate")
def generate_captcha():
    captcha_id = ''.join(random.choices(string.ascii_letters + string.digits, k=32))
    captcha_text = generate_captcha_text()
    
    captcha_store[captcha_id] = {
        'text': captcha_text.lower(),
        'used': False
    }
    
    img_bytes = create_captcha_image(captcha_text)
    
    response = StreamingResponse(img_bytes, media_type="image/png")
    response.headers["X-Captcha-Id"] = captcha_id
    
    return response

@router.post("/verify")
def verify_captcha(captcha_id: str, captcha_code: str):
    if captcha_id not in captcha_store:
        return {"valid": False, "message": "验证码已过期，请重新获取"}
    
    stored = captcha_store[captcha_id]
    
    if stored['used']:
        return {"valid": False, "message": "验证码已使用，请重新获取"}
    
    if stored['text'] != captcha_code.lower():
        return {"valid": False, "message": "验证码错误"}
    
    stored['used'] = True
    
    return {"valid": True, "message": "验证成功"}

def validate_captcha(captcha_id: str, captcha_code: str) -> bool:
    if captcha_id not in captcha_store:
        return False
    
    stored = captcha_store[captcha_id]
    
    if stored['used']:
        return False
    
    if stored['text'] != captcha_code.lower():
        return False
    
    stored['used'] = True
    return True
