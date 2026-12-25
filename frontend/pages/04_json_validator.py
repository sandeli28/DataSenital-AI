import json
import streamlit as st
from services.api_client import ApiClient

st.set_page_config(page_title="JSON Validator", layout="wide")
st.title("JSON Validator")
if not st.session_state.get("token"):
    st.switch_page("app.py")

example_expected = {"transfer_id": "TR-1001", "batch_id": "BATCH-01", "records": [
    {"order_id": 101, "customer_age": 24, "email": "a@example.test", "amount": 500, "payment_status": "PAID"},
    {"order_id": 102, "customer_age": 25, "email": "b@example.test", "amount": 800, "payment_status": "PAID"},
]}
example_actual = {"transfer_id": "TR-1001", "batch_id": "BATCH-01", "records": [
    {"order_id": 101, "customer_age": "24", "email": None, "amount": 5000, "payment_status": "PAID"},
]}

col1, col2 = st.columns(2)
expected_text = col1.text_area("Expected JSON", json.dumps(example_expected, indent=2), height=280)
actual_text = col2.text_area("Actual JSON", json.dumps(example_actual, indent=2), height=280)
matching_keys = st.text_input("Matching keys", "order_id")
contract = st.text_area("Contract JSON", json.dumps({
    "required_fields": ["order_id", "email", "amount"],
    "expected_types": {"order_id": "integer", "amount": "decimal", "email": "string"},
    "required_checks": ["COUNT", "KEYS", "DUPLICATES", "SCHEMA", "FIELDS", "NULLS", "BUSINESS_RULES"],
    "business_rules": [{"field": "amount", "operator": "gt", "value": 0}],
}, indent=2), height=180)

if st.button("Run validation", type="primary"):
    try:
        expected = json.loads(expected_text)
        actual = json.loads(actual_text)
        body = {
            "expected": expected, "actual": actual,
            "matching_keys": [key.strip() for key in matching_keys.split(",") if key.strip()],
            "contract": json.loads(contract),
        }
        response = ApiClient(st.session_state.token).post("/jobs/payloads", body)
        st.success(f"Job {response['job_id']} created")
        st.session_state["last_job_id"] = response["job_id"]
    except json.JSONDecodeError as exc:
        st.error(f"Malformed JSON: {exc}")
    except Exception as exc:
        st.error("Validation submission failed.")
