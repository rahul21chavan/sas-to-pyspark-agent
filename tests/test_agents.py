from pathlib import Path

from agents import (
    FeedbackAgent,
    GeminiTranslationAgent,
    ParsingAgent,
    RuleBasedTranslationAgent,
)

EXAMPLE = Path(__file__).resolve().parent.parent / "examples" / "employees.sas"


def translate(sas: str) -> list:
    return RuleBasedTranslationAgent().translate(ParsingAgent().parse(sas))


def test_parser_splits_on_semicolons():
    parsed = ParsingAgent().parse("data a; set b; run;")
    assert parsed["statements"] == ["data a", "set b", "run"]


def test_datalines_become_dataframe():
    code = translate("data emp; input name $ salary; datalines;\nalice 100\nbob 200\n;\nrun;")
    assert "columns = ['name', 'salary']" in code
    assert "    ('alice', 100)," in code
    assert "    ('bob', 200)," in code
    assert code[-1] == "df = spark.createDataFrame(data, columns)"


def test_set_assignment_sort_and_print():
    code = translate("data out; set lib.sales; total = price * qty; run; proc sort data=out; by region; run; proc print data=out; run;")
    assert code[0] == "from pyspark.sql import functions as F"
    assert 'df = spark.read.table("lib.sales")' in code
    assert "df = df.withColumn('total', F.expr('price * qty'))" in code
    assert "df = df.orderBy('region')" in code
    assert "df.show()" in code


def test_unknown_statement_is_flagged():
    code = translate("proc gplot data=x; run;")
    assert any(line.startswith("# TODO") for line in code)
    assert FeedbackAgent().collect_feedback(code).startswith("⚠️")


def test_example_file_fully_translated():
    code = translate(EXAMPLE.read_text())
    assert not any("TODO" in line for line in code)
    assert FeedbackAgent().collect_feedback(code).startswith("✅")


def test_gemini_agent_without_key_returns_error(monkeypatch):
    monkeypatch.delenv("GEMINI_API_KEY", raising=False)
    out = GeminiTranslationAgent().translate("data a; run;")
    assert out[0].startswith("# Gemini Error")
