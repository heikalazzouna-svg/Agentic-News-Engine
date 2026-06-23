import unittest
from app.agent.parse_utils import extract_json_from_text

class TestParseUtils(unittest.TestCase):
    def test_plain_json(self):
        txt = '{"a": 1, "b": [1,2,3]}'
        obj = extract_json_from_text(txt)
        self.assertEqual(obj['a'], 1)

    def test_wrapped_text(self):
        txt = "Here's the answer:\n```json\n{\"title\": \"Hello\", \"summary\": \"S\"}\n```"
        obj = extract_json_from_text(txt)
        self.assertEqual(obj['title'], 'Hello')

    def test_array(self):
        txt = "Result:\n[ {\"id\":1}, {\"id\":2} ]"
        obj = extract_json_from_text(txt)
        self.assertIsInstance(obj, list)
        self.assertEqual(obj[1]['id'], 2)

    def test_no_json(self):
        txt = "No json here"
        with self.assertRaises(ValueError):
            extract_json_from_text(txt)

if __name__ == '__main__':
    unittest.main()
