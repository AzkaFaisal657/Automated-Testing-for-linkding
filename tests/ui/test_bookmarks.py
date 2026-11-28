import pytest

from pages.bookmarks_page import BookmarksPage
from pages.bookmark_form_page import BookmarkFormPage

@pytest.mark.ui
def test_added_bookmark_appears_in_list(logged_in_driver, created_bookmark):
    bookmarks = BookmarksPage(logged_in_driver).load()
    assert created_bookmark["title"] in bookmarks.titles()


@pytest.mark.ui
def test_added_bookmark_shows_tags(logged_in_driver, create_bookmark, unique_title):
    create_bookmark(unique_title, tags="selenium testing")

    bookmarks = BookmarksPage(logged_in_driver).load()
    bookmarks.wait_for_bookmark(unique_title)
    assert {"selenium", "testing"} <= set(bookmarks.tags_of(unique_title))


@pytest.mark.ui
def test_edit_bookmark_updates_title(logged_in_driver, created_bookmark):
    original_title = created_bookmark["title"]
    bookmarks = BookmarksPage(logged_in_driver).load()
    bookmarks.wait_for_bookmark(original_title)

    bookmarks.click_edit(original_title)
    new_title = original_title + "-edited"
    form = BookmarkFormPage(logged_in_driver).wait_until_loaded()
    form.set_title(new_title)
    form.save()
    created_bookmark["title"] = new_title  # so fixture teardown deletes the renamed bookmark

    bookmarks.wait_for_bookmark(new_title)
    assert new_title in bookmarks.titles()


@pytest.mark.ui
def test_delete_bookmark_removes_it_from_list(logged_in_driver, created_bookmark):
    title = created_bookmark["title"]
    bookmarks = BookmarksPage(logged_in_driver).load()
    bookmarks.wait_for_bookmark(title)

    bookmarks.remove_bookmark(title)

    assert title not in bookmarks.titles()