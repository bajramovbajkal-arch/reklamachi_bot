import os
from dotenv import load_dotenv

load_dotenv()

BOT_TOKEN = os.getenv("BOT_TOKEN")
ADMIN_ID = int(os.getenv("ADMIN_ID", "0"))
ADMIN_PASSWORD = os.getenv("ADMIN_PASSWORD")
CHANNEL_1 = os.getenv("CHANNEL_1") # @ssaburov1
CHANNEL_2 = os.getenv("CHANNEL_2") # @durov
BOT_NAME = os.getenv("BOT_NAME")   # @mymanga_bot
PLASTIC_CARD = os.getenv("PLASTIC_CARD")
ADMIN_USERNAME = os.getenv("ADMIN_USERNAME", "@muxash277")
