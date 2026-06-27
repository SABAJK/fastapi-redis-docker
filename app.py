from fastapi import FastAPI, Request
from fastapi.responses import HTMLResponse
import redis
import time
import json

app = FastAPI()

# اتصال به Redis (اصلاح شده برای داکر)
cache = redis.Redis(host='redis', port=6379, db=0, decode_responses=True)

# دیتابیس با اطلاعات کمی واقعی‌تر
mock_database = {
    "kish": [
        {"hotel": "هتل بزرگ داریوش", "price": "۸,۵۰۰,۰۰۰ تومان", "image": "🏨"}, 
        {"hotel": "هتل مارینا پارک", "price": "۷,۲۰۰,۰۰۰ تومان", "image": "🌴"}
    ],
    "tehran": [
        {"hotel": "هتل اسپیناس پالاس", "price": "۹,۸۰۰,۰۰۰ تومان", "image": "🏢"}, 
        {"hotel": "هتل پارسیان آزادی", "price": "۶,۵۰۰,۰۰۰ تومان", "image": "🏙️"}
    ]
}

def create_html_template(city: str, source: str, data: list, duration: float) -> str:
    # تعیین رنگ برچسب منبع (سبز برای کش، قرمز برای دیتابیس)
    badge_color = "#10b981" if source == "Redis Cache ⚡" else "#ef4444"
    
    # ساخت کارت‌های هتل
    cards_html = ""
    for item in data:
        cards_html += f"""
        <div class="card">
            <div class="icon">{item['image']}</div>
            <h3>{item['hotel']}</h3>
            <p class="price">{item['price']}</p>
        </div>
        """
        
    # قالب اصلی HTML با CSS داخلی
    html_content = f"""
    <!DOCTYPE html>
    <html dir="rtl" lang="fa">
    <head>
        <meta charset="UTF-8">
        <title>نتایج جستجو | {city}</title>
        <style>
            body {{ font-family: Tahoma, Arial, sans-serif; background-color: #f3f4f6; color: #1f2937; margin: 0; padding: 2rem; text-align: center; }}
            .container {{ max-width: 800px; margin: 0 auto; }}
            h1 {{ color: #2563eb; }}
            .stats-box {{ background: white; padding: 1rem; border-radius: 10px; box-shadow: 0 4px 6px rgba(0,0,0,0.1); margin-bottom: 2rem; display: flex; justify-content: space-around; align-items: center; }}
            .badge {{ background-color: {badge_color}; color: white; padding: 0.5rem 1rem; border-radius: 999px; font-weight: bold; }}
            .time {{ font-size: 1.2rem; font-weight: bold; color: #4b5563; }}
            .grid {{ display: flex; gap: 1rem; justify-content: center; flex-wrap: wrap; }}
            .card {{ background: white; padding: 1.5rem; border-radius: 15px; box-shadow: 0 4px 6px rgba(0,0,0,0.1); width: 250px; transition: transform 0.2s; }}
            .card:hover {{ transform: translateY(-5px); }}
            .icon {{ font-size: 3rem; margin-bottom: 1rem; }}
            .price {{ color: #059669; font-weight: bold; font-size: 1.1rem; }}
        </style>
    </head>
    <body>
        <div class="container">
            <h1>نتایج جستجوی هتل‌های {city}</h1>
            
            <div class="stats-box">
                <div>منبع تامین داده: <span class="badge">{source}</span></div>
                <div class="time">زمان پاسخگویی: {duration:.3f} ثانیه</div>
            </div>
            
            <div class="grid">
                {cards_html if data else "<p>هتلی در این شهر یافت نشد.</p>"}
            </div>
        </div>
    </body>
    </html>
    """
    return html_content


@app.get("/search/{city}", response_class=HTMLResponse)
def search_hotels(city: str):
    start_time = time.time() # شروع محاسبه زمان
    
    city_key = city.lower()
    cached_data = cache.get(city_key)
    
    # حالت اول: داده در کش وجود دارد
    if cached_data:
        duration = time.time() - start_time
        return create_html_template(
            city=city.capitalize(), 
            source="Redis Cache ⚡", 
            data=json.loads(cached_data), 
            duration=duration
        )
    
    # حالت دوم: داده در کش نیست (مراجعه به دیتابیس)
    time.sleep(2) # شبیه‌سازی کندی
    results = mock_database.get(city_key, [])
    
    if results:
        cache.setex(city_key, 60, json.dumps(results)) # ذخیره در کش
        
    duration = time.time() - start_time
    return create_html_template(
        city=city.capitalize(), 
        source="Database 🐢", 
        data=results, 
        duration=duration
    )
