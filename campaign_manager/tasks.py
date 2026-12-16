import asyncio
import logging
import threading

from django.conf import settings
from django.core.mail import send_mail

logger = logging.getLogger(__name__)

def run_async_task(coro):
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

async def process_session_chronicles_async(session_id: int):
    await asyncio.sleep(0.2)

    def _sync_db_work():
        from chronicles.models import GameSession

        session = (GameSession.objects.select_related('featured_quest','dungeon_master')
                   .prefetch_related('attendees')
                   # .filter(session_id=session_id)
                   .filter(pk=session_id)
                   .first()
        )
        if not session:
            return

        if session.featured_quest and session.featured_quest.status == 'DISCOVERED':
            session.featured_quest.status = 'IN_PROGRESS'
            session.featured_quest.save(update_fields=['status'])

        # attendee_names = ", ".join(c.name for c in session.attendees.all()) or None
        attendee_names = ", ".join(c.name for c in session.attendees.all()) or "None"
        logger.info(
            f"Async Chornicle Processed [Session {session.pk} - {session.title}: {session.xp_awarded} XP,"
            f"{session.gold_awarded} GP awarded to {attendee_names}."
        )

    await asyncio.to_thread(_sync_db_work)