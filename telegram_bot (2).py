"""
Telegram Bot for Student Services with Paid Features
===================================================

This script provides a skeleton implementation of a Telegram bot that
serves university students.  It offers free features (such as
information about universities) and paid digital services (for
example, detailed summaries, full course reviews or exam preparation
materials).  The paid services use **Telegram Stars**, the virtual
currency introduced by Telegram in 2024 for digital goods and
services.  Users acquire Stars via the Telegram app and can spend
them in the bot; the merchant can later convert them to Toncoins via
Fragment according to Telegram’s rules.

The implementation uses the ``python-telegram-bot`` library.  It
demonstrates:

- setting up command handlers for free services;
- sending invoices in Stars (`currency='XTR'`) for paid services;
- handling the pre‑checkout query and successful payment callback;
- delivering the purchased digital good to the user.

**Note:**  This file is intended as an example and does not include
database storage or production‑grade error handling.  Fill in the
variables ``BOT_TOKEN`` and ``PAYMENT_PROVIDER_TOKEN`` with your own
values.  The payment provider token should be an empty string for
digital goods, as recommended by Telegram’s API【310283071552078†L123-L135】.
"""

from __future__ import annotations

import logging
from dataclasses import dataclass
from typing import Dict, List

from telegram import (
    Update,
    InlineKeyboardButton,
    InlineKeyboardMarkup,
    LabeledPrice,
)
from telegram.ext import (
    Application,
    CallbackContext,
    CommandHandler,
    CallbackQueryHandler,
    PreCheckoutQueryHandler,
    MessageHandler,
    filters,
)


# Enable logging
logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s", level=logging.INFO
)
logger = logging.getLogger(__name__)


# ===============================
# Configuration
# ===============================

# Replace this with your bot’s token from @BotFather.  Treat it like a
# password and keep it secret【846756523324763†L115-L129】.
# Telegram Bot API token obtained from BotFather. Treat this as secret.
BOT_TOKEN: str = "7953015811:AAEYfuZ37qQ1M-bAW90axdPiPEi7oRsItjQ"

# For digital goods paid in Telegram Stars, provider_token can be an
# empty string.  It is only required for physical goods【310283071552078†L123-L135】.
PAYMENT_PROVIDER_TOKEN: str = ""  # leave blank for digital services

# Prices (in stars): define the cost of each service.  The unit is
# specified in terms of the minor units of Stars (1 star = 100
# subunits), similar to how cents are represented in USD.  For
# example, 1000 means 10 Stars.  Adjust prices as needed.
PRICES: Dict[str, int] = {
    "summary": 200,         # 2 Stars for a summary
    "review": 500,          # 5 Stars for a full review
    "exam_solutions": 800,  # 8 Stars for exam solutions
}


# ===============================
# Data classes
# ===============================

@dataclass
class Service:
    """Represents a digital service offered by the bot."""

    name: str
    description: str
    price: int  # price in the smallest units of Stars (e.g., 100 = 1 Star)

    def to_labeled_price(self) -> LabeledPrice:
        """Return a Telegram LabeledPrice for the invoice."""
        return LabeledPrice(label=self.description, amount=self.price)


# Build the list of services
SERVICES: Dict[str, Service] = {
    key: Service(
        name=key,
        description=f"{key.replace('_', ' ').title()} service",
        price=value,
    )
    for key, value in PRICES.items()
}


# ===============================
# Command handlers
# ===============================

async def start(update: Update, context: CallbackContext) -> None:
    """Send a welcome message and list available commands."""
    user = update.effective_user
    welcome_text = (
        f"مرحباً {user.first_name}!\n\n"
        "هذا البوت يقدم خدمات طلابية متنوعة.\n"
        "الأوامر المتاحة:\n"
        "/universities – عرض قائمة الجامعات والمعلومات العامة\n"
        "/resources – مصادر مجانية وأدوات مفيدة للطلاب\n"
        "/services – عرض الخدمات المدفوعة المتاحة\n"
        "/order – كيفية طلب ملخص أو مراجعة مخصصة\n"
        "/contact – معلومات حسابات التواصل الاجتماعي\n"
        "/help – المساعدة\n"
    )
    await update.message.reply_text(welcome_text)


