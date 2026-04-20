def build_prompt(tweet_text: str) -> str:
    return f"""Based on the tweet: "{tweet_text}"
Reply naturally promoting: OpenStacks Lite plan for MiniMax 2.7 and more.
Offer: $5 first month for university students, then $10/month.
Keep the reply under 280 characters and sound like a helpful human."""
