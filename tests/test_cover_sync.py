import unittest
from unittest.mock import Mock, patch

from douban2notion import douban


class CoverSyncTest(unittest.TestCase):
    def test_book_comment_update_preserves_uploaded_cover(self):
        helper = Mock(book_database_id="books")
        helper.query_all.return_value = [{
            "id": "existing-book",
            "properties": {
                "书名": {"type": "title", "title": [{"plain_text": "示例"}]},
                "豆瓣链接": {"type": "url", "url": "https://book.douban.com/subject/1/"},
                "状态": {"type": "status", "status": {"name": "读过"}},
                "日期": {"type": "date", "date": {"start": "2026-12-14T10:00:00+08:00"}},
                "短评": {"type": "rich_text", "rich_text": [{"plain_text": "旧短评"}]},
                "封面": {"type": "files", "files": [{"type": "file", "file": {"url": "https://example.com/saved-cover"}}]},
            },
        }]
        item = {
            "create_time": "2026-12-14T10:00:00+08:00",
            "status": "done",
            "comment": "新短评",
            "subject": {
                "title": "示例",
                "url": "https://book.douban.com/subject/1/",
                "pic": {"large": "https://example.com/douban-cover.webp"},
            },
        }
        with patch.object(douban, "fetch_subjects", side_effect=[[item], [], []]), patch("builtins.print"):
            douban.insert_book("user", helper)

        sent = helper.update_page.call_args.kwargs["properties"]
        self.assertNotIn("封面", sent)
        self.assertEqual(sent["短评"]["rich_text"][0]["text"]["content"], "新短评")
        helper.attach_cover.assert_not_called()
        helper.create_page.assert_not_called()

    def test_new_book_uses_uploaded_cover_and_icon(self):
        helper = Mock(book_database_id="books")
        helper.query_all.return_value = []
        icon = {"type": "file_upload", "file_upload": {"id": "uploaded-cover"}}

        def attach_cover(properties, url):
            properties["封面"] = {"files": [{"name": "Cover", **icon}]}
            return icon

        helper.attach_cover.side_effect = attach_cover
        item = {
            "create_time": "2026-12-14T10:00:00+08:00",
            "status": "done",
            "subject": {
                "title": "示例",
                "url": "https://book.douban.com/subject/1/",
                "pic": {"large": "https://example.com/douban-cover.webp"},
                "press": [],
                "author": [],
            },
        }
        with patch.object(douban, "fetch_subjects", side_effect=[[item], [], []]), patch("builtins.print"):
            douban.insert_book("user", helper)

        sent = helper.create_page.call_args.kwargs
        self.assertEqual(sent["icon"], icon)
        self.assertEqual(sent["properties"]["封面"]["files"][0]["type"], "file_upload")
        helper.update_page.assert_not_called()


if __name__ == "__main__":
    unittest.main()
