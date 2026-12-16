from pathlib import Path

from scripts.preprocess.paths import REPO_ROOT, Paths


def test_default_root_is_repository():
    assert Paths.default().root == REPO_ROOT
    assert (REPO_ROOT / "package.json").is_file()


def test_paths_are_under_root(tmp_path):
    p = Paths(tmp_path)
    for name in [
        "opis_dir", "incidents_csv", "plants_csv", "reports_dir", "checksums_file", "inventory_md", "content_dir",
        "aliases_yaml", "game_tiers_yaml", "principles_ref", "domain_doc", "data_src_readme", "schemas_dir",
        "public_data", "cache_dir", "cache_reports", "incidents_draft",
    ]:
        value = getattr(p, name)
        assert isinstance(value, Path)
        assert tmp_path in value.parents


def test_rel_returns_posix_relative(tmp_path):
    p = Paths(tmp_path)
    assert p.rel(p.incidents_csv) == "data-src/opis/opis_30yrs_list.csv"
    assert p.rel(Path("a/b.json")) == "a/b.json"
