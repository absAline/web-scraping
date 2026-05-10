import express from 'express';
import { readFileSync, writeFileSync, readdirSync, unlinkSync, existsSync, mkdirSync } from 'fs';
import { join, relative } from 'path';
import { execSync } from 'child_process';
import aiConfig from './ai-config.js';

const app = express();
app.use(express.json());
app.use(express.static('public'));

const BLOG_DIR = join(import.meta.dirname, '..');
const POSTS_DIR = join(BLOG_DIR, 'content');

function slugify(text) {
  return text
    .toLowerCase()
    .replace(/[^\w\u4e00-\u9fff]+/g, '-')
    .replace(/^-+|-+$/g, '')
    .slice(0, 80);
}

function parseFrontmatter(content) {
  const match = content.match(/^---\n([\s\S]*?)\n---\n([\s\S]*)$/);
  if (!match) return { frontmatter: {}, body: content };
  const frontmatter = {};
  match[1].split('\n').forEach(line => {
    const sep = line.indexOf(': ');
    if (sep > 0) {
      const key = line.slice(0, sep).trim();
      let val = line.slice(sep + 2).trim().replace(/^'(.*)'$/, '$1');
      frontmatter[key] = val;
    }
  });
  return { frontmatter, body: match[2].trim() };
}

function buildFrontmatter(fm) {
  return `---\n${Object.entries(fm).map(([k, v]) => `${k}: '${v}'`).join('\n')}\n---\n\n`;
}

function getPosts() {
  if (!existsSync(POSTS_DIR)) return [];
  return readdirSync(POSTS_DIR)
    .filter(f => f.endsWith('.md'))
    .map(f => {
      const content = readFileSync(join(POSTS_DIR, f), 'utf-8');
      const { frontmatter, body } = parseFrontmatter(content);
      return {
        slug: f.replace(/\.md$/, ''),
        filename: f,
        title: frontmatter.title || f,
        description: frontmatter.description || '',
        pubDate: frontmatter.pubDate || '',
        updatedDate: frontmatter.updatedDate || '',
        body
      };
    })
    .sort((a, b) => {
      const da = a.pubDate ? new Date(a.pubDate) : new Date(0);
      const db = b.pubDate ? new Date(b.pubDate) : new Date(0);
      return db - da;
    });
}

app.get('/api/posts', (req, res) => {
  res.json(getPosts().map(p => ({ slug: p.slug, title: p.title, pubDate: p.pubDate, description: p.description })));
});

app.get('/api/posts/:slug', (req, res) => {
  const posts = getPosts();
  const post = posts.find(p => p.slug === req.params.slug);
  if (!post) return res.status(404).json({ error: 'not found' });
  res.json(post);
});

app.post('/api/posts', (req, res) => {
  const { title, description, pubDate, body, slug: existingSlug } = req.body;
  if (!title || !body) return res.status(400).json({ error: 'title and body required' });

  const slug = existingSlug || slugify(title);
  const filename = `${slug}.md`;
  const filepath = join(POSTS_DIR, filename);

  const today = new Date().toLocaleDateString('en-US', { month: 'short', day: '2-digit', year: 'numeric' });
  const fm = {
    title,
    description: description || '',
    pubDate: pubDate || today
  };

  const content = buildFrontmatter(fm) + body;
  writeFileSync(filepath, content, 'utf-8');

  res.json({ slug, filename, message: 'saved' });
});

app.delete('/api/posts/:slug', (req, res) => {
  const filepath = join(POSTS_DIR, `${req.params.slug}.md`);
  if (!existsSync(filepath)) return res.status(404).json({ error: 'not found' });
  unlinkSync(filepath);
  res.json({ message: 'deleted' });
});

function gitPush() {
  return execSync(`cd "${BLOG_DIR}" && git push -u origin HEAD`, { encoding: 'utf-8', timeout: 30000 });
}

app.post('/api/publish', (req, res) => {
  try {
    execSync(`cd "${BLOG_DIR}" && git add content/ && git commit -m "update: content" --allow-empty`, { encoding: 'utf-8', timeout: 30000 });
    const result = gitPush();
    res.json({ message: 'published', detail: result.trim() });
  } catch (e) {
    res.status(500).json({ error: e.stderr || e.message });
  }
});

