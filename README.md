# Instagram public-content analysis (authorized data only)

## Input files

Create `data/posts.csv` with these columns:
`post_id,date,url,caption`

Example:
```csv
post_id,date,url,caption
p001,2026-10-01,https://www.instagram.com/p/EXAMPLE1/,"Festive look #saree #fashion"
p002,2026-10-05,https://www.instagram.com/reel/EXAMPLE2/,"A happy day #reels"
```

Create `data/comments.csv` with:
`post_id,comment_text`

Example:
```csv
post_id,comment_text
p001,"Beautiful look"
p001,"❤️🔥"
p002,"Lovely"
```

Use only data you have permission to collect and process. Do not put passwords, session cookies,
private messages, or sensitive personal information into these files.

## Run
```bash
source .venv/bin/activate
python analyze_instagram.py
```

Optional paths:
```bash
python analyze_instagram.py --posts data/posts.csv --comments data/comments.csv --out output
```

## Outputs
- `output/post_analysis.csv`: dates, links, captions, extracted hashtags, comment counts
- `output/hashtag_summary.csv`: hashtag frequency by number of posts
- `output/cleaned_comments.csv`: supplied comments, if comments.csv exists

This script analyzes supplied files; it does not scrape Instagram or retrieve missing data.
