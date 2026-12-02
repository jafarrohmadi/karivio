import os

from services.biodata_template import ensure_sample_biodata_template


def test_template_is_created_under_static_templates(tmp_path):
    path = ensure_sample_biodata_template(str(tmp_path))
    assert path == str(tmp_path / "static" / "templates" / "Formulir_Biodata_Pelamar_Karivio.xlsx")
    assert os.path.getsize(path) > 1000


def test_existing_template_is_reused_not_rewritten(tmp_path):
    first = ensure_sample_biodata_template(str(tmp_path))
    mtime = os.path.getmtime(first)
    assert ensure_sample_biodata_template(str(tmp_path)) == first
    assert os.path.getmtime(first) == mtime
