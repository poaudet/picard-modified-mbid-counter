import types
import unittest
from unittest.mock import MagicMock

from __init__ import count_modified, enable


def _meta(values_by_tag):
    m = MagicMock()
    m.getall.side_effect = lambda tag: list(values_by_tag.get(tag, []))
    return m


class TestModifiedMbidCounter(unittest.TestCase):
    def test_counts_modified_tags_across_files(self):
        f1 = types.SimpleNamespace(
            metadata=_meta({"musicbrainz_albumid": ["new-rel"], "musicbrainz_releasegroupid": ["rg-1"]}),
            orig_metadata=_meta({"musicbrainz_albumid": ["old-rel"], "musicbrainz_releasegroupid": ["rg-1"]}),
        )
        f2 = types.SimpleNamespace(
            metadata=_meta({"musicbrainz_albumid": ["rel-2"], "musicbrainz_releasegroupid": ["new-rg"]}),
            orig_metadata=_meta({"musicbrainz_albumid": ["old-rel-2"], "musicbrainz_releasegroupid": ["old-rg"]}),
        )
        track = types.SimpleNamespace(linked_files=[f1, f2])
        album = types.SimpleNamespace(tracks=[track])
        metadata = {}

        count_modified(album, metadata, release=None)
        self.assertEqual(metadata["_modified_count"], "3")

    def test_handles_missing_metadata_and_empty_tracks(self):
        f_no_orig = types.SimpleNamespace(metadata=_meta({"musicbrainz_albumid": ["a"]}), orig_metadata=None)
        track = types.SimpleNamespace(linked_files=[f_no_orig])
        album = types.SimpleNamespace(tracks=[track])
        metadata = {}

        count_modified(album, metadata, release=None)
        self.assertEqual(metadata["_modified_count"], "0")

        empty_album = types.SimpleNamespace(tracks=None)
        count_modified(empty_album, metadata, release=None)
        self.assertEqual(metadata["_modified_count"], "0")

    def test_enable_registers_processor(self):
        api = MagicMock()
        enable(api)
        api.register_album_metadata_processor.assert_called_once_with(count_modified)


if __name__ == "__main__":
    unittest.main()
