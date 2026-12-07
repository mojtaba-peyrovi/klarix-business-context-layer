"""Checks that business-map.yaml is valid, matches the database and agrees with the other Part 1 files."""
from pathlib import Path

import duckdb
import pytest
import yaml
from jsonschema import Draft202012Validator

DOMAIN = Path(__file__).resolve().parents[1]
DB = DOMAIN.parent / "data" / "olist.duckdb"
DISPOSITIONS = {"rule", "client_question", "eval_question"}


def load_yaml(path: Path) -> dict:
    return yaml.safe_load(path.read_text(encoding="utf-8"))


def table_rows(path: Path, first_header: str) -> list[list[str]]:
    """Return the cells of each body row in the first markdown table whose header starts with first_header."""
    rows, in_table = [], False
    for line in path.read_text(encoding="utf-8").splitlines():
        if not line.startswith("|"):
            if in_table:
                break
            continue
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if cells[0] == first_header:
            in_table = True
            continue
        if in_table and not set(cells[0]) <= {"-", ":"}:
            rows.append(cells)
    return rows


@pytest.fixture(scope="module")
def bmap() -> dict:
    return load_yaml(DOMAIN / "business-map.yaml")


@pytest.fixture(scope="module")
def schema() -> dict:
    import json

    return json.loads((DOMAIN / "business-map.schema.json").read_text(encoding="utf-8"))


@pytest.fixture(scope="module")
def board() -> dict:
    return load_yaml(DOMAIN / "eventstorming" / "board.yaml")


@pytest.fixture(scope="module")
def register() -> list[dict]:
    keys = ["id", "hotspot", "context", "evidence", "disposition", "rule_id", "reason"]
    return [dict(zip(keys, row)) for row in table_rows(DOMAIN / "hotspots.md", "ID")]


@pytest.fixture(scope="module")
def con():
    if not DB.exists():
        pytest.skip("data/olist.duckdb not found; run data/download.py and data/load.py")
    connection = duckdb.connect(str(DB), read_only=True)
    yield connection
    connection.close()


def columns_by_table(con) -> dict[str, set[str]]:
    found: dict[str, set[str]] = {}
    for schema_name, table, column in con.execute(
        "select table_schema, table_name, column_name from information_schema.columns"
    ).fetchall():
        found.setdefault(f"{schema_name}.{table}", set()).add(column)
    return found


def test_schema_is_valid_json_schema(schema):
    Draft202012Validator.check_schema(schema)


def test_yaml_validates_against_schema(bmap, schema):
    errors = sorted(Draft202012Validator(schema).iter_errors(bmap), key=lambda e: list(e.path))
    assert not errors, "\n".join(f"{list(e.path)}: {e.message}" for e in errors)


def test_ids_are_unique(bmap):
    for section in ("contexts", "entities", "rules", "unknowns"):
        ids = [item["id"] for item in bmap[section]]
        assert len(ids) == len(set(ids)), f"duplicate id in {section}"


def test_every_entity_and_term_names_a_declared_context(bmap):
    contexts = {c["id"] for c in bmap["contexts"]}
    for entity in bmap["entities"]:
        assert entity["context"] in contexts, entity["id"]
    for term in bmap["terms"]:
        assert term["context"] in contexts, term["term"]


def test_every_context_has_a_canvas_and_an_entity(bmap):
    for context in bmap["contexts"]:
        assert (DOMAIN / context["canvas"]).is_file(), context["canvas"]
        assert any(e["context"] == context["id"] for e in bmap["entities"]), context["id"]


def test_contexts_match_the_board_lanes(bmap, board):
    assert [c["name"] for c in bmap["contexts"]] == [lane["name"] for lane in board["lanes"]]


def test_subdomain_types_match_the_context_map(bmap):
    rows = table_rows(DOMAIN / "context-map.md", "Context")
    expected = {name: kind.lower() for name, kind, _ in (r[:3] for r in rows[:6])}
    actual = {c["name"]: c["subdomain_type"] for c in bmap["contexts"]}
    assert actual == expected


def test_every_relationship_endpoint_is_a_declared_entity(bmap):
    entities = {e["id"] for e in bmap["entities"]}
    for rel in bmap["relationships"]:
        assert rel["from"] in entities, rel
        assert rel["to"] in entities, rel


def test_every_source_table_exists_in_the_database(bmap, con):
    tables = columns_by_table(con)
    for entity in bmap["entities"]:
        for source in entity["sources"]:
            assert source in tables, f"{entity['id']}: {source} not in database"


def test_every_identifier_field_exists_in_a_source_table(bmap, con):
    tables = columns_by_table(con)
    for entity in bmap["entities"]:
        available = set().union(*(tables[s] for s in entity["sources"]))
        for ident in entity["identifiers"]:
            assert ident["field"] in available, f"{entity['id']}: {ident['field']} not in {entity['sources']}"


def test_register_covers_every_board_hotspot(board, register):
    on_board = {
        item["id"] for lane in board["lanes"] for item in lane["items"] if item["type"] == "hotspot"
    }
    assert {r["id"] for r in register} == on_board


def test_register_dispositions_are_exactly_the_allowed_values(register):
    for row in register:
        assert row["disposition"] in DISPOSITIONS, row["id"]


def test_every_rule_hotspot_has_a_matching_rule(bmap, register):
    rules = {r["id"]: r for r in bmap["rules"]}
    for row in register:
        if row["disposition"] == "rule":
            assert row["rule_id"] in rules, f"{row['id']}: no rule {row['rule_id']}"
            assert rules[row["rule_id"]].get("hotspot") == row["id"], row["id"]
        else:
            assert row["rule_id"] == "-", f"{row['id']} is not a rule but names {row['rule_id']}"


def test_hotspot_rules_point_at_rule_hotspots(bmap, register):
    disposition = {r["id"]: r["disposition"] for r in register}
    for rule in bmap["rules"]:
        if rule["source"] == "hotspot":
            assert disposition.get(rule["hotspot"]) == "rule", rule["id"]


def test_client_question_hotspots_are_listed_as_unknowns(bmap, register):
    listed = {u.get("hotspot") for u in bmap["unknowns"]}
    for row in register:
        if row["disposition"] == "client_question":
            assert row["id"] in listed, row["id"]
