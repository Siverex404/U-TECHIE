import asyncio
import random

from utechie import config
from utechie.ai import PING, RANDOM, REPLY, build_system_prompt, parse_ai_reply
from utechie.cogs.chat import roll
from utechie.faces import DEFAULT_EMOTION, FACES, face_url, normalize_emotion
from utechie.storage import Prefs, Storage


def test_parse_valid_json():
    reply = parse_ai_reply('{"emotion": "happy", "text": " hola! "}')
    assert reply == ("happy", "hola!")


def test_parse_json_wrapped_in_text():
    reply = parse_ai_reply('Claro:\n{"emotion": "sad", "text": "ay"}')
    assert reply == ("sad", "ay")


def test_parse_unknown_emotion_falls_back_to_neutral():
    assert parse_ai_reply('{"emotion": "furious", "text": "hey"}').emotion == DEFAULT_EMOTION


def test_parse_plain_text_and_empty():
    assert parse_ai_reply("solo texto") == (DEFAULT_EMOTION, "solo texto")
    assert parse_ai_reply('{"emotion": "happy", "text": ""}') is None
    assert parse_ai_reply("") is None
    assert parse_ai_reply(None) is None


def test_system_prompt_lists_every_emotion_and_size_pref():
    prompt = build_system_prompt("U-TECHIE", RANDOM, "una sola oracion")
    assert all(f'"{name}"' in prompt for name in FACES)
    assert "una sola oracion" in prompt
    assert "una sola oracion" not in build_system_prompt("U-TECHIE", PING)
    assert build_system_prompt("U-TECHIE", REPLY) != build_system_prompt("U-TECHIE", PING)
    assert all(f"{config.MAX_WORDS} palabras" in build_system_prompt("U-TECHIE", k) for k in (PING, REPLY, RANDOM))


def test_face_urls_are_encoded():
    assert face_url("happy", "https://x.test/Faces") == "https://x.test/Faces/%5E%5E.png"
    assert face_url("dizzy", "https://x.test/Faces/") == "https://x.test/Faces/%40m%40.png"
    assert face_url("nope", "https://x.test/Faces/") == "https://x.test/Faces/Main.png"
    assert normalize_emotion(" HAPPY ") == "happy"


def test_roll_odds():
    rng = random.Random(1234)
    n = 24000
    assert abs(sum(roll(8, rng) for _ in range(n)) / n - 1 / 8) < 0.01
    assert abs(sum(roll(12, rng) for _ in range(n)) / n - 1 / 12) < 0.01


def test_storage_prefs_are_per_user():
    async def run():
        db = Storage(":memory:")
        assert await db.get_prefs(1) == Prefs()
        assert await db.toggle_no_reply(1) is True
        assert (await db.get_prefs(2)).no_reply is False  # otro usuario no se ve afectado
        await db.set_message_size(1, "una oracion")
        assert await db.get_prefs(1) == Prefs(True, "una oracion")
        assert await db.toggle_no_reply(1) is False
        await db.set_message_size(1, None)
        assert await db.get_prefs(1) == Prefs()
        await db.set_message_size(3, "corto")  # usuario sin fila previa
        assert await db.get_prefs(3) == Prefs(False, "corto")

    asyncio.run(run())
