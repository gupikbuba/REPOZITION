import os
import random
from pathlib import Path

import vk_api
from dotenv import load_dotenv
from vk_api.bot_longpoll import VkBotEventType, VkBotLongPoll
from openpyxl import Workbook, load_workbook

load_dotenv()
TOKEN = os.getenv("VK_GROUP_TOKEN")
GROUP_ID = int(os.getenv("VK_GROUP_ID", "0"))
TASKS_FILE = Path("tasks.xlsx")

def ensure_tasks_file():
    if TASKS_FILE.exists():
        return
    workbook = Workbook()
    sheet = workbook.active
    sheet.append(["topik", "task"])
    sheet.append(["python", "напиши функцию, которая считает буквы в строке"])
    sheet.append(["vk", "добавь кнопку помощь в клавиатуру бота"])
    sheet.append(["logic", "добавь проверку пустого сообщения перед обработкой"])
    workbook.save(TASKS_FILE)

def get_random_task():
    workbook = load_workbook(TASKS_FILE)
    sheet = workbook.active
    rows = list(sheet.iter_rows(min_row = 2, values_only = True))
    topik, task = random.choice(rows)
    return f"{topik}: {task}"

def send_message(vk, peer_id, text):
    vk.messages.send(peer_id=peer_id, message=text, random_id=random.randint(1, 2_147_483_647),)



def main():
    ensure_tasks_file()
    vk_session = vk_api.VkApi(token=TOKEN)
    vk = vk_session.get_api()
    longpoll = VkBotLongPoll(vk_session, GROUP_ID)

    for event in longpoll.listen():
        if event.type == VkBotEventType.MESSAGE_NEW:
            message = event.object.message
            text = message.get("text", "").strip().lower()
            answer = get_random_task() if text == "задание" else "напиши задание"

            send_message(vk, message["peer_id"], answer)

if __name__ == "__main__":
    main()