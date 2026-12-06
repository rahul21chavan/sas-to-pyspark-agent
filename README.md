# 🤖 SAS to PySpark Agentic Converter

[![tests](https://github.com/rahul21chavan/sas-to-pyspark-agent/actions/workflows/tests.yml/badge.svg)](https://github.com/rahul21chavan/sas-to-pyspark-agent/actions/workflows/tests.yml)

![Rule-based agent output for examples/employees.sas](docs/screenshot.png)

<sub>Rule-based agent output for examples/employees.sas.</sub>

This project is a **multi-agent AI-powered translator** that converts **SAS code into PySpark**, using:
- ✅ Rule-based parsing and mapping logic
- 🤖 Gemini API (via `google-generativeai`)
- 📜 Session logging + history
- 🌐 Streamlit UI for side-by-side comparison and file download

---

## 📈 Features

- Agentic architecture with specialized agents:
  - `ParsingAgent`
  - `RuleBasedTranslationAgent`
  - `GeminiTranslationAgent`
  - `ValidationAgent`
  - `FeedbackAgent`
- Multi-tab UI (Convert | History)
- Downloadable PySpark output
- Modular and ready to extend for Any-to-Any code conversion

---

## 🚀 Run it

```bash
pip install -r requirements.txt
echo "GEMINI_API_KEY=your-key" > .env   # optional: GEMINI_MODEL=gemini-2.5-flash
streamlit run app.py
```

Upload [`examples/employees.sas`](examples/employees.sas) to try it. The rule-based agent works without an API key; the Gemini column needs one.

## 🔁 What the rule-based agent translates

| SAS | PySpark |
|---|---|
| `DATA` + `INPUT` + `DATALINES` | `spark.createDataFrame(data, columns)` |
| `SET lib.table` | `spark.read.table("lib.table")` |
| `x = a * b` | `df.withColumn('x', F.expr('a * b'))` |
| `PROC SORT ... BY col` | `df.orderBy('col')` |
| `PROC PRINT` | `df.show()` |

Anything else is marked `# TODO` so it is easy to review.

## 🧪 Tests

```bash
pip install pytest
pytest -q
```

## 📁 Layout

- `agents.py`: the agents (no Streamlit, so they are easy to test and reuse)
- `app.py`: Streamlit UI
- `tests/`: unit tests

