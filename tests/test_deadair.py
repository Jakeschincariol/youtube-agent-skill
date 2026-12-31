import importlib.util
import os
import tempfile
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SPEC = importlib.util.spec_from_file_location(
    "deadair", os.path.join(ROOT, "skills", "yt-edit", "deadair.py"))
deadair = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(deadair)


def load_text(text, suffix):
    with tempfile.NamedTemporaryFile("w", suffix=suffix, delete=False) as fh:
        fh.write(text)
        path = fh.name
    try:
        return deadair.load(path)
    finally:
        os.unlink(path)


class LoadTest(unittest.TestCase):
    def test_vtt_identifiers_and_notes_are_not_speech(self):
        cues = load_text(
            "WEBVTT\n"
            "\n"
            "intro\n"
            "00:00.000 --> 00:02.000\n"
            "we need to talk about money\n"
            "\n"
            "filler\n"
            "00:02.500 --> 00:03.000\n"
            "um\n"
            "\n"
            "NOTE check the audio levels\n"
            "\n"
            "retake\n"
            "00:03.500 --> 00:05.500\n"
            "we need to talk about money today\n",
            ".vtt",
        )
        self.assertEqual(
            cues,
            [
                (0.0, 2.0, "we need to talk about money"),
                (2.5, 3.0, "um"),
                (3.5, 5.5, "we need to talk about money today"),
            ],
        )

    def test_srt_index_and_multiline_payload_still_load(self):
        cues = load_text(
            "1\n"
            "00:00:00,000 --> 00:00:02,000\n"
            "first line\n"
            "second line\n"
            "\n"
            "2\n"
            "00:00:03,000 --> 00:00:04,000\n"
            "next cue\n",
            ".srt",
        )
        self.assertEqual(
            cues,
            [(0.0, 2.0, "first line second line"), (3.0, 4.0, "next cue")],
        )


if __name__ == "__main__":
    unittest.main()
