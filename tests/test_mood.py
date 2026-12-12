from _lib.mood import MOODS, mood_info, mood_score, score_from_sentiment, scrub


def test_every_score_has_an_emoji_and_label():
    assert sorted(MOODS) == list(range(1, 11))
    for score in MOODS:
        info = mood_info(score)
        assert info["score"] == score and info["emoji"] and info["label"]


def test_scores_stay_between_1_and_10():
    assert score_from_sentiment(-5) == 1
    assert score_from_sentiment(5) == 10
    assert score_from_sentiment(0) == 5
    assert mood_info(99)["score"] == 10 and mood_info(-3)["score"] == 1


def test_sad_news_scores_low_and_happy_news_scores_high():
    sad = mood_score("Six soldiers killed in drone attack, dozens wounded.")
    happy = mood_score("Team wins championship in a record victory, fans celebrate.")
    assert sad <= 3
    assert happy >= 8


def test_neutral_or_empty_text_is_in_the_middle():
    assert mood_score("") == 5
    assert mood_score("The committee will meet on Tuesday to discuss the budget.") == 5


def test_game_titles_do_not_sound_sad():
    assert mood_score("Resident Evil Fragments Announced") >= 5
    assert mood_score("Mortal Kombat tournament returns this summer") >= 5


def test_names_in_the_middle_of_a_sentence_are_ignored():
    assert "Evil" not in scrub("Fans cheered for Evil Dead on opening night")
    assert scrub("Stock Futures Dip After Broad Sell-Off") == "Stock Futures Dip After Broad Sell-Off"  # Title Case is kept
