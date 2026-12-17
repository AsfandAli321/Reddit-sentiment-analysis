import os
import requests

# my_api = 'ss-9e5cc2b6ead36e1f649db77d2c28bee1e5e41f9cdb31cdced97bb19afd91'

# API_BASE = "https://api.fetchlayer.dev/reddit"
# headers = {
#     "Authorization": f"Bearer {os.environ['FETCHLAYER_API_KEY']}",
#     "Content-Type": "application/json",
# }

# resp = requests.post(
#     f"{API_BASE}/community-posts",
#     headers=headers,
#     json={
#         "subreddit": "python",
#         "createdAfter": "2026-10-01",
#         "createdBefore": "2026-11-01",
#         "limit": 200,
#     },
# )
# data = resp.json()
# for post in data.get("items", []):
#     print(post.get("title"), post.get("permalink"))




res = requests.post(
    "https://api.fetchlayer.dev/reddit/search",
    json={
    "subreddit" : "cscareers",
    "sort": "top",
    "time": "month",
    "limit": 200
},
    headers={"Authorization": "Bearer ss-9e5cc2b6ead36e1f649db77d2c28bee1e5e41f9cdb31cdced97bb19afd91"},
)
print(res.json())