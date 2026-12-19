from pathlib import Path

from PIL import Image

from engine.metadata_codec import build_gb45438_record, read_implicit_metadata, write_implicit_metadata


def test_clean_image_has_no_implicit_label(tmp_path: Path) -> None:
    path = tmp_path / "clean.png"
    Image.new("RGB", (24, 24)).save(path)
    assert not read_implicit_metadata(path)["has_implicit_mark"]


def test_unicode_producer_survives_png_roundtrip(tmp_path: Path) -> None:
    path = tmp_path / "marked.png"
    record = build_gb45438_record(producer="江岸 & 墨以", produce_id="p01")
    write_implicit_metadata(Image.new("RGB", (24, 24)), path, record)
    assert read_implicit_metadata(path)["aigc"] == record


def test_republication_retains_creator_without_mutating_input() -> None:
    initial = build_gb45438_record(producer="原作者", produce_id="p01")
    updated = build_gb45438_record(existing=initial, propagator="展馆")
    assert updated["ContentProducer"] == initial["ContentProducer"] == "原作者"
    assert updated["ProduceID"] == "p01"
    assert updated["ContentPropagator"] == "展馆"
    assert initial["ContentPropagator"] == "原作者"
