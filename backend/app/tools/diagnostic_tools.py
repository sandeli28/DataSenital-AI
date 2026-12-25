READ_ONLY_TEMPLATES = {
    "missing_keys": "SELECT * FROM {table} WHERE {key_predicate} LIMIT 100;",
    "duplicates": "SELECT {key_columns}, COUNT(*) FROM {table} GROUP BY {key_columns} HAVING COUNT(*) > 1 LIMIT 100;",
}


def run_diagnostic_template(template_name: str, parameters: dict) -> dict:
    template = READ_ONLY_TEMPLATES.get(template_name)
    if not template:
        return {"status": "ERROR", "error_code": "UNKNOWN_TEMPLATE", "summary": {}}
    allowed = {"table", "key_predicate", "key_columns"}
    replacements = {key: str(value).replace(";", "").replace("--", "") for key, value in parameters.items() if key in allowed}
    try:
        sql = template.format(**replacements)
    except KeyError as exc:
        return {"status": "ERROR", "error_code": "INVALID_TEMPLATE_PARAMS", "summary": {"missing": str(exc)}}
    return {"status": "ADVISORY", "summary": {"sql": sql}, "evidence_ids": [], "sample_truncated": False}
