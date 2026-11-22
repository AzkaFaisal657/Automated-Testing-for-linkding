import pytest
from pages.bookmark_form_page import BookmarkFormPage
from pages.bookmarks_page import BookmarksPage

URL = "https://example.com"


@pytest.mark.ui
def test_search_by_word_in_title_returns_matching_bookmark(logged_in_driver, unique_title):
    target_title = f"{unique_title}-alpha"
    other_title = f"{unique_title}-beta"

    form = BookmarkFormPage(logged_in_driver).load()
    form.add_bookmark(f"{URL}/{target_title}", title=target_title)
    form.load().add_bookmark(f"{URL}/{other_title}", title=other_title)

    bookmarks = BookmarksPage(logged_in_driver).load()
    bookmarks.wait_for_bookmark(target_title)
    bookmarks.wait_for_bookmark(other_title)

    bookmarks.search("alpha")
    bookmarks.wait_for_bookmark(target_title)

    titles = bookmarks.titles()
    assert target_title in titles
    assert other_title not in titles


@pytest.mark.ui
def test_search_term_with_no_matches_shows_empty_state(logged_in_driver):
    bookmarks = BookmarksPage(logged_in_driver).load()
    bookmarks.search("xyznonexistentterm12345")

    assert bookmarks.is_empty_state_displayed()
    assert "You have no bookmarks yet" in bookmarks.empty_state_text()


@pytest.mark.ui
def test_click_tag_in_sidebar_filters_list(logged_in_driver, unique_title):
    unique_tag = f"tag{unique_title[-6:]}"
    target_title = f"{unique_title}-tagged"
    other_title = f"{unique_title}-untagged"

    form = BookmarkFormPage(logged_in_driver).load()
    form.add_bookmark(f"{URL}/{target_title}", title=target_title, tags=unique_tag)
    form.load().add_bookmark(f"{URL}/{other_title}", title=other_title)

    bookmarks = BookmarksPage(logged_in_driver).load()
    bookmarks.wait_for_bookmark(target_title)
    bookmarks.wait_for_bookmark(other_title)

    bookmarks.filter_by_tag(unique_tag)
    bookmarks.wait_until_gone(other_title)
    bookmarks.wait_for_bookmark(target_title)

    titles = bookmarks.titles()
    assert target_title in titles
    assert other_title not in titles


@pytest.mark.ui
def test_search_with_hash_tag_syntax_filters_by_tag(logged_in_driver, unique_title):
    unique_tag = f"hash{unique_title[-6:]}"
    target_title = f"{unique_title}-hash-tagged"
    other_title = f"{unique_title}-hash-untagged"

    form = BookmarkFormPage(logged_in_driver).load()
    form.add_bookmark(f"{URL}/{target_title}", title=target_title, tags=unique_tag)
    form.load().add_bookmark(f"{URL}/{other_title}", title=other_title)

    bookmarks = BookmarksPage(logged_in_driver).load()
    bookmarks.wait_for_bookmark(target_title)
    bookmarks.wait_for_bookmark(other_title)

    bookmarks.search(f"#{unique_tag}")
    bookmarks.wait_until_gone(other_title)
    bookmarks.wait_for_bookmark(target_title)

    titles = bookmarks.titles()
    assert target_title in titles
    assert other_title not in titles
