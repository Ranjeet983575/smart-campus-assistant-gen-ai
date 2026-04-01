# Smart Campus Assistant – Fulltext Search API

This project provides a FastAPI-based fulltext search feature using OpenSearch for a smart campus assistant.

## Folder Structure

```
app/
  main.py
  routers/
    fulltextsearch/
      __init__.py
      router.py
```


## Setup

### 1. Create and activate a virtual environment

```bash
python3 -m venv .venv
source .venv/bin/activate
```

### 2. Install uv and dependencies

First, install uv (if not already installed):

```bash
pip install uv
```

Then, install project dependencies using pyproject.toml:

```bash
uv pip install .
```

This will use the dependencies specified in pyproject.toml only.

### 3. Ensure OpenSearch is running

Default: localhost:9200, user: admin/admin (see .env file)

### 4. Run the API

```bash
uvicorn app.main:app --reload
```

## Endpoints

- `POST /fulltextsearch/index` – Index a document for search
- `POST /fulltextsearch/search` – Search documents

## Example Documents (for upload)

Use the `/fulltextsearch/index` endpoint to upload these sample records:

```
[
  {"id": "1", "title": "Library Opening Hours", "content": "The library is open from 8am to 10pm.", "tags": ["library", "hours"]},
  {"id": "2", "title": "Cafeteria Menu", "content": "Today's menu includes pasta, salad, and soup.", "tags": ["cafeteria", "food"]},
  {"id": "3", "title": "Exam Schedule", "content": "Final exams start on May 10th.", "tags": ["exam", "schedule"]},
  {"id": "4", "title": "Sports Event", "content": "Inter-college football match this Friday.", "tags": ["sports", "event"]},
  {"id": "5", "title": "Lost and Found", "content": "A wallet was found near the main gate.", "tags": ["lost", "found"]},
  {"id": "6", "title": "Guest Lecture", "content": "AI expert Dr. Smith will speak on April 2nd.", "tags": ["lecture", "AI"]},
  {"id": "7", "title": "Maintenance Notice", "content": "Water supply will be off in Block B tomorrow.", "tags": ["maintenance", "notice"]},
  {"id": "8", "title": "New Books", "content": "New arrivals in the library: Data Science, Python.", "tags": ["library", "books"]},
  {"id": "9", "title": "Bus Timings", "content": "Campus bus leaves every 30 minutes.", "tags": ["bus", "transport"]},
  {"id": "10", "title": "Workshop Registration", "content": "Register for the robotics workshop by April 5th.", "tags": ["workshop", "robotics"]}
]
```

## Example Search

POST `/fulltextsearch/search`
```
{
  "query": "library",
  "size": 5
}
```

## Notes
- Adjust OpenSearch connection in `router.py` as needed.
- For production, secure your OpenSearch instance.

