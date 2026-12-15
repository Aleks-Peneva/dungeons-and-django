import asyncio
import logging
import threading

from django.conf import settings
from django.core.mail import send_mail

logger = logging.getLogger(__name__)

def run_asyn_task(coro):
    def _runner():
        try:
            asyncio.run(coro)
        except Exception as e:
            logger.exception(f"Async background task failed: {e}")

    # thread = threading.Thread(target=_runner)
    thread = threading.Thread(target=_runner, daemon=True)
    thread.start()
    return thread

async def send_welcome_email_async(user_email: str, display_name: str):
    # await asyncio.sleep(2) # good amount?
    await asyncio.sleep(0.2)
    subject = 'Welcome to West Marches - Campaign Manager'
    message = (
        f"Greetings, weary traveler!\n\n"
        f"Thy name - {display_name} - has been inscribed in The Guild Ledger. "
        "You may now recruit adventuring parties, horde loot and join epic adventures. Safe travels!"
    )

    await asyncio.to_thread(
        send_mail,
        subject,
        message,
        getattr(settings, 'DEFAULT_FROM_EMAIL', 'west@marches.local'),
        [user_email],
        # fail_silently=False,
        fail_silently=True,
    )
    logger.info(f"Sent welcome email to {user_email}")

# TODO: another async task, e.g. gold distribution after session