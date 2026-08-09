from employee_database import EMPLOYEE_NAMES

from fastapi import FastAPI, HTTPException
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from pydantic import BaseModel
import requests
from dotenv import load_dotenv
import os



def send_line_message(message: str):

    url = "https://api.line.me/v2/bot/message/push"

    headers = {
        "Content-Type": "application/json",
        "Authorization": f"Bearer {LINE_CHANNEL_ACCESS_TOKEN}"
    }

    data = {
        "to": LINE_GROUP_ID,
        "messages": [
            {
                "type": "text",
                "text": message
            }
        ]
    }

    response = requests.post(
        url,
        headers=headers,
        json=data
    )

    print("LINE message response:")
    print(response.status_code)
    print(response.text)

    return response




app = FastAPI()


load_dotenv()

LINE_CHANNEL_ACCESS_TOKEN = os.getenv("LINE_CHANNEL_ACCESS_TOKEN")
LINE_CLIENT_ID = os.getenv("LINE_CLIENT_ID")
LINE_GROUP_ID = os.getenv("LINE_GROUP_ID")
LIFF_ID = os.getenv("LIFF_ID")

print(
    "LINE token loaded:",
    LINE_CHANNEL_ACCESS_TOKEN is not None
)


app.mount(
    "/static",
    StaticFiles(directory="frontend"),
    name="static"
)


class ClockInRequest(BaseModel):
    id_token: str


@app.get("/")
def home():
    return FileResponse("frontend/index.html")





@app.post("/api/clock-in")
def clock_in(request: ClockInRequest):
    response = requests.post(
        "https://api.line.me/oauth2/v2.1/verify",
        data={
            "id_token": request.id_token,
            "client_id": LINE_CLIENT_ID
        }
    )

    if response.status_code != 200:
        raise HTTPException(
            status_code=401,
            detail="Invalid LINE ID token."
        )

    line_user = response.json()

    employee_name = line_user.get("name")

    line_user_id = line_user.get("sub")

    registered_name = EMPLOYEE_NAMES.get(line_user_id)
    if registered_name:
        notification_name = registered_name
    else:
        notification_name = f"{employee_name} (ไม่ได้ลงทะเบียน)"


    from datetime import datetime
    now = datetime.now()
    clock_in_time = now.strftime("%H:%M")

    print("Verified LINE user:")
    print("User ID:", line_user_id)
    print("Display name:", employee_name)
    print("Clock-in time:", clock_in_time)


    thai_months = [
        "มกราคม",
        "กุมภาพันธ์",
        "มีนาคม",
        "เมษายน",
        "พฤษภาคม",
        "มิถุนายน",
        "กรกฎาคม",
        "สิงหาคม",
        "กันยายน",
        "ตุลาคม",
        "พฤศจิกายน",
        "ธันวาคม"
    ]

    clock_in_date = (
        f"{now.day} "
        f"{thai_months[now.month - 1]} "
        f"{now.year + 543}"
    )


    send_line_message(
        f"{clock_in_date}\n"
        f"{notification_name} เข้างานเวลา {clock_in_time}"
    )

    return {
        "message": f"{employee_name} เข้างานเวลา {clock_in_time}"
    }





@app.post("/webhook")
async def webhook(event: dict):
    print("===== WEBHOOK RECEIVED =====")
    print(event)

    return {"status": "ok"}



# @app.get("/test-line")
# def test_line():

#     response = send_line_message(
#         "Test notification of the clock-in system from python FastAPI"
#     )

#     if response.status_code != 200:
#         raise HTTPException(
#             status_code=500,
#             detail="Failed to send LINE message"
#         )

#     return {
#         "message": "LINE test message sent successfully"
#     }