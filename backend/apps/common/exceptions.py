from rest_framework.views import exception_handler


def _extract_error_message(data) -> str:
    if isinstance(data, str):
        return data
    if isinstance(data, list) and data:
        return _extract_error_message(data[0])
    if isinstance(data, dict):
        if "error" in data and isinstance(data["error"], str):
            return data["error"]
        if "detail" in data:
            return _extract_error_message(data["detail"])
        for key, value in data.items():
            msg = _extract_error_message(value)
            return f"{key}: {msg}" if key != "non_field_errors" else msg
    return "An unexpected error occurred."


def custom_exception_handler(exc, context):
    """Ensure API error responses always include an `error` string expected by React."""
    response = exception_handler(exc, context)
    if response is None:
        return None

    message = _extract_error_message(response.data)
    payload = {"error": message}
    if isinstance(response.data, dict) and "detail" not in response.data and "error" not in response.data:
        payload["details"] = response.data
    response.data = payload
    return response
