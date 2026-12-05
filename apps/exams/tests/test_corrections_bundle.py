import pytest
from cryptography.fernet import Fernet
from django.core.management import call_command

from apps.exams import corrections_bundle as bundle
from apps.exams.models import ExamPaper


@pytest.fixture
def sandbox(tmp_path, monkeypatch):
    monkeypatch.setattr(bundle, "BUNDLE_PATH", tmp_path / "data" / "corrections.enc")
    monkeypatch.setattr(bundle, "LOCAL_KEY_PATH", tmp_path / ".corrections.key")
    monkeypatch.delenv("CORRECTIONS_KEY", raising=False)
    source = tmp_path / "corrections"
    (source / "bac" / "maths").mkdir(parents=True)
    (source / "bac" / "maths" / "s.md").write_text("## Corrigé secret", encoding="utf-8")
    (source / "_textes").mkdir()
    (source / "_textes" / "ignore.md").write_text("brouillon", encoding="utf-8")
    return tmp_path, source


def test_pack_encrypts_and_skips_drafts(sandbox):
    tmp_path, source = sandbox
    call_command("pack_corrections", dir=str(source))
    data = bundle.BUNDLE_PATH.read_bytes()
    assert b"secret" not in data
    key = bundle.LOCAL_KEY_PATH.read_text().strip().encode()
    assert bundle.unpack(data, key) == {"bac/maths/s.md": "## Corrigé secret"}


def test_import_reads_bundle_when_folder_is_absent(sandbox, monkeypatch, papers_for_bundle):
    tmp_path, source = sandbox
    call_command("pack_corrections", dir=str(source))
    key = bundle.LOCAL_KEY_PATH.read_text().strip()
    bundle.LOCAL_KEY_PATH.unlink()
    monkeypatch.setenv("CORRECTIONS_KEY", key)
    call_command("import_corrections", dir=str(tmp_path / "absent"))
    paper = ExamPaper.objects.get(pk=papers_for_bundle.pk)
    assert paper.correction_text == "## Corrigé secret" and paper.correction_is_premium


def test_wrong_or_missing_key_does_not_break_deploy(sandbox, monkeypatch, papers_for_bundle):
    tmp_path, source = sandbox
    call_command("pack_corrections", dir=str(source))
    bundle.LOCAL_KEY_PATH.unlink()
    call_command("import_corrections", dir=str(tmp_path / "absent"))  # pas de clé
    monkeypatch.setenv("CORRECTIONS_KEY", Fernet.generate_key().decode())
    call_command("import_corrections", dir=str(tmp_path / "absent"))  # mauvaise clé
    assert ExamPaper.objects.get(pk=papers_for_bundle.pk).correction_text == ""


@pytest.fixture
def papers_for_bundle(db):
    from apps.catalog.models import Country, Level, Subject
    from apps.exams.models import Exam

    exam = Exam.objects.create(
        title="Bac", country=Country.objects.create(name="Tchad", code="TD"),
        level=Level.objects.create(name="Terminale", order=4), year=2023, is_published=True,
    )
    return ExamPaper.objects.create(
        exam=exam, subject=Subject.objects.create(name="Maths", slug="maths"), title="Sujet",
        bundled_file="papers/banque/bac/maths/s.pdf", is_published=True,
    )
