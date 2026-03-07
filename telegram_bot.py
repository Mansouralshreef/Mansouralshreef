import logging
import os
import re
from telegram import Update
from telegram.ext import Application, CommandHandler, MessageHandler, filters, ContextTypes

# إعداد التسجيل
logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)
logger = logging.getLogger(__name__)

# النسب: 500 مل = 34 جرام سكر و 7 جرام شاي
SUGAR_PER_500ML = 34
TEA_PER_500ML = 7

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    await update.message.reply_text('مرحباً بك! أنا بوت لحساب كمية السكر والشاي. أرسل لي كمية الماء (بالمليلتر أو اللتر) وسأخبرك بالكميات المناسبة.')

async def calculate_ingredients(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    try:
        text = update.message.text
        water_amount_ml = 0

        # تحويل الأرقام العربية إلى إنجليزية
        arabic_numbers = {'٠': '0', '١': '1', '٢': '2', '٣': '3', '٤': '4', '٥': '5', '٦': '6', '٧': '7', '٨': '8', '٩': '9'}
        for arabic, english in arabic_numbers.items():
            text = text.replace(arabic, english)

        # البحث عن كمية الماء باللترات (لتر، لترين، نص لتر، ربع لتر)
        if 'لترين' in text:
            water_amount_ml = 2000
        elif 'لتر ونص' in text or '1.5 لتر' in text:
            water_amount_ml = 1500
        elif 'نص لتر' in text or '0.5 لتر' in text:
            water_amount_ml = 500
        elif 'ربع لتر' in text or '0.25 لتر' in text:
            water_amount_ml = 250
        else:
            # البحث عن الأرقام متبوعة بـ 'لتر' أو 'مل'
            match_liter = re.search(r'(\d+(?:\.\d+)?)\s*(لتر|liter)', text, re.IGNORECASE)
            match_ml = re.search(r'(\d+)\s*(مل|ml|مليلتر|milliliter)', text, re.IGNORECASE)

            if match_liter:
                amount = float(match_liter.group(1))
                water_amount_ml = amount * 1000
            elif match_ml:
                water_amount_ml = int(match_ml.group(1))
            else:
                # إذا أدخل المستخدم رقم فقط بدون وحدة (100 أو أكثر)، نعتبره بالملي لتر
                match_number = re.search(r'(\d+(?:\.\d+)?)', text)
                if match_number:
                    amount = float(match_number.group(1))
                    if amount >= 100:
                        water_amount_ml = amount

        if water_amount_ml > 0:
            sugar_grams = (water_amount_ml / 500) * SUGAR_PER_500ML
            tea_grams = (water_amount_ml / 500) * TEA_PER_500ML
            response = f'لـ {water_amount_ml} مل من الماء، ستحتاج إلى:\n- {sugar_grams:.2f} جرام سكر\n- {tea_grams:.2f} جرام شاي'
        elif any(word in text for word in ['شكرا', 'شكرًا', 'شكرا لك', 'جزاك الله خير', 'تسلم']):
            response = 'عفواً، يسعدني خدمتك!'
        else:
            response = 'عذراً، لم أفهم كمية الماء. يرجى إدخالها بالمليلتر أو اللتر (مثال: 1000 مل، 1 لتر، لتر ونص).'

        await update.message.reply_text(response)
    except Exception as e:
        logger.error(f'حدث خطأ أثناء معالجة الرسالة: {e}')
        await update.message.reply_text('عذراً، حدث خطأ غير متوقع. يرجى المحاولة مرة أخرى.')

def main() -> None:
    token = os.getenv('BOT_TOKEN')
    if not token:
        print("Error: BOT_TOKEN environment variable not set.")
        return

    application = Application.builder().token(token).build()

    application.add_handler(CommandHandler("start", start))
    application.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, calculate_ingredients))

    application.run_polling()

if __name__ == '__main__':
    main()
