-- Private chat history partitioned by Cloudflare Access identity.
CREATE TABLE IF NOT EXISTS system_conversation_sessions (
  session_id TEXT PRIMARY KEY,
  user_id TEXT NOT NULL,
  created_at TEXT NOT NULL,
  updated_at TEXT NOT NULL
);
CREATE INDEX IF NOT EXISTS system_conversation_sessions_user_idx
  ON system_conversation_sessions(user_id, updated_at);

CREATE TABLE IF NOT EXISTS system_conversation_messages (
  message_id INTEGER PRIMARY KEY AUTOINCREMENT,
  session_id TEXT NOT NULL REFERENCES system_conversation_sessions(session_id) ON DELETE CASCADE,
  role TEXT NOT NULL CHECK (role IN ('user', 'assistant')),
  content TEXT NOT NULL CHECK (length(content) <= 12000),
  created_at TEXT NOT NULL
);
CREATE INDEX IF NOT EXISTS system_conversation_messages_session_idx
  ON system_conversation_messages(session_id, message_id);

CREATE TABLE IF NOT EXISTS system_user_daily_usage (
  user_id TEXT NOT NULL,
  usage_day TEXT NOT NULL,
  chat_requests INTEGER NOT NULL DEFAULT 0 CHECK (chat_requests BETWEEN 0 AND 30),
  updated_at TEXT NOT NULL,
  PRIMARY KEY (user_id, usage_day)
);
