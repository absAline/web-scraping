let currentSlug = null;
const editor = document.getElementById('editor-textarea');
const preview = document.getElementById('preview');

async function api(path, opts = {}) {
  const res = await fetch(path, {
    headers: { 'Content-Type': 'application/json' },
    ...opts
  });
  return res.json();
}

function updatePreview() {
  const html = marked.parse(editor.value);
  preview.innerHTML = DOMPurify.sanitize(html);
}

function insertMarkdown(before, after = '') {
  const start = editor.selectionStart;
  const end = editor.selectionEnd;
  const text = editor.value;
  const selected = text.slice(start, end);
  editor.value = text.slice(0, start) + before + selected + after + text.slice(end);
  editor.selectionStart = start + before.length;
  editor.selectionEnd = start + before.length + selected.length;
  editor.focus();
  updatePreview();
}

function wrapMarkdown(cmd) {
  const pairs = {
    bold: ['**', '**'],
    italic: ['*', '*'],
    code: ['`', '`'],
    quote: ['> ', ''],
    heading: ['## ', ''],
    ul: ['- ', ''],
    ol: ['1. ', ''],
    link: ['[', '](url)'],
    image: ['![alt](', ')'],
    hr: ['\n---\n', ''],
  };
  const p = pairs[cmd];
  if (!p) return;
  insertMarkdown(p[0], p[1]);
}

editor.addEventListener('input', updatePreview);
editor.addEventListener('keydown', e => {
  if (e.key === 'Tab') {
    e.preventDefault();
    insertMarkdown('  ');
  }
});

document.getElementById('editor-toolbar').addEventListener('click', e => {
  const btn = e.target.closest('button');
  if (!btn) return;
  const cmd = btn.dataset.cmd;
  if (cmd === 'image') {
    const url = prompt('输入图片 URL:');
    if (url) insertMarkdown('![图](' + url + ')');
    return;
  }
  if (cmd === 'link') {
    const text = prompt('链接文字:');
    const url = prompt('链接 URL:');
    if (text && url) insertMarkdown('[' + text + '](', url + ')');
    return;
  }
  wrapMarkdown(cmd);
});

async function loadPostList() {
  const posts = await api('/api/posts');
  const list = document.getElementById('post-list');
  list.innerHTML = posts.map(p => `
    <div class="post-item${p.slug === currentSlug ? ' active' : ''}" data-slug="${p.slug}">
      <div class="post-title">${p.title}</div>
      <div class="post-date">${p.pubDate}</div>
    </div>
  `).join('');
  list.querySelectorAll('.post-item').forEach(el => {
    el.addEventListener('click', () => loadPost(el.dataset.slug));
  });
}

async function loadPost(slug) {
  currentSlug = slug;
  const post = await api(`/api/posts/${slug}`);
  document.getElementById('post-title').value = post.title || '';
  document.getElementById('post-description').value = post.description || '';
  document.getElementById('post-date').value = post.pubDate || '';
  document.getElementById('post-slug').value = post.slug;
  editor.value = post.body || '';
  updatePreview();
  loadPostList();
  document.getElementById('save-status').textContent = '';
  document.getElementById('delete-btn').classList.remove('hidden');
}

function getCurrentPost() {
  return {
    slug: document.getElementById('post-slug').value || undefined,
    title: document.getElementById('post-title').value.trim(),
    description: document.getElementById('post-description').value.trim(),
    pubDate: document.getElementById('post-date').value.trim(),
    body: editor.value
  };
}

async function savePost() {
  const data = getCurrentPost();
  if (!data.title) { alert('请填写文章标题'); return; }
  if (!data.body) { alert('请填写文章内容'); return; }
  const result = await api('/api/posts', {
    method: 'POST',
    body: JSON.stringify(data)
  });
  currentSlug = result.slug;
  document.getElementById('post-slug').value = result.slug;
  document.getElementById('save-status').textContent = '✅ 已保存  ' + new Date().toLocaleTimeString();
  document.getElementById('delete-btn').classList.remove('hidden');
  loadPostList();
}

async function deletePost() {
  if (!currentSlug) return;
  document.getElementById('delete-modal').classList.remove('hidden');
}

async function confirmDelete() {
  if (!currentSlug) return;
  await api(`/api/posts/${currentSlug}`, { method: 'DELETE' });
  document.getElementById('delete-modal').classList.add('hidden');
  newPost();
}

async function newPost() {
  currentSlug = null;
  document.getElementById('post-title').value = '';
  document.getElementById('post-description').value = '';
  document.getElementById('post-date').value = '';
  document.getElementById('post-slug').value = '';
  document.getElementById('save-status').textContent = '';
  editor.value = '';
  updatePreview();
  document.getElementById('delete-btn').classList.add('hidden');
  loadPostList();
}

