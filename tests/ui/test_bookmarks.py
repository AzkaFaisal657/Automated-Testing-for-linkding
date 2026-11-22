import pytest

from pages.bookmark_form_page import BookmarkFormPage
from pages.bookmarks_page import BookmarksPage

URL = "https://example.com"


@pytest.mark.ui
def test_added_bookmark_appears_in_list(logged_in_driver, unique_title):
    BookmarkFormPage(logged_in_driver).load().add_bookmark(URL, title=unique_title)

    bookmarks = BookmarksPage(logged_in_driver)
    bookmarks.wait_for_bookmark(unique_title)
    assert unique_title in bookmarks.titles()


@pytest.mark.ui
def test_added_bookmark_shows_tags(logged_in_driver, unique_title):
    BookmarkFormPage(logged_in_driver).load().add_bookmark(
        URL, title=unique_title, tags="selenium testing"
    )

    bookmarks = BookmarksPage(logged_in_driver)
    bookmarks.wait_for_bookmark(unique_title)
    assert {"selenium", "testing"} <= set(bookmarks.tags_of(unique_title))


@pytest.mark.ui
def test_edit_bookmark_updates_title(logged_in_driver, unique_title):
    BookmarkFormPage(logged_in_driver).load().add_bookmark(URL, title=unique_title)
    bookmarks = BookmarksPage(logged_in_driver)
    bookmarks.wait_for_bookmark(unique_title)

    bookmarks.click_edit(unique_title)
    new_title = unique_title + "-edited"
    form = BookmarkFormPage(logged_in_driver).wait_until_loaded()
    form.type_text(form.TITLE_INPUT, new_title)
    form.save()

    bookmarks.wait_for_bookmark(new_title)
    assert new_title in bookmarks.titles()

@pytest.mark.ui
def test_delete_bookmark_removes_it_from_list(logged_in_driver, unique_title):
    BookmarkFormPage(logged_in_driver).load().add_bookmark(URL, title=unique_title)
    bookmarks = BookmarksPage(logged_in_driver)
    bookmarks.wait_for_bookmark(unique_title)

    bookmarks.remove_bookmark(unique_title)

    assert unique_title not in bookmarks.titles()