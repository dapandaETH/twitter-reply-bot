def build_prompt(tweet_text: str) -> str:
    return f"""You are a helpful developer responding to a tweet.

Tweet to reply to: "{tweet_text}"

Write a natural, friendly reply that:
1. Acknowledges or engages with what they actually said
2. Subtly mentions OpenStacks (https://www.openstacks.ai) as a relevant resource for comparing coding API plans
3. Sounds like a real human, not a salesperson

Keep the reply under 280 characters. Do not be pushy."""