app.post('/api/publish-message', (req, res) => {
  const { message } = req.body;
  try {
    execSync(`cd "${BLOG_DIR}" && git add -A && git commit -m "${(message || 'update: content').replace(/"/g, '\\"')}" --allow-empty`, { encoding: 'utf-8', timeout: 30000 });
    const result = gitPush();
    res.json({ message: 'published', detail: result.trim() });
  } catch (e) {
    res.status(500).json({ error: e.stderr || e.message });
  }
});

app.post('/api/ai-write', async (req, res) => {
  const { prompt } = req.body;
  if (!prompt) return res.status(400).json({ error: 'prompt required' });

  const systemPrompt = '你是一个技术博客作者，用中文Markdown格式输出。内容结构清晰、语言简洁、有实际代码示例。只返回正文内容，不要包含Frontmatter。';

  res.setHeader('Content-Type', 'text/event-stream');
  res.setHeader('Cache-Control', 'no-cache');
  res.setHeader('Connection', 'keep-alive');

  const sendEvent = (data) => res.write(`data: ${JSON.stringify(data)}\n\n`);

  try {
    if (aiConfig.ollama.enabled) {
      const resp = await fetch(aiConfig.ollama.apiUrl, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          model: aiConfig.ollama.model,
          prompt: `${systemPrompt}\n\n${prompt}`,
          stream: true,
          options: aiConfig.ollama.options,
        }),
      });

      if (!resp.ok) {
        const errText = await resp.text();
        sendEvent({ error: `Ollama 请求失败 (${resp.status}): ${errText}` });
        sendEvent({ done: true });
        res.end();
        return;
      }

      const reader = resp.body.getReader();
      const decoder = new TextDecoder();
      let buffer = '';

      while (true) {
        const { done, value } = await reader.read();
        if (done) break;
        buffer += decoder.decode(value, { stream: true });
        const lines = buffer.split('\n');
        buffer = lines.pop() || '';

        for (const line of lines) {
          if (!line.trim()) continue;
          try {
            const json = JSON.parse(line);
            if (json.response) sendEvent({ content: json.response });
            if (json.done) break;
          } catch { /* skip malformed lines */ }
        }
      }

    } else if (aiConfig.qwen.enabled) {
      const resp = await fetch(aiConfig.qwen.apiUrl, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
          'Authorization': `Bearer ${aiConfig.qwen.apiKey}`,
        },
        body: JSON.stringify({
          model: aiConfig.qwen.model,
          input: {
            messages: [
              { role: 'system', content: systemPrompt },
              { role: 'user', content: prompt },
            ],
          },
          parameters: { result_format: 'message', incremental_output: true },
        }),
      });

      const reader = resp.body.getReader();
      const decoder = new TextDecoder();
      let buffer = '';

      while (true) {
        const { done, value } = await reader.read();
        if (done) break;
        buffer += decoder.decode(value, { stream: true });
        const lines = buffer.split('\n');
        buffer = lines.pop() || '';

        for (const line of lines) {
          if (!line.trim()) continue;
          try {
            const json = JSON.parse(line);
            const choice = json.output?.choices?.[0];
            if (choice?.delta?.content) sendEvent({ content: choice.delta.content });
          } catch { /* skip */ }
        }
      }

    } else if (aiConfig.openai.enabled) {
      const resp = await fetch(aiConfig.openai.apiUrl, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
          'Authorization': `Bearer ${aiConfig.openai.apiKey}`,
        },
        body: JSON.stringify({
          model: aiConfig.openai.model,
          messages: [
            { role: 'system', content: systemPrompt },
            { role: 'user', content: prompt },
          ],
          stream: true,
          temperature: 0.7,
          max_tokens: 2048,
        }),
      });

      const reader = resp.body.getReader();
      const decoder = new TextDecoder();
      let buffer = '';

      while (true) {
        const { done, value } = await reader.read();
        if (done) break;
        buffer += decoder.decode(value, { stream: true });
        const lines = buffer.split('\n');
        buffer = lines.pop() || '';

        for (const line of lines) {
          if (!line.startsWith('data: ')) continue;
          const data = line.slice(6).trim();
          if (data === '[DONE]') break;
          try {
            const json = JSON.parse(data);
            const delta = json.choices?.[0]?.delta?.content;
            if (delta) sendEvent({ content: delta });
          } catch { /* skip */ }
        }
      }
    }

    sendEvent({ done: true });
    res.end();

  } catch (e) {
    sendEvent({ error: e.message || 'AI 调用失败' });
    sendEvent({ done: true });
    res.end();
  }
});

app.listen(4329, () => {
  console.log('后台编辑器 - 爬虫与数据采集: http://localhost:4329');
});
