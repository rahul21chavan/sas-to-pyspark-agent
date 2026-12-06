"""Agents that convert SAS code to PySpark. Kept free of Streamlit so they can be tested."""
import os


# ----------------- Agent Definitions -----------------

class ParsingAgent:
    def parse(self, sas_code: str) -> dict:
        statements = [stmt.strip() for stmt in sas_code.strip().split(";") if stmt.strip()]
        return {"statements": statements}


class RuleBasedTranslationAgent:
    """Translates a small, common subset of SAS into PySpark without calling an LLM.

    Supported: DATA / INPUT / DATALINES / RUN, SET, simple assignments,
    PROC PRINT, PROC SORT (BY ...), and LABEL. Anything else becomes a TODO comment.
    """

    @staticmethod
    def _literal(value: str) -> str:
        try:
            float(value)
            return value
        except ValueError:
            return repr(value)

    def translate(self, parsed_code: dict) -> list:
        translations = []
        in_datalines = False
        data_rows = []
        uses_functions = False

        for stmt in parsed_code["statements"]:
            stmt = stmt.strip()
            if not stmt:
                continue
            lower = stmt.lower()
            words = stmt.split()
            first = words[0].lower()

            if in_datalines and first != "run":
                for row in stmt.splitlines():
                    if row.split():
                        data_rows.append("    (" + ", ".join(self._literal(v) for v in row.split()) + "),")
                continue

            if first in ("datalines", "cards"):
                in_datalines = True
                continue

            if first == "run":
                if data_rows:
                    translations.append("data = [")
                    translations.extend(data_rows)
                    translations.append("]")
                    translations.append("df = spark.createDataFrame(data, columns)")
                    data_rows = []
                in_datalines = False
                continue

            if first == "data" and len(words) > 1:
                translations.append(f"# Creating DataFrame for table {words[1]}")
                continue

            if first == "input":
                columns = [w.strip(",") for w in words[1:] if w.strip(",") and w != "$"]
                translations.append(f"columns = {columns}")
                continue

            if first == "set" and len(words) > 1:
                translations.append(f'df = spark.read.table("{words[1]}")')
                continue

            if lower.startswith("proc print"):
                translations.append("df.show()")
                continue

            if lower.startswith("proc sort"):
                by = lower.split(" by ", 1)
                if len(by) == 2 and by[1].split():
                    cols = ", ".join(repr(c) for c in by[1].split())
                    translations.append(f"df = df.orderBy({cols})")
                continue

            if first == "by" and len(words) > 1:
                cols = ", ".join(repr(c) for c in words[1:])
                translations.append(f"df = df.orderBy({cols})")
                continue

            if first == "label":
                translations.append("# LABEL statements don't have a direct PySpark equivalent.")
                continue

            if stmt.count("=") == 1 and not lower.startswith("proc"):
                left, right = (part.strip() for part in stmt.split("="))
                translations.append(f"df = df.withColumn('{left}', F.expr('{right}'))")
                uses_functions = True
                continue

            translations.append(f"# TODO: Translate -> {stmt}")

        if uses_functions:
            translations.insert(0, "from pyspark.sql import functions as F")
        return translations


class GeminiTranslationAgent:
    def __init__(self, model_name: str | None = None):
        self.model_name = model_name or os.getenv("GEMINI_MODEL", "gemini-2.5-flash")

    def translate(self, sas_code: str) -> list:
        prompt = f"""You are an expert in converting legacy SAS code to PySpark.
Convert the following SAS code into clean, optimized PySpark:

SAS CODE:
{sas_code}

Only return PySpark code without explanation."""
        try:
            import google.generativeai as genai

            api_key = os.getenv("GEMINI_API_KEY")
            if not api_key:
                return ["# Gemini Error: GEMINI_API_KEY is not set"]
            genai.configure(api_key=api_key)
            model = genai.GenerativeModel(self.model_name)
            response = model.generate_content(prompt)
            return response.text.strip().splitlines()
        except Exception as e:
            return [f"# Gemini Error: {e}"]


class ValidationAgent:
    def validate(self, code: list) -> list:
        return [line for line in code]


class FeedbackAgent:
    def collect_feedback(self, code: list) -> str:
        incomplete = [line for line in code if "TODO" in line or "# Gemini Error" in line]
        if incomplete:
            return "⚠️ Some translations need manual review."
        else:
            return "✅ Translation looks complete."
