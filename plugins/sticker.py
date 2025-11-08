import os
import random
from bot import Bot
from pyrogram import filters
from ffmpeg.asyncio import FFmpeg
from pyrogram.types import Message

from settings import Settings


async def convert(path: str):
    output_path = path.replace(".webp", ".webm")
    ffmpeg = (
        FFmpeg()
        .option("y")
        .input(path)
        .output(
            output_path,
            vcodec="libvpx-vp9",
            pix_fmt="yuva420p",
            **{"auto-alt-ref": 0}
        )
    )

    await ffmpeg.execute()
    return output_path


@Bot.on_message(Settings.IS_ADMIN & filters.sticker)
async def sticker(_, message: Message):
    if message.sticker.is_animated:
        await message.reply("Animated stickers are not supported.")
        return

    extension = ".webm" if message.sticker.is_video else ".webp"
    file_name = f"{random.randint(10_000_000, 99_999_999)}{extension}"
    file_path = await message.download(file_name)
    await message.reply(f"Emoji: `{message.sticker.emoji}`")
    await message.reply_document(file_path, force_document=True)

    if not message.sticker.is_video:
        output_path = await convert(file_path)
        await message.reply_document(output_path, force_document=True)
        os.remove(output_path)

    os.remove(file_path)


__all__ = ("sticker",)
__plugin__ = True
__bot_only__ = False