function showPublishModal() {
  document.getElementById('publish-modal').classList.remove('hidden');
  document.getElementById('publish-result').classList.add('hidden');
  document.getElementById('publish-result').textContent = '';
}

function toggleSidebar() {
  const sidebar = document.getElementById('sidebar');
  const btn = document.getElementById('sidebar-toggle');
  sidebar.classList.toggle('collapsed');
  btn.textContent = sidebar.classList.contains('collapsed') ? '▶' : '◀';
}

document.getElementById('sidebar-toggle').addEventListener('click', toggleSidebar);
document.getElementById('ai-header').addEventListener('click', () => {
  const body = document.getElementById('ai-body');
  const toggle = document.querySelector('.ai-toggle');
  body.classList.toggle('collapsed');
  toggle.classList.toggle('collapsed');
});
document.getElementById('ai-write-btn').addEventListener('click', async () => {
  const prompt = document.getElementById('ai-prompt').value.trim();
  if (!prompt) { alert('请先输入你想让 AI 写的内容'); return; }
  const btn = document.getElementById('ai-write-btn');
  const status = document.getElementById('ai-status');
  btn.disabled = true;
  btn.textContent = '⏳ AI 写作中...';
  status.textContent = '正在生成...';

  const existingContent = editor.value;
  const cursorPos = editor.value.length;
  if (existingContent) editor.value += '\n\n';

  try {
    const resp = await fetch('/api/ai-write', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ prompt }),
    });

    const reader = resp.body.getReader();
    const decoder = new TextDecoder();
    let buffer = '';
    let fullContent = '';

    while (true) {
      const { done, value } = await reader.read();
      if (done) break;
      buffer += decoder.decode(value, { stream: true });
      const lines = buffer.split('\n');
      buffer = lines.pop() || '';

      for (const line of lines) {
        if (!line.startsWith('data: ')) continue;
        const data = line.slice(6).trim();
        if (!data) continue;
        try {
          const json = JSON.parse(data);
          if (json.error) {
            status.textContent = '❌ ' + json.error;
            btn.disabled = false;
            btn.textContent = '✨ AI帮你写';
            return;
          }
          if (json.done) break;
          if (json.content) {
            fullContent += json.content;
            editor.value = (existingContent ? existingContent + '\n\n' : '') + fullContent;
            updatePreview();
          }
        } catch { /* skip */ }
      }
    }

    status.textContent = '✅ 已追加到编辑器';

  } catch (e) {
    status.textContent = '❌ 请求失败: ' + e.message;
  }

  btn.disabled = false;
  btn.textContent = '✨ AI帮你写';
});
document.getElementById('new-post-btn').addEventListener('click', newPost);
document.getElementById('save-btn').addEventListener('click', savePost);
document.getElementById('delete-btn').addEventListener('click', deletePost);
document.getElementById('publish-btn').addEventListener('click', showPublishModal);

document.getElementById('cancel-delete-btn').addEventListener('click', () => {
  document.getElementById('delete-modal').classList.add('hidden');
});
document.getElementById('confirm-delete-btn').addEventListener('click', confirmDelete);

document.getElementById('cancel-publish-btn').addEventListener('click', () => {
  document.getElementById('publish-modal').classList.add('hidden');
});
document.getElementById('confirm-publish-btn').addEventListener('click', async () => {
  const btn = document.getElementById('confirm-publish-btn');
  const resultEl = document.getElementById('publish-result');
  const msg = document.getElementById('commit-message').value.trim() || 'update: content';
  btn.disabled = true;
  btn.textContent = '⏳ 发布中...';
  resultEl.classList.remove('hidden');
  resultEl.textContent = '正在提交并推送...';
  const res = await api('/api/publish-message', {
    method: 'POST',
    body: JSON.stringify({ message: msg })
  });
  if (res.error) {
    resultEl.textContent = '❌ 发布失败:\n' + res.error;
    btn.disabled = false;
    btn.textContent = '确认发布';
  } else {
    resultEl.textContent = '✅ 发布成功!\n\n' + (res.detail || '');
    btn.textContent = '关闭';
    btn.onclick = () => document.getElementById('publish-modal').classList.add('hidden');
    btn.disabled = false;
  }
});

document.addEventListener('keydown', e => {
  if ((e.metaKey || e.ctrlKey) && e.key === 's') {
    e.preventDefault();
    savePost();
  }
});

document.addEventListener('DOMContentLoaded', () => {
  loadPostList();
});
