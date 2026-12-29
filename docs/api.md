# API

Interactive documentation is available at `/docs` when the application is running.

## Endpoints

- `GET /health`
- `GET /api/v1/feedbacks`
- `GET /api/v1/feedbacks/by-topic?topic=Mentor`
- `GET /api/v1/feedbacks/management`
- `GET /api/v1/feedbacks/owner/by-topic?topic=Mentor`
- `POST /api/v1/feedbacks`
- `POST /api/v1/feedbacks/intern`
- `PATCH /api/v1/feedbacks/{feedback_id}/topic`
- `PATCH /api/v1/feedbacks/{feedback_id}/priority`
- `GET /api/v1/topics`
- `POST /api/v1/topics`
- `DELETE /api/v1/topics/{topic_id}`

## Submit feedback

`POST /api/v1/feedbacks` accepts this contract:

- `content` (string, required): 10–1,000 characters after leading and trailing
  whitespace is trimmed. Shorter, longer or blank content is rejected with
  HTTP 422.

The server assigns the topic using the configured LLM when available, with
keyword classification from `app/core/topic_keywords.json` as a fallback.
Both methods use topics already present in the database; clients must not send
`topic` or `topic_source`. Unknown request fields are rejected with HTTP 422.

```json
{
  "content": "Máy chiếu ở phòng học bị mờ"
}
```

Successful requests respond with HTTP 201 and the persisted feedback:

```json
{
  "id": 1,
  "content": "Máy chiếu ở phòng học bị mờ",
  "topic": "Cơ sở vật chất",
  "created_at": "2026-12-24T09:00:00Z",
  "original_topic": null,
  "topic_source": "keyword",
  "priority": "medium",
  "updated_at": "2026-12-24T09:00:00Z"
}
```

`topic` is one of `Cơ sở vật chất`, `Lịch học`, `Dự án`, `Mentor` or `Khác`;
`Khác` is used when no keyword matches. New feedback has `topic_source` set to
`keyword` when the keyword classifier assigns its topic, or `llm` when the LLM
classifier succeeds. Older `classified` values remain valid for compatibility.
Invalid input responds with HTTP 422 and FastAPI's standard `detail` array,
including the field location and validation message.
`POST /api/v1/feedbacks/intern` accepts and returns the same payload.

`GET /api/v1/feedbacks` returns persisted feedbacks ordered newest first;
`GET /api/v1/feedbacks/management` returns the same list.

`GET /api/v1/feedbacks/by-topic` requires a `topic` query parameter containing
1–255 non-whitespace characters. It returns only feedbacks whose topic exactly
matches the supplied value, together with the result count:

```json
{
  "items": [],
  "count": 0
}
```

An unknown topic returns HTTP 200 with an empty `items` list and `count` of
`0`. The existing unfiltered feedback endpoint keeps its original response
shape.

`GET /api/v1/feedbacks/owner/by-topic` behaves the same way.

## Update the topic of a feedback

`PATCH /api/v1/feedbacks/{feedback_id}/topic` lets management correct a wrong
topic:

```json
{
  "topic": "Mentor"
}
```

It returns HTTP 200 with the updated feedback:

```json
{
  "id": 1,
  "content": "Máy chiếu ở phòng học bị mờ",
  "topic": "Mentor",
  "created_at": "2026-12-24T09:00:00Z",
  "original_topic": "Cơ sở vật chất",
  "topic_source": "keyword",
  "priority": "medium",
  "updated_at": "2026-12-28T03:00:00Z"
}
```

- `original_topic` is the topic before the first correction. It is `null` until
  the topic is changed, and later corrections do not overwrite it.
- `topic_source` still describes how the original topic was assigned.
- Sending the current topic changes nothing.
- When a feedback is changed back, `original_topic` equals `topic`. Treat it as
  corrected only when `original_topic` is not `null` and differs from `topic`.
- HTTP 404: the feedback does not exist (`detail` is `"Feedback not found"`).
- HTTP 422: `detail` is `"Topic does not exist"` when the topic is not in
  `GET /api/v1/topics`, or FastAPI's `detail` array when `topic` is missing or
  blank, or the body has unknown fields.

## Update the priority of a feedback

`PATCH /api/v1/feedbacks/{feedback_id}/priority` lets management update a
feedback's priority level (`high`, `medium`, or `low`):

```json
{
  "priority": "high"
}
```

- Returns HTTP 200 with the updated feedback (`priority` updated).
- HTTP 404: the feedback does not exist (`detail` is `"Feedback not found"`).
- HTTP 422: `priority` is invalid or the body contains unknown fields.

Note: On list endpoints (`GET /api/v1/feedbacks`, `GET /api/v1/feedbacks/management`,
`GET /api/v1/feedbacks/by-topic`, `GET /api/v1/feedbacks/owner/by-topic`),
use query parameter `sort=priority` to sort `high → medium → low` (newest first
within the same level). Default is `sort=newest`. Invalid values return HTTP 422.

New feedback receives `priority` automatically via `assign_priority(content)`
(`high`, `low`, or default `medium`).

## Topics

- `GET /api/v1/topics` returns persisted topics alphabetically by name.
- `POST /api/v1/topics` accepts `{"name": "Mentor"}` and returns HTTP 201 with
  the created topic. Names are trimmed, must contain 1–255 characters, and
  must be unique. Blank or oversized names return HTTP 422; duplicate names
  return HTTP 409.
- `DELETE /api/v1/topics/{topic_id}` returns HTTP 204, or HTTP 404 when the
  topic does not exist.

The compatibility endpoints `GET /api/feedbacks` and `POST /api/feedbacks`
expose the same newest-first feedback list and creation payload as `/api/v1/feedbacks`.
The `POST /api/feedbacks` response omits `original_topic`, `topic_source` and
`updated_at`.

## Frontend integration checklist

1. Submit only `content`. The API assigns `topic` and `topic_source`.
2. Treat HTTP 201 as success and clear the form only after receiving it.
3. For HTTP 422, read `detail`; each item provides `loc` and `msg` for field
   feedback. Keep the entered text so the user can correct or retry it.
4. For network or server errors, show a retry message and keep the form values.
5. Do not attach name, email, account ID, or other identity fields to this
   request. The current feedback table stores no sender identity.

