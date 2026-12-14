from typing import NamedTuple
from urllib.parse import quote

from . import config


class Face(NamedTuple):
    file: str  # archivo dentro de Faces/
    hint: str  # descripcion que se le da a la IA para elegir la emocion


# Clave = emocion que devuelve la IA. Los archivos de Faces/ se usan con su nombre exacto (incluido "Exited.png").
FACES = {
    "neutral": Face("Main.png", "tranquilo, normal, sin una emocion marcada"),
    "happy": Face("^^.png", "contento, carinoso, amable"),
    "laughing": Face("XD.png", "algo muy gracioso, risa"),
    "excited": Face("Exited.png", "emocionado, entusiasmado, nervioso de emocion"),
    "deadpan": Face("o_o.png", "inexpresivo, confundido, sin palabras, sarcasmo seco"),
    "tired": Face("v_v.png", "cansado, aburrido, resignado, con sueno"),
    "sad": Face("T_T.png", "triste, decepcionado"),
    "crying": Face("TmT.png", "llorando, muy triste o conmovido hasta las lagrimas"),
    "worried": Face("ToCry.png", "preocupado, a punto de llorar, con miedo"),
    "dizzy": Face("@m@.png", "mareado, abrumado, caos total"),
    "surprised": Face("surprised.png", "sorprendido, asombrado"),
}
DEFAULT_EMOTION = "neutral"


def normalize_emotion(emotion: object) -> str:
    if isinstance(emotion, str):
        emotion = emotion.strip().lower()
        if emotion in FACES:
            return emotion
    return DEFAULT_EMOTION


def face_url(emotion: str, base_url: str | None = None) -> str:
    base = (base_url or config.FACES_BASE_URL).rstrip("/") + "/"
    return base + quote(FACES[normalize_emotion(emotion)].file)
