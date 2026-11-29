import pytest
from pydantic import ValidationError

from video_renderer.api import LessonVideo, ResearchedLessonVideo, episode_model


def test_only_researched_lesson_requires_storyboard_identity():
    old = {"lesson_contract": "daily/3"}
    new = {"lesson_contract": "research/1"}
    assert episode_model(old) is LessonVideo
    assert episode_model(new) is ResearchedLessonVideo
    with pytest.raises(ValidationError) as error:
        ResearchedLessonVideo.model_validate({**new, "storyboard_sha256": "not-a-hash"})
    assert any(item["loc"] == ("storyboard_sha256",) for item in error.value.errors())