async def help_command(update: Update, context: CallbackContext) -> None:
    """Provide help information."""
    help_text = (
        "استخدم الأوامر التالية:\n"
        "/universities – عرض الجامعات والخدمات المجانية\n"
        "/resources – قائمة مصادر مجانية (روابط ومحاضرات)\n"
        "/services – قائمة الخدمات المدفوعة وأسعارها\n"
        "/order – لطلب ملخص أو مراجعة مخصصة، اتبع التعليمات\n"
        "/contact – حسابات التواصل الخاصة بنا للاستفسار\n"
        "عند اختيار خدمة مدفوعة، سيتم إرسال فاتورة لك للتسديد عبر نجوم تيليجرام.\n"
    )
    await update.message.reply_text(help_text)


async def universities_command(update: Update, context: CallbackContext) -> None:
    """Return a placeholder list of universities and free info."""
    # In a real implementation, this would query a database or API
    universities_info = (
        "الجامعات المتوفرة:\n"
        "- جامعة صنعاء: أوقات الدوام، شروط القبول، معلومات المكتبة.\n"
        "- جامعة عدن: أوقات الدوام، روابط التخصصات، خدمات الدعم.\n"
        "- جامعة تعز: خدمات التسجيل، مواعيد الاختبارات، وأرقام التواصل.\n"
    )
    await update.message.reply_text(universities_info)


async def resources_command(update: Update, context: CallbackContext) -> None:
    """Return a list of free resources useful to students."""
    # In a real bot, this could be dynamic and fetch from a repository or API.
    resources_info = (
        "مصادر مجانية:\n"
        "- المكتبة الرقمية السعودية: https://dlis.gov.sa\n"
        "- كورسات مجانية من MIT OpenCourseWare: https://ocw.mit.edu\n"
        "- قناة التليجرام الخاصة بالتسريبات والمراجعات: @stepp2024\n"
        "- نماذج اختبارات سابقة على دروب بوكس: https://www.dropbox.com/...\n"
        "\nيمكنك مشاركة مصادر إضافية عبر /contact للتواصل معنا وإضافتها."
    )
    await update.message.reply_text(resources_info)


async def order_command(update: Update, context: CallbackContext) -> None:
    """Provide instructions on how to request custom summaries or reviews."""
    instruction = (
        "لطلب ملخص أو مراجعة مخصصة:\n"
        "1. أرسل لنا اسم المادة والموضوع بالتفصيل.\n"
        "2. اختر نوع الخدمة: ملخص موجز، مراجعة شاملة، حلول اختبارات.\n"
        "3. بعد تأكيد الطلب، سنرسل لك رابط الدفع عبر الخدمات المدفوعة.\n"
        "4. عند إتمام الدفع، سيتم إرسال المحتوى لك عبر البوت مباشرة أو عبر البريد الإلكتروني إذا لزم الأمر.\n"
    )
    await update.message.reply_text(instruction)


async def contact_command(update: Update, context: CallbackContext) -> None:
    """Provide contact information and social media links."""
    contact_info = (
        "للتواصل والاستفسارات:\n"
        "- تيليجرام: @stepp2024\n"
        "- تويتر: https://twitter.com/stepp2024\n"
        "- بريد إلكتروني: support@example.com\n"
        "نرحب باقتراحاتكم وملاحظاتكم لتحسين البوت."
    )
    await update.message.reply_text(contact_info)


async def services_command(update: Update, context: CallbackContext) -> None:
    """Send a list of paid services and their prices with buttons to purchase."""
    keyboard: List[List[InlineKeyboardButton]] = []
    for key, service in SERVICES.items():
        # Convert price to stars for display (100 subunits per star)
        stars = service.price / 100
        button_label = f"{service.description} – {stars} نجمة"
        keyboard.append([
            InlineKeyboardButton(button_label, callback_data=f"buy:{key}"),
        ])
    reply_markup = InlineKeyboardMarkup(keyboard)
    await update.message.reply_text(
        "اختر الخدمة التي ترغب بشرائها:", reply_markup=reply_markup
    )


