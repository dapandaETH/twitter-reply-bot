import { openai } from 'ai-sdk/openai';

async function generateReply(prompt, apiKey) {
  const response = await openai.chat.completions.create({
    apiKey: apiKey,
    baseURL: 'https://opencode.ai/zen/v1',
    model: 'gpt-5.4-nano',
    messages: [{ role: 'user', content: prompt }]
  });

  return response.choices[0].message.content;
}

export { generateReply };