"""Language packs hold the words and voices: moving them out changed no behaviour."""

import re

import pytest

from ultron import languages, ultron_voice
from ultron.server import assistant_tools, ultron_brain

PT_YES = (
    "sim|isso|claro|pode (mandar|enviar|ir)|manda( ver)?|beleza|ok|confirm(o|a)|"
    "com certeza|faz( isso)?|pode sim"
)
PT_YES_AND = "sim|claro|pode (?:mandar|enviar|ir)|beleza|ok"
PT_NO = "n[aã]o|cancela(r)?|para|pare|espera|deixa (pra lá|quieto)"


def test_english_loads_first_and_checked_packs_after_it():
    checked = [c for c, p in languages.packs().items() if p["checked_by"]]
    assert checked == ["en", "hi", "pt"] and list(languages.packs())[0] == "en"


def test_the_confirmation_pattern_is_exactly_what_it_was_before_the_packs():
    old = (
        r"^\s*(yes|yeah|yep|yup|ok(ay)?|sure|send( it| now)?|go ahead|"
        r"confirm(ed)?|do it|"
        r"haan?|ha|ji|bhej( do|o)?|haan bhej( do)?|"
        + PT_YES
        + r")\b[\s.!,]*"
        r"((please|sir|ultron)[\s.!,]*){0,2}$"
    )
    assert ultron_brain._YES.pattern == old
    assert (
        ultron_brain._NO.pattern
        == r"^\s*(no|nope|nah|cancel|stop|don'?t|mat|nahi|rehne do|" + PT_NO + r")\b"
    )
    assert (
        ultron_brain._YES_AND.pattern
        == r"^\s*(yes|yeah|yep|ok(ay)?|sure|go ahead|haan?|" + PT_YES_AND + r")\b[\s,.!]*(.*)$"
    )


@pytest.mark.parametrize(
    "said", ["yes", "Yes, please, Ultron", "haan bhej do", "ji", "go ahead sir"]
)
def test_yes_phrases_still_approve(said):
    assert ultron_brain._YES.match(said)


@pytest.mark.parametrize("said", ["ok what will that do", "open notepad", "nahi"])
def test_other_phrases_do_not_approve(said):
    assert not ultron_brain._YES.match(said)


def test_remember_forget_remind_words_are_unchanged():
    for kind, said in [
        ("remember", "please remember my plate"),
        ("remember", "yaad rakh lo"),
        ("forget", "forget the code"),
        ("forget", "bhool jao"),
        ("remind", "remind me at five"),
        ("remind", "yaad dila dena"),
    ]:
        assert re.search(rf"\b({languages.phrases(kind)})\b", said, re.I), said
    assert not re.search(rf"\b({languages.phrases('forget')})\b", "open my mail")
    assert assistant_tools.languages is languages


def test_the_hindi_voice_and_detection_come_from_the_pack():
    assert ultron_voice.HINDI_VOICE == "hi-IN-MadhurNeural"
    assert ultron_voice.is_hindi("नमस्ते सर")
    assert ultron_voice.is_hindi("Haan, sir, Vishal sir ne kiya hai. Koi aur baat?")
    assert not ultron_voice.is_hindi("Open my email and read the latest message.")


@pytest.mark.parametrize(
    "said",
    ["sim", "Pode mandar", "pode sim, Ultron", "manda ver", "Claro!", "com certeza"],
)
def test_portuguese_yes_phrases_approve(said):
    assert ultron_brain._YES.match(said)


@pytest.mark.parametrize(
    "said", ["não pode", "pode", "vai", "claro que não", "isso não", "para mim"]
)
def test_portuguese_phrases_that_are_not_a_yes(said):
    assert not ultron_brain._YES.match(said)


@pytest.mark.parametrize("said", ["não", "Nao", "pare", "deixa pra lá", "não pode"])
def test_portuguese_no_phrases_refuse(said):
    assert ultron_brain._NO.match(said)


def test_portuguese_remember_forget_remind_words():
    for kind, said in [
        ("remember", "lembra que minha placa é ABC"),
        ("remember", "guarda isso"),
        ("forget", "esquece a senha"),
        ("remind", "me lembra de ligar amanhã"),
        ("remind", "me acorda às sete"),
    ]:
        assert re.search(rf"\b({languages.phrases(kind)})\b", said, re.I), said
    assert not re.search(rf"\b({languages.phrases('remember')})\b", "me lembra de ligar")