async def button_callback(update: Update, context: CallbackContext) -> None:
    """Handle button presses for purchasing services."""
    query = update.callback_query
    await query.answer()
    data = query.data
    if data.startswith("buy:"):
        service_key = data.split(":", 1)[1]
        service = SERVICES.get(service_key)
        if not service:
            await query.edit_message_text("خدمة غير معروفة.")
            return
        # Create an invoice for the selected service
        await send_service_invoice(update, context, service)


async def send_service_invoice(
    update: Update, context: CallbackContext, service: Service
) -> None:
    """Send an invoice message using the Telegram payment API."""
    chat_id = (
        update.effective_chat.id if update.effective_chat else update.callback_query.message.chat_id
    )
    title = service.description
    description = (
        f"شراء {service.description}.\n\n"
        "بعد إتمام الدفع بنجاح عبر نجوم تيليجرام (XTR)، سيتم إرسال المحتوى الرقمي مباشرة.\n"
    )
    # Set a unique payload.  This can be used to validate the callback or
    # store state.  For simplicity, we use the service name and user id.
    payload = f"order_{service.name}_{chat_id}"
    currency = "XTR"
    prices = [service.to_labeled_price()]
    try:
        await context.bot.send_invoice(
            chat_id=chat_id,
            title=title,
            description=description,
            payload=payload,
            provider_token=PAYMENT_PROVIDER_TOKEN,
            currency=currency,
            prices=prices,
            need_name=False,
            need_email=False,
            need_phone_number=False,
        )
    except Exception as e:
        logger.error("Failed to send invoice: %s", e)
        await context.bot.send_message(chat_id, "تعذر إنشاء فاتورة. حاول مرة أخرى لاحقاً.")


async def precheckout_callback(update: Update, context: CallbackContext) -> None:
    """Answer the PreCheckoutQuery to confirm the payment."""
    query = update.pre_checkout_query
    # Validate the payload; here we accept all valid invoices
    if query.invoice_payload.startswith("order_"):
        await query.answer(ok=True)
    else:
        # Reject unknown payloads
        await query.answer(ok=False, error_message="طلب دفع غير صالح.")


async def successful_payment_callback(update: Update, context: CallbackContext) -> None:
    """Deliver the purchased service after payment is successful."""
    successful_payment = update.message.successful_payment
    if not successful_payment:
        return
    # Extract information from the successful payment for logging or delivery
    payload = successful_payment.invoice_payload
    chat_id = update.effective_chat.id
    # Simple mapping: the service name is after 'order_' prefix before the user id
    service_name = payload.split("_")[1] if "_" in payload else None
    service = SERVICES.get(service_name) if service_name else None
    if service:
        # Deliver the digital good.  In a real implementation, you would
        # retrieve the file from storage or generate it dynamically.
        await context.bot.send_message(
            chat_id,
            f"تم الدفع بنجاح!\n\n" f"ها هو المحتوى الخاص بخدمة {service.description}. استمتع!",
        )
        # Optionally, you could send a file:
        # await context.bot.send_document(chat_id, document=open('path/to/file.pdf', 'rb'))
    else:
        await context.bot.send_message(chat_id, "تم الدفع لكن لم يتم العثور على الخدمة.")


# ===============================
# Main function
# ===============================

def main() -> None:
    """Start the bot."""
    if BOT_TOKEN == "YOUR_TELEGRAM_BOT_TOKEN":
        raise ValueError(
            "Please set BOT_TOKEN to your bot's token obtained from BotFather."
        )
    application = Application.builder().token(BOT_TOKEN).build()
    # Register handlers
    application.add_handler(CommandHandler("start", start))
    application.add_handler(CommandHandler("help", help_command))
    application.add_handler(CommandHandler("universities", universities_command))
    application.add_handler(CommandHandler("services", services_command))
    application.add_handler(CommandHandler("resources", resources_command))
    application.add_handler(CommandHandler("order", order_command))
    application.add_handler(CommandHandler("contact", contact_command))
    application.add_handler(CallbackQueryHandler(button_callback))
    application.add_handler(PreCheckoutQueryHandler(precheckout_callback))
    # Handle successful payments in messages
    application.add_handler(MessageHandler(filters.SUCCESSFUL_PAYMENT, successful_payment_callback))
    # Run the bot
    logger.info("Bot started. Waiting for updates...")
    application.run_polling(stop_signals=None)


if __name__ == "__main__":
    main()