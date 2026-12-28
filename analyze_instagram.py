#!/usr/bin/env python3
import argparse
import re
from pathlib import Path
import pandas as pd

HASHTAG_RE = re.compile(r"(?<!\w)#([\w\u0080-\uffff]+)", re.UNICODE)

def main():
    parser = argparse.ArgumentParser(
        description="Analyze an authorized Instagram post/comment dataset."
    )
    parser.add_argument(
        "--posts", default="data/posts.csv",
        help="CSV with post_id, date, url, caption columns"
    )
    parser.add_argument(
        "--comments", default="data/comments.csv",
        help="CSV with post_id, comment_text columns"
    )
    parser.add_argument(
        "--out", default="output",
        help="Output directory"
    )
    args = parser.parse_args()

    posts_path = Path(args.posts)
    comments_path = Path(args.comments)
    out_dir = Path(args.out)
    out_dir.mkdir(parents=True, exist_ok=True)

    if not posts_path.exists():
        print(f"Missing {posts_path}. Create it using the sample format shown in the README.")
        raise SystemExit(2)

    posts = pd.read_csv(posts_path).fillna("")
    required_posts = {"post_id", "date", "url", "caption"}
    if not required_posts.issubset(posts.columns):
        raise SystemExit("posts.csv must contain: post_id,date,url,caption")

    posts["date"] = pd.to_datetime(posts["date"], errors="coerce", utc=True)
    posts["hashtags"] = posts["caption"].apply(
        lambda text: " ".join("#" + tag for tag in HASHTAG_RE.findall(str(text)))
    )
    posts["hashtag_count"] = posts["caption"].apply(
        lambda text: len(HASHTAG_RE.findall(str(text)))
    )
    posts["caption_length"] = posts["caption"].astype(str).str.len()

    if comments_path.exists():
        comments = pd.read_csv(comments_path).fillna("")
        required_comments = {"post_id", "comment_text"}
        if not required_comments.issubset(comments.columns):
            raise SystemExit("comments.csv must contain: post_id,comment_text")
        comment_summary = (
            comments.groupby("post_id", dropna=False)
            .agg(
                comment_count=("comment_text", "size"),
                unique_comment_texts=("comment_text", "nunique"),
            )
            .reset_index()
        )
        posts = posts.merge(comment_summary, on="post_id", how="left")
        posts[["comment_count", "unique_comment_texts"]] = (
            posts[["comment_count", "unique_comment_texts"]].fillna(0).astype(int)
        )
        comments.to_csv(out_dir / "cleaned_comments.csv", index=False)
    else:
        posts["comment_count"] = 0
        posts["unique_comment_texts"] = 0
        print("No comments.csv found; comment counts are set to zero.")

    posts = posts.sort_values("date", ascending=False, na_position="last")
    posts.to_csv(out_dir / "post_analysis.csv", index=False)

    hashtag_rows = []
    for _, row in posts.iterrows():
        for tag in HASHTAG_RE.findall(str(row["caption"])):
            hashtag_rows.append({"hashtag": "#" + tag.lower(), "post_id": row["post_id"]})
    if hashtag_rows:
        hashtag_summary = (
            pd.DataFrame(hashtag_rows)
            .groupby("hashtag")
            .agg(post_count=("post_id", "nunique"))
            .reset_index()
            .sort_values(["post_count", "hashtag"], ascending=[False, True])
        )
    else:
        hashtag_summary = pd.DataFrame(columns=["hashtag", "post_count"])
    hashtag_summary.to_csv(out_dir / "hashtag_summary.csv", index=False)

    print(f"Analyzed {len(posts)} posts.")
    print(f"Results saved in: {out_dir.resolve()}")
    print("Files: post_analysis.csv, hashtag_summary.csv"
          + (", cleaned_comments.csv" if comments_path.exists() else ""))

if __name__ == "__main__":
    main()
