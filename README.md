1. Free embedding model
MongoDB Atlas has its own embedding model but it's only available on dedicated clusters (M10+), not M0. On M0 you need to bring your own.
Gemini has a free embedding model — text-embedding-004 from Google's Generative AI API. Free tier is 1500 requests/day which is more than enough. For generation you'll use gemini-1.5-flash — also free tier. No OpenAI needed at all.

2. Separate collection or not — clearing this up
You do NOT need a separate collection. Here's exactly what happens
Your contents collection already has documents like:
json{
  "_id": "abc123",
  "userId": "xyz",
  "title": "React hooks guide",
  "description": "...",
  "link": "...",
  "sourceType": "youtube"
}
FastAPI will add one field to that same document:
json{
  "_id": "abc123",
  "userId": "xyz",
  "title": "React hooks guide",
  "description": "...",
  "link": "...",
  "sourceType": "youtube",
  "embedding": [0.023, -0.017, ..., 0.041]  ← 768 floats added by FastAPI
}
That's it. One collection, same documents, one extra field. The vector search index points at that embedding field. No second collection, no syncing between collections, no complexity.

3. Why fire-and-forget
Nothing to do with FastAPI being async or not — FastAPI is fully async. The reason is user experience. When someone saves a piece of content, they should get a 201 Created response immediately. If you await the FastAPI call, the user waits for the full embedding round trip (API call to Gemini + MongoDB write) before their content is confirmed saved. That's slow and unnecessary. The content is already saved in MongoDB — the embedding is a background enrichment. If FastAPI is down, content CRUD still works fine.
