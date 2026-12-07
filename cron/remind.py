import asyncio
import os
import sys
from datetime import date

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

try:
    from config import ADMIN_IDS, BOT_TOKEN
except KeyError as e:
    print(f"FATAL: missing env var {e} in .env, aborting remind")
    sys.exit(1)

from telegram import Bot
from telegram.error import Forbidden

import messages
from database.queries import delete_client, get_clients_due_for_reminder, set_needs_reminder
from database.schema import init_db
from logger import get_logger
from payment import payment_due_tomorrow, payment_recipients

log = get_logger("remind")


async def notify_admins(bot: Bot, text: str) -> None:
    for admin_id in ADMIN_IDS:
        try:
            await bot.send_message(chat_id=admin_id, text=text)
        except Exception:
            pass


async def send_payment_reminder(bot: Bot) -> None:
    due = payment_due_tomorrow(date.today())
    if not due:
        return
    for chat_id in payment_recipients():
        try:
            await bot.send_message(chat_id=chat_id, text=messages.payment_reminder(due))
            log.info(f"Payment reminder sent (chat_id={chat_id}, due={due})")
        except Exception as e:
            log.error(f"Failed to send payment reminder (chat_id={chat_id}): {e}")


async def main():
    init_db()
    bot = Bot(token=BOT_TOKEN)
    clients = get_clients_due_for_reminder()
    log.info(f"Reminder job started — {len(clients)} client(s) due")
    async with bot:
        for client in clients:
            try:
                await bot.send_message(
                    chat_id=client.chat_id,
                    text=messages.morning_reminder(client.name),
                )
                set_needs_reminder(client.chat_id, True)
                log.info(f"Reminder sent: {client.name} (chat_id={client.chat_id}, interval={client.interval_days}d)")
            except Forbidden:
                log.warning(f"Blocked by user: {client.name} (chat_id={client.chat_id}) — removing from DB")
                delete_client(client.chat_id)
                await notify_admins(bot, messages.client_blocked(client.name, client.phone))
            except Exception as e:
                log.error(f"Failed to send reminder to {client.name} (chat_id={client.chat_id}): {e}")
        await send_payment_reminder(bot)
    log.info("Reminder job finished")


asyncio.run(main())
