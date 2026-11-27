import pytest

from config import DEFAULT_TEST_URL
from pages.bookmark_form_page import BookmarkFormPage
from pages.bookmarks_page import BookmarksPage


@pytest.mark.ui
def test_added_bookmark_appears_in_list(logged_in_driver, test_bookmark):
    bookmarks = BookmarksPage(logged_in_driver).load()
    assert test_bookmark["title"] in bookmarks.titles()


@pytest.mark.ui
def test_added_bookmark_shows_tags(logged_in_driver, unique_title):
    BookmarkFormPage(logged_in_driver).load().add_bookmark(
        f"{DEFAULT_TEST_URL}/{unique_title}", title=unique_title, tags="selenium testing"
    )

    bookmarks = BookmarksPage(logged_in_driver).load()
    bookmarks.wait_for_bookmark(unique_title)
    assert {"selenium", "testing"} <= set(bookmarks.tags_of(unique_title))


@pytest.mark.ui
def test_edit_bookmark_updates_title(logged_in_driver, test_bookmark):
    original_title = test_bookmark["title"]
    bookmarks = BookmarksPage(logged_in_driver).load()
    bookmarks.wait_for_bookmark(original_title)

    bookmarks.click_edit(original_title)
    new_title = original_title + "-edited"
    form = BookmarkFormPage(logged_in_driver).wait_until_loaded()
    form.type_text(form.TITLE_INPUT, new_title)
    form.save()

    bookmarks.wait_for_bookmark(new_title)
    assert new_title in bookmarks.titles()


@pytest.mark.ui
def test_delete_bookmark_removes_it_from_list(logged_in_driver, test_bookmark):
    title = test_bookmark["title"]
    bookmarks = BookmarksPage(logged_in_driver).load()
    bookmarks.wait_for_bookmark(title)

    bookmarks.remove_bookmark(title)

    assert title not in bookmarks.titles()
