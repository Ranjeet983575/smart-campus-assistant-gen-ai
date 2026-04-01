
# Chunked + Rerank Search Module

This module demonstrates chunking long documents, semantic search, and reranking with a cross-encoder.

## Features
- Splits long documents into 50-word chunks (50-word overlap)
- If a document's content is longer than 50 words, it will be split into multiple overlapping chunks. Shorter documents are indexed as a single chunk.
- Indexes each chunk with parent document metadata
- Semantic search retrieves top-k relevant chunks
- Reranks top-N chunks using a cross-encoder for best relevance
- Independent from other search modules

## Configuration
Add to your `.env`:
```
CHUNKED_INDEX_NAME=chunked_documents
```

## Endpoints
- `POST /chunkedsearch/index` — Batch index documents (array of dicts with `id`, `title`, `content`, ...metadata)
- `POST /chunkedsearch/search?query=...` — Search with semantic + rerank (returns top reranked chunks)

## Sample Test Data
```
[
  {
    "id": "1",
    "title": "Library Opening Hours",
    "content": "The campus library is one of the most important facilities available to students. It provides access to thousands of books, journals, and digital resources that support academic learning and research. The library is open from 8am to 10pm every day, including weekends, to ensure students have ample time to study. During exam periods, the library may extend its hours further to accommodate increased demand. Students are advised to maintain silence and follow all library rules while using the space. Please check the notice board regularly for any changes in holiday timings or special announcements."
  },
  {
    "id": "2",
    "title": "Cafeteria Menu",
    "content": "The campus cafeteria serves a variety of meals to cater to different tastes and dietary requirements. Today's menu includes pasta, fresh salad, sandwiches, and hot beverages. There are also vegan and vegetarian options available for students who prefer plant-based meals. The cafeteria operates from early morning until late evening, ensuring students and staff can access food throughout the day. Special themed menus are occasionally introduced during festivals and events. Students are encouraged to provide feedback on meals to help improve the quality and variety of food offered."
  }
]
```

## Example Usage
1. **Index sample data:**
   - `POST /chunkedsearch/index` with the above array as JSON body.
   - Document with id "11" is long enough to be split into multiple chunks (triggers chunking logic).
2. **Search:**
   - `POST /chunkedsearch/search?query=library hours`
   - `POST /chunkedsearch/search?query=AI lecture`
   - `POST /chunkedsearch/search?query=bus schedule`

## Notes
- Each chunk is indexed with its parent document's metadata.
- Reranking uses a local cross-encoder for best relevance.
- This module is fully independent from other search logic.
