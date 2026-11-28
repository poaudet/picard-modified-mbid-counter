from __future__ import annotations

from typing import Any

TRACKED_TAGS = ("musicbrainz_releasegroupid", "musicbrainz_albumid")


def count_modified(album: Any, metadata: Any, release: Any) -> None:
    """Count modified MusicBrainz release/release-group IDs across linked files."""
    count = 0
    tracks = getattr(album, "tracks", None) or ()

    for track in tracks:
        linked_files = getattr(track, "linked_files", None) or ()
        for file in linked_files:
            current_meta = getattr(file, "metadata", None)
            orig_meta = getattr(file, "orig_metadata", None)
            if current_meta is None or orig_meta is None:
                continue
            for tag in TRACKED_TAGS:
                if current_meta.getall(tag) != orig_meta.getall(tag):
                    count += 1

    metadata["_modified_count"] = str(count)


def enable(api: Any) -> None:
    api.register_album_metadata_processor(count_modified)
