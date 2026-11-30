import pytest

from video_renderer.timeline import TimingReview, bind, cue_sample


def word(text, start, end):
    return {"word": text, "start": start, "end": end}


def test_fused_decimal_requires_independent_evidence_for_the_point():
    script = [{"id": "u", "text": "5.25."}]
    forced = [word("525", 1, 2)]
    recognized = [word(" 5", 1, 1.3), word(".25,", 1.3, 2)]
    bound = bind(script, forced, recognized)
    assert cue_sample({"utterance_id": "u", "phrase": "5.25"}, bound) == 48000
    with pytest.raises(TimingReview, match="internal boundary"):
        cue_sample({"utterance_id": "u", "phrase": "25"}, bound)


@pytest.mark.parametrize("recognized", [
    [word(" 525", 1, 2)],
    [word(" 5.35", 1, 2)],
    [word(" 5.25", 8, 9)],
    None,
])
def test_ambiguous_fused_decimal_is_not_accepted(recognized):
    script = [{"id": "u", "text": "5.25."}]
    with pytest.raises(TimingReview, match="alignment token mismatch"):
        bind(script, [word("525", 1, 2)], recognized)


def test_integer_and_already_aligned_decimal_keep_working():
    assert bind([{"id": "u", "text": "525."}], [word("525", 1, 2)])["u"][0] == ["525"]
    assert bind([{"id": "u", "text": "7.50."}], [word("7.50", 1, 2)])["u"][0] == ["7", "50"]
