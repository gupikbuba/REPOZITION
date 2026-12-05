import os
import random

import vk_api
from dotenv import load_dotenv
from vk_api.bot_longpoll import VkBotEventType, VkBotLongPoll

load_dotenv()
TOKEN = os.getenv("VK_GROUP_TOKEN")
GROUP_ID = int(os.getenv("VK_GROUP_ID", "0"))
ADMIN_IDS = {int(value) for value in os.getenv("VK_ADMIN_IDS", "").split(",") if value.strip().isdigit()}
SUBSCRIBERS = set()

def send_message(vk, peer_id, text):
    vk.messages.send(peer_id=peer_id, message=text, random_id=random.randint(1, 2_147_483_647))

def main():
    vk_session = vk_api.VkApi(token=TOKEN)
    vk = vk_session.get_api()
    longpoll = VkBotLongPoll(vk_session, GROUP_ID)

    for event in longpoll.listen():
        if event.type != VkBotEventType.MESSAGE_NEW:
            continue
        message = event.object.message
        text = message.get("text", "").strip()
        user_id = message["from_id"]
        peer_id = message["peer_id"]

        if text.lower() == "подписаться":
            SUBSCRIBERS.add(peer_id)
            send_message(vk, peer_id, "Вы подписались на учебную рассылку.")
        elif text.lower() == "отписаться":
            SUBSCRIBERS.discard(peer_id)
            send_message(vk, peer_id, "Вы отписались от учебной рассылки.")
        elif text.lower().startswith("рассылка ") and user_id in ADMIN_IDS:
            announcement = text[9:]
            for subscriber_peer_id in SUBSCRIBERS:
                send_message(vk, subscriber_peer_id, "Новость: " + announcement)
            send_message(vk, peer_id, f"Отправлено: {len(SUBSCRIBERS)}")
        else:
            send_message(vk, peer_id, "Команды: подписаться, отписаться. Админ: рассылка текст")

if __name__ == "__main__":
    main()
