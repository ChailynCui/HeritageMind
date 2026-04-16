# AI Chat Web Search

`POST /ai/chat` 现在支持两类资料来源：

- 站内项目资料 RAG
- 联网搜索结果

当联网搜索开启后，响应里的 `data.sources` 会返回：

- `source_type`
- `title`
- `url`
- `snippet`

其中 `source_type = "web"` 时，`url` 可直接渲染为可点击验证链接。

## Request

```json
{
  "project_id": 1,
  "use_rag": true,
  "top_k": 2,
  "use_web_search": true,
  "web_search_top_k": 3,
  "messages": [
    {
      "role": "user",
      "content": "介绍一下这个项目，并给我几个可以点击验证的网页链接"
    }
  ]
}
```

## Response

```json
{
  "code": 200,
  "message": "success",
  "data": {
    "reply": "……",
    "provider": "openai-compatible",
    "sources": [
      {
        "source_type": "web",
        "title": "示例网页标题",
        "url": "https://example.com/article",
        "snippet": "示例网页摘要",
        "project_id": null,
        "project_name": null,
        "category": null,
        "region": null,
        "publish_time": null
      }
    ]
  }
}
```

## Env

```env
WEB_SEARCH_PROVIDER=tavily
WEB_SEARCH_API_KEY=your_key_here
WEB_SEARCH_BASE_URL=https://api.tavily.com/search
WEB_SEARCH_TIMEOUT=15
```
