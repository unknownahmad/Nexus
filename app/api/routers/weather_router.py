from fastapi import APIRouter, HTTPException
import httpx

router = APIRouter()

@router.get("/check-weather")
async def get_weather():
    url = "https://api.open-meteo.com/v1/forecast?latitude=41.3887&longitude=2.159&current_weather=true"
    
    try:
        async with httpx.AsyncClient(timeout=5) as client:
            response = await client.get(url)
            response.raise_for_status()
            data = response.json()
        weather_code = data["current_weather"]["weathercode"]
        temperature = data["current_weather"]["temperature"]
    except (httpx.HTTPError, ValueError, KeyError):
        raise HTTPException(status_code=503, detail="Weather service unavailable")
    
    if weather_code > 50:
        return {
            "safe": False, 
            "temperature": temperature,
            "message": f"It's {temperature}°C and raining! Outdoor gear booking is restricted."
        }
        
    return {
        "safe": True, 
        "temperature": temperature,
        "message": f"Weather is clear and {temperature}°C."
    }