import { QwenChat } from '@anthropic-ai/ai-sdk/alibaba';

async function generateReply(prompt, apiKey) {
  const qwen = new QwenChat({
    apiKey: apiKey,
    baseURL: 'https://opencode.ai/zen/v1/chat/completions'
  });

  const response = await qwen.chat({
    model: 'qwen3.6-plus',
    messages: [{ role: 'user', content: prompt }]
  });

  return response.text();
}

export { generateReply };
