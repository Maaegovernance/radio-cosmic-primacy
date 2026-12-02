On Air mirror
-------------
python3 tools/mirror.py

Reads tools/posts-snapshot.json and writes on-air.html.
No API keys. No tokens. No network.

To refresh: fetch @Amardeeptrpl (user id 1927720930522128384) with
get_users_posts, prefer note_tweet.text for long posts, write the
snapshot in the same JSON shape, then run the script again.
