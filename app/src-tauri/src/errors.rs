use serde::Serialize;

#[derive(Serialize)]
struct ErrorPayload<'a> {
  code: &'a str,
  message: String,
}

pub fn error_json(code: &str, message: impl ToString) -> String {
  let payload = ErrorPayload { code, message: message.to_string() };
  serde_json::to_string(&payload).unwrap_or_else(|_| format!("{code}: {}", payload.message))
}
