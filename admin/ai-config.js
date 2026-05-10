/**
 * AI 模型配置
 *
 * 默认使用本地 Ollama + qwen2.5:7b，
 * 切换模型只需修改对应 enabled 字段和参数即可。
 *
 * ---- 切换示例：改为通义千问 ----
 * 1. ollama.enabled = false
 * 2. qwen.enabled = true
 * 3. 设置环境变量 DASHSCOPE_API_KEY，或直接填入 apiKey
 *
 * ---- 切换示例：改为 OpenAI ----
 * 1. ollama.enabled = false
 * 2. openai.enabled = true
 * 3. 设置环境变量 OPENAI_API_KEY，或直接填入 apiKey
 * 4. 可修改 model 为任意 OpenAI 兼容模型（如 deepseek-chat 等）
 */

const config = {

  // === Ollama（本地部署，推荐） ===
  ollama: {
    enabled: true,
    apiUrl: 'http://localhost:11434/api/generate',
    model: 'qwen2.5:7b',
    options: {
      temperature: 0.7,
      maxTokens: 2048,
    },
  },

  // === 通义千问（阿里云 DashScope） ===
  // 文档：https://help.aliyun.com/zh/dashscope/
  qwen: {
    enabled: false,
    apiUrl: 'https://dashscope.aliyuncs.com/api/v1/services/aigc/text-generation/generation',
    model: 'qwen2.5-7b-instruct',
    apiKey: process.env.DASHSCOPE_API_KEY || 'your-dashscope-api-key',
  },

  // === OpenAI 兼容接口 ===
  // 可用于 OpenAI、DeepSeek、Moonshot 等任何兼容 API
  openai: {
    enabled: false,
    apiUrl: 'https://api.openai.com/v1/chat/completions',
    model: 'gpt-4o-mini',
    apiKey: process.env.OPENAI_API_KEY || 'your-openai-api-key',
  },

};

export default config;
