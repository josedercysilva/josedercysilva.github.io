import { POSTS } from './posts-data.js?v=9';
import { PROJECTS } from './projects-data.js?v=3';
import { UI } from './i18n.js?v=13';

/* =========================================================
   ESTADO GLOBAL DA APLICAÇÃO
   ========================================================= */
let currentLang = localStorage.getItem('idioma') ||
  ((navigator.language && navigator.language.toLowerCase().startsWith('pt')) ? 'pt' : 'en');

let currentTheme = localStorage.getItem('tema');
if (!currentTheme) {
  const prefereEscuro = window.matchMedia && window.matchMedia('(prefers-color-scheme: dark)').matches;
  currentTheme = prefereEscuro ? 'escuro' : 'claro';
}

/* =========================================================
   GERENCIAMENTO DE TEMA (Dark Charcoal / Light)
   ========================================================= */
function aplicarTema(tema, salvarManual = false) {
  currentTheme = tema;
  if (salvarManual) {
    localStorage.setItem('tema', tema);
    localStorage.setItem('tema-manual', 'true');
  }

  const toggle = document.getElementById('toggle-tema');

  if (tema === 'claro') {
    document.body.classList.add('tema-claro');
    if (toggle) toggle.checked = false;
  } else {
    document.body.classList.remove('tema-claro');
    if (toggle) toggle.checked = true;
  }
}

if (window.matchMedia) {
  window.matchMedia('(prefers-color-scheme: dark)').addEventListener('change', (e) => {
    if (!localStorage.getItem('tema-manual')) {
      aplicarTema(e.matches ? 'escuro' : 'claro', false);
    }
  });
}

/* =========================================================
   GERENCIAMENTO DE IDIOMA (i18n)
   ========================================================= */
function aplicarIdiomaDocumento() {
  document.documentElement.lang = currentLang === 'pt' ? 'pt-BR' : 'en';
}

function setIdioma(novoIdioma) {
  if (novoIdioma !== 'pt' && novoIdioma !== 'en') return;
  currentLang = novoIdioma;
  localStorage.setItem('idioma', novoIdioma);
  aplicarIdiomaDocumento();
  atualizarBotoesIdioma();
  renderizarPagina();
}

function atualizarBotoesIdioma() {
  const btnPt = document.getElementById('btn-lang-pt');
  const btnEn = document.getElementById('btn-lang-en');
  if (btnPt) btnPt.classList.toggle('ativo', currentLang === 'pt');
  if (btnEn) btnEn.classList.toggle('ativo', currentLang === 'en');
}

function aplicarTraducoesUI(t) {
  document.querySelectorAll('[data-i18n]').forEach((el) => {
    const key = el.getAttribute('data-i18n');
    if (key && t[key]) {
      el.textContent = t[key];
    }
  });
}

/* =========================================================
   UTILITÁRIOS: DATA, MARKDOWN & COMPONENTES COMPARTILHADOS
   ========================================================= */
function formatarData(dataStr, lang, formato = 'long') {
  const [ano, mes, dia] = dataStr.split('-').map(Number);
  const data = new Date(ano, mes - 1, dia);
  const locale = lang === 'pt' ? 'pt-BR' : 'en-US';

  if (formato === 'short') {
    return new Intl.DateTimeFormat(locale, {
      month: 'short',
      day: 'numeric'
    }).format(data);
  }

  return new Intl.DateTimeFormat(locale, {
    year: 'numeric',
    month: 'short',
    day: 'numeric'
  }).format(data);
}

function stripFrontmatter(text) {
  return text.replace(/^---[\s\S]*?---\s*/, '');
}

function parseMarkdownFallback(text) {
  let html = text.replace(/```([a-z0-9_-]*)\n([\s\S]*?)```/gim, (match, lang, code) => {
    const escaped = code.replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;');
    return `<pre><code class="language-${lang}">${escaped}</code></pre>`;
  });

  html = html.replace(/^---$/gim, '<hr>');
  html = html.replace(/^### (.*$)/gim, '<h3>$1</h3>');
  html = html.replace(/^## (.*$)/gim, '<h2>$1</h2>');
  html = html.replace(/^# (.*$)/gim, '<h1>$1</h1>');
  html = html.replace(/^\> (.*$)/gim, '<blockquote>$1</blockquote>');
  html = html.replace(/^\- (.*$)/gim, '<li>$1</li>');
  html = html.replace(/(<li>[\s\S]*?<\/li>)/gim, '<ul>$1</ul>');
  html = html.replace(/<\/ul>\s*<ul>/gim, '');
  html = html.replace(/\*\*([^*]+)\*\*/gim, '<strong>$1</strong>');
  html = html.replace(/\*([^*]+)\*/gim, '<em>$1</em>');
  html = html.replace(/`([^`]+)`/gim, '<code>$1</code>');
  html = html.replace(/!\[([^\]]*)\]\(([^)]+)\)/gim, '<img src="$2" alt="$1">');
  html = html.replace(/\[([^\]]+)\]\(([^)]+)\)/gim, '<a href="$2" target="_blank" rel="noopener noreferrer">$1</a>');

  return html.split(/\n\n+/).map((p) => {
    const trimmed = p.trim();
    if (!trimmed) return '';
    if (
      trimmed.startsWith('<h') ||
      trimmed.startsWith('<pre') ||
      trimmed.startsWith('<ul') ||
      trimmed.startsWith('<blockquote') ||
      trimmed.startsWith('<figure') ||
      trimmed.startsWith('<hr')
    ) {
      return trimmed;
    }
    return `<p>${trimmed}</p>`;
  }).join('\n');
}

function renderMarkdown(mdText) {
  const textoLimpo = stripFrontmatter(mdText);
  if (window.marked && typeof window.marked.parse === 'function') {
    return window.marked.parse(textoLimpo);
  }
  return parseMarkdownFallback(textoLimpo);
}

function aplicarSyntaxHighlight(container) {
  if (!container || !window.hljs) return;
  const blocos = container.querySelectorAll('pre code');
  blocos.forEach((bloco) => {
    const classes = Array.from(bloco.classList);
    const langClass = classes.find((c) => c.startsWith('language-'));
    const lang = langClass ? langClass.slice('language-'.length) : '';
    const isPlainText =
      !lang ||
      lang === 'text' ||
      lang === 'plaintext' ||
      lang === 'ascii';
    if (isPlainText) return;
    if (typeof window.hljs.getLanguage === 'function' && !window.hljs.getLanguage(lang)) return;
    try {
      window.hljs.highlightElement(bloco);
    } catch {}
  });
}

function resolverImagensRelativas(container, filePath) {
  if (!container || !filePath) return;
  const idx = filePath.lastIndexOf('/');
  const baseDir = idx >= 0 ? filePath.slice(0, idx + 1) : '';
  const isAbsoluteOrSpecial = /^(?:[a-z][a-z0-9+.-]*:|\/\/|\/|#)/i;

  container.querySelectorAll('a[href]').forEach((a) => {
    const rawHref = (a.getAttribute('href') || '').trim();
    if (!rawHref || isAbsoluteOrSpecial.test(rawHref)) return;
    if (baseDir && rawHref.startsWith(baseDir)) return;
    const resolvedHref = baseDir + rawHref.replace(/^\.\//, '');
    a.setAttribute('href', resolvedHref);
    a.setAttribute('target', '_blank');
    a.setAttribute('rel', 'noopener noreferrer');
  });

  const resolverAtributoRelativo = (el, attr) => {
    const raw = (el.getAttribute(attr) || '').trim();
    if (!raw || isAbsoluteOrSpecial.test(raw)) return;
    if (baseDir && raw.startsWith(baseDir)) return;
    el.setAttribute(attr, baseDir + raw.replace(/^\.\//, ''));
  };

  container.querySelectorAll('video').forEach((video) => {
    resolverAtributoRelativo(video, 'src');
    resolverAtributoRelativo(video, 'poster');
  });
  container.querySelectorAll('source[src]').forEach((source) => {
    resolverAtributoRelativo(source, 'src');
  });

  container.querySelectorAll('img[src]').forEach((img) => {
    const rawSrc = (img.getAttribute('src') || '').trim();
    const resolvedSrc = (!rawSrc || isAbsoluteOrSpecial.test(rawSrc))
      ? rawSrc
      : baseDir + rawSrc.replace(/^\.\//, '');

    if (resolvedSrc !== rawSrc) {
      img.setAttribute('src', resolvedSrc);
    }
    img.setAttribute('loading', 'lazy');

    const parent = img.parentElement;
    if (parent && parent.tagName === 'P' && parent.children.length === 1) {
      const hasNonWhitespaceText = Array.from(parent.childNodes).some(
        (node) => node.nodeType === Node.TEXT_NODE && node.textContent.trim() !== ''
      );
      if (!hasNonWhitespaceText) {
        const figure = document.createElement('figure');
        figure.className = 'prose-figure';

        const link = document.createElement('a');
        link.href = resolvedSrc;
        link.target = '_blank';
        link.rel = 'noopener noreferrer';
        link.appendChild(img);
        figure.appendChild(link);

        const altText = (img.getAttribute('alt') || '').trim();
        if (altText) {
          const figcaption = document.createElement('figcaption');
          figcaption.textContent = altText;
          figure.appendChild(figcaption);
        }

        parent.replaceWith(figure);
      }
    }
  });
}

async function carregarMarkdownNoElemento(filePath, targetEl, loadingText = 'Carregando...') {
  if (!targetEl) return;
  try {
    targetEl.innerHTML = `<p style="color: var(--text-muted); font-family: var(--font-mono);">${loadingText}</p>`;
    const res = await fetch(filePath, { cache: 'no-cache' });
    if (!res.ok) throw new Error(`HTTP ${res.status}`);
    const markdown = await res.text();
    const tpl = document.createElement('template');
    tpl.innerHTML = renderMarkdown(markdown);
    resolverImagensRelativas(tpl.content, filePath);
    targetEl.innerHTML = '';
    targetEl.appendChild(tpl.content);
    aplicarSyntaxHighlight(targetEl);
  } catch (err) {
    console.error('Erro ao carregar Markdown:', err);
    targetEl.innerHTML = `<p style="color: #ef4444; font-family: var(--font-mono);">Erro ao carregar conteúdo (${err.message}). Certifique-se de estar rodando via servidor HTTP (ex: python3 -m http.server).</p>`;
  }
}

function renderEmptyPublicationsBox(t) {
  return `
    <div class="empty-publications-box">
      <div class="empty-pub-icon">
        <svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.75" stroke-linecap="round" stroke-linejoin="round">
          <path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z"></path>
          <polyline points="14 2 14 8 20 8"></polyline>
          <line x1="16" y1="13" x2="8" y2="13"></line>
          <line x1="16" y1="17" x2="8" y2="17"></line>
          <polyline points="10 9 9 9 8 9"></polyline>
        </svg>
      </div>
      <h4 class="empty-pub-title">${t['section.empty.title']}</h4>
      <p class="empty-pub-desc">${t['section.empty.desc']}</p>
    </div>
  `;
}

/* =========================================================
   RENDERIZAÇÃO DINÂMICA DAS PÁGINAS
   ========================================================= */
function renderizarHome() {
  const t = UI[currentLang];

  // Seção Editorial de Habilidades (4 Colunas)
  const skillsSection = document.getElementById('skills-section');
  if (skillsSection && t.skills) {
    const sData = t.skills;
    const columnsHtml = sData.columns.map(col => `
      <div class="skills-editorial-col">
        <h4 class="skills-editorial-col-title">${col.title}</h4>
        <ul class="skills-editorial-list">
          ${col.items.map(item => `<li>${item}</li>`).join('')}
        </ul>
      </div>
    `).join('');

    skillsSection.innerHTML = `
      <div class="skills-editorial-label">${sData.label}</div>
      <div class="skills-editorial-grid">
        ${columnsHtml}
      </div>
    `;
  }

  // Projetos no GitHub (Estilo gitprofile)
  const pinnedGrid = document.getElementById('pinned-projects-grid');
  const pinnedProjects = PROJECTS.filter((p) => p.pinned !== false);
  const elProjectsSub = document.getElementById('section-projects-subtitle');
  if (elProjectsSub) {
    elProjectsSub.textContent = t['section.projects.subtitle'].replace('{count}', String(pinnedProjects.length));
  }
  if (pinnedGrid) {
    pinnedGrid.innerHTML = pinnedProjects.map((p) => {
      const info = p[currentLang] || p.pt;
      const shortName = p.repo.split('/').pop();
      const primaryLang = p.primaryLanguage || (p.languages && p.languages[0]) || '';
      const langColor = p.languageColor || '#64ffda';
      return `
        <a href="${p.repoUrl}" target="_blank" rel="noopener noreferrer" class="gitprofile-project-card">
          <div>
            <div class="gp-card-title">
              <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M10 13a5 5 0 0 0 7.54.54l3-3a5 5 0 0 0-7.07-7.07l-1.72 1.71"></path><path d="M14 11a5 5 0 0 0-7.54-.54l-3 3a5 5 0 0 0 7.07 7.07l1.71-1.71"></path></svg>
              <span>${shortName}</span>
            </div>
            <p class="gp-card-desc">${info.shortDesc}</p>
          </div>
          <div class="gp-card-meta">
            <span>GitHub ↗</span>
            <span class="gp-lang"><span class="gp-lang-dot" style="background: ${langColor};"></span>${primaryLang}</span>
          </div>
        </a>
      `;
    }).join('');
  }
  const elProjectsCta = document.getElementById('projects-cta-btn');
  const projectsHref = currentLang === 'en' ? 'en/projects/' : 'projetos.html';
  if (elProjectsCta) {
    elProjectsCta.textContent = t['projects.seeAll'];
    elProjectsCta.setAttribute('href', projectsHref);
  }
  const navProjects = document.getElementById('nav-projects');
  if (navProjects) navProjects.setAttribute('href', projectsHref);

  // Publicações Recentes
  const postsOrdenados = [...POSTS].sort((a, b) => new Date(b.pubDate) - new Date(a.pubDate));
  const recentPosts = postsOrdenados.slice(0, 10);

  const elCounter = document.getElementById('section-recent-counter');
  const containerPosts = document.getElementById('recent-posts-list');
  const elArchiveContainer = document.querySelector('.archive-action-container');

  if (postsOrdenados.length === 0) {
    if (elCounter) elCounter.textContent = t['section.empty.badge'];
    if (containerPosts) containerPosts.innerHTML = renderEmptyPublicationsBox(t);
    if (elArchiveContainer) elArchiveContainer.style.display = 'none';
    return;
  }

  if (elCounter) {
    elCounter.textContent = t['section.recent.showing']
      .replace('{count}', String(recentPosts.length))
      .replace('{total}', String(postsOrdenados.length));
  }
  if (elArchiveContainer) elArchiveContainer.style.display = '';

  if (containerPosts) {
    containerPosts.innerHTML = recentPosts.map((post) => {
      const info = post[currentLang] || post['pt'];
      const dataFormatada = formatarData(post.pubDate, currentLang);
      const tagsHtml = post.tags && post.tags.length > 0
        ? `<div class="post-tags">${post.tags.map(tag => `<span class="tag">#${tag}</span>`).join('')}</div>`
        : '';

      const targetLang = post[currentLang] ? currentLang : 'pt';
      return `
        <a href="${targetLang}/${encodeURIComponent(post.slug)}/" class="post-card">
          <div class="post-card-date">${dataFormatada}</div>
          <div class="post-card-title">${info.title}</div>
          <div class="post-card-desc">${info.description}</div>
          ${tagsHtml}
        </a>
      `;
    }).join('');
  }

  const elArchiveBtn = document.getElementById('archive-cta-btn');
  if (elArchiveBtn) {
    elArchiveBtn.textContent = t['archive.btn'].replace('{count}', String(postsOrdenados.length));
  }

  const aboutHref = currentLang === 'en' ? 'en/about/' : 'sobre.html';
  const navAbout = document.getElementById('nav-about');
  if (navAbout) navAbout.setAttribute('href', aboutHref);
  const heroAbout = document.querySelector('.hero-about-card');
  if (heroAbout) heroAbout.setAttribute('href', aboutHref);
}

function renderizarArquivo() {
  const t = UI[currentLang];
  const postsOrdenados = [...POSTS].sort((a, b) => new Date(b.pubDate) - new Date(a.pubDate));

  const elDesc = document.getElementById('archive-desc');
  const container = document.getElementById('archive-years-container');

  if (postsOrdenados.length === 0) {
    if (elDesc) elDesc.textContent = t['section.empty.desc'];
    if (container) container.innerHTML = renderEmptyPublicationsBox(t);
    return;
  }

  if (elDesc) {
    elDesc.textContent = t['archive.desc'].replace('{count}', String(postsOrdenados.length));
  }

  const postsPorAno = postsOrdenados.reduce((acc, post) => {
    const ano = post.pubDate.split('-')[0];
    if (!acc[ano]) acc[ano] = [];
    acc[ano].push(post);
    return acc;
  }, {});

  const anos = Object.keys(postsPorAno).sort((a, b) => Number(b) - Number(a));

  if (container) {
    container.innerHTML = anos.map((ano) => {
      const listaHtml = postsPorAno[ano].map((post) => {
        const info = post[currentLang] || post['pt'];
        const dataFormatada = formatarData(post.pubDate, currentLang, 'short');
        const tagsHtml = post.tags && post.tags.length > 0
          ? `<div style="margin-top: 0.4rem; display: flex; gap: 0.4rem; flex-wrap: wrap;">
              ${post.tags.map(tag => `<span class="tag" style="font-size: 0.7rem; padding: 0.1rem 0.5rem;">#${tag}</span>`).join('')}
             </div>`
          : '';

        const targetLang = post[currentLang] ? currentLang : 'pt';
        return `
          <a href="${targetLang}/${encodeURIComponent(post.slug)}/" class="archive-row">
            <div>
              <span class="archive-row-title">${info.title}</span>
              ${tagsHtml}
            </div>
            <span class="archive-row-date">${dataFormatada}</span>
          </a>
        `;
      }).join('');

      return `
        <div style="margin-bottom: 3rem;">
          <h2 style="font-family: var(--font-mono); color: var(--accent); font-size: 1.3rem; margin-bottom: 1rem; border-bottom: 1px solid var(--border-color); padding-bottom: 0.3rem;">
            ${ano}
          </h2>
          <div>
            ${listaHtml}
          </div>
        </div>
      `;
    }).join('');
  }

  const navAbout = document.getElementById('nav-about');
  if (navAbout) navAbout.setAttribute('href', currentLang === 'en' ? 'en/about/' : 'sobre.html');
  const navProjects = document.getElementById('nav-projects');
  if (navProjects) navProjects.setAttribute('href', currentLang === 'en' ? 'en/projects/' : 'projetos.html');
}

async function renderizarPost() {
  const t = UI[currentLang];
  const params = new URLSearchParams(window.location.search);
  const slug = params.get('slug');

  const post = slug ? POSTS.find(p => p.slug === slug) : POSTS[0];

  const outroIdioma = currentLang === 'pt' ? 'en' : 'pt';
  const elNotice = document.getElementById('post-translation-btn');
  if (elNotice) {
    if (post && post[outroIdioma]) {
      elNotice.style.display = '';
      elNotice.textContent = `${t['post.translationNotice']} →`;
      elNotice.onclick = (e) => {
        e.preventDefault();
        setIdioma(outroIdioma);
      };
    } else {
      elNotice.style.display = 'none';
    }
  }

  const elDate = document.getElementById('post-date');
  const elTitle = document.getElementById('post-title');
  const elDesc = document.getElementById('post-desc');
  const elTags = document.getElementById('post-tags');
  const elBody = document.getElementById('post-body');

  if (post) {
    const targetLang = post[currentLang] ? currentLang : 'pt';
    window.location.replace(`${targetLang}/${encodeURIComponent(post.slug)}/`);
    return;
  }

  if (!post) {
    if (elDate) elDate.textContent = '404';
    if (elTitle) elTitle.textContent = t['post.notFoundTitle'];
    if (elDesc) elDesc.textContent = t['post.notFoundDesc'];
    if (elTags) elTags.innerHTML = '';
    if (elBody) {
      elBody.innerHTML = `<p><a href="arquivo.html">${t['archive.title']} →</a></p>`;
    }
    document.title = `${t['post.notFoundTitle']} | José Dercy`;
    return;
  }

  const info = post[currentLang] || post['pt'];

  if (elDate) {
    const [ano, mes, dia] = post.pubDate.split('-').map(Number);
    const dataObj = new Date(ano, mes - 1, dia);
    elDate.textContent = new Intl.DateTimeFormat(currentLang === 'pt' ? 'pt-BR' : 'en-US', {
      year: 'numeric',
      month: 'long',
      day: 'numeric'
    }).format(dataObj);
  }

  if (elTitle) elTitle.textContent = info.title;
  document.title = `${info.title} | José Dercy`;

  if (elDesc) elDesc.textContent = info.description;

  if (elTags) {
    elTags.innerHTML = (post.tags || []).map(tag => `<span class="tag">#${tag}</span>`).join('');
  }

  await carregarMarkdownNoElemento(info.file, elBody, 'Carregando artigo...');
}

async function renderizarSobre() {
  const t = UI[currentLang];
  const outroIdioma = currentLang === 'pt' ? 'en' : 'pt';

  const elNotice = document.getElementById('about-translation-btn');
  if (elNotice) {
    elNotice.textContent = `${t['about.translationNotice']} →`;
    elNotice.onclick = (e) => {
      e.preventDefault();
      setIdioma(outroIdioma);
    };
  }

  document.title = `${t['about.title']} | José Dercy`;

  await carregarMarkdownNoElemento(
    `posts/sobre/${currentLang}.md`,
    document.getElementById('about-body'),
    'Carregando...'
  );
}

/* =========================================================
   VÍDEOS: COMPARTILHAMENTO & LIGHTBOX SOBRE O ARTIGO
   ========================================================= */
function obterUrlCompartilhamentoVideo(videoId) {
  let base = window.location.href.split('#')[0].split('?')[0];
  base = base.replace(/index\.html$/i, '');
  if (!base.endsWith('/')) base += '/';
  return new URL(`video/${encodeURIComponent(videoId)}/`, base).href;
}

async function copiarTextoClipboard(texto) {
  if (navigator.clipboard && typeof navigator.clipboard.writeText === 'function') {
    try {
      await navigator.clipboard.writeText(texto);
      return true;
    } catch {}
  }
  const textarea = document.createElement('textarea');
  textarea.value = texto;
  textarea.setAttribute('readonly', '');
  textarea.style.position = 'fixed';
  textarea.style.opacity = '0';
  document.body.appendChild(textarea);
  textarea.select();
  let ok = false;
  try {
    ok = document.execCommand('copy');
  } catch {}
  textarea.remove();
  return ok;
}

function feedbackBotaoCopiado(btn, textoCopiado) {
  const span = btn.querySelector('span');
  if (!span) return;
  if (!btn.dataset.originalLabel) {
    btn.dataset.originalLabel = span.textContent;
  }
  if (btn._copyTimer) {
    clearTimeout(btn._copyTimer);
  }
  span.textContent = textoCopiado;
  btn.classList.add('copiado');
  btn._copyTimer = setTimeout(() => {
    span.textContent = btn.dataset.originalLabel;
    btn.classList.remove('copiado');
  }, 2200);
}

function abrirModalVideo(figure, { fromDeepLink = false } = {}) {
  if (!figure || document.querySelector('.video-modal-backdrop')) return;

  const t = UI[currentLang] || UI.pt;
  const inlineVideo = figure.querySelector('video');
  if (!inlineVideo) return;

  const videoId = figure.dataset.videoId || inlineVideo.dataset.videoId || 'video';
  const captionEl = figure.querySelector('figcaption');
  const captionText = captionEl ? captionEl.textContent.trim() : '';

  const startTime = Number.isFinite(inlineVideo.currentTime) ? inlineVideo.currentTime : 0;
  inlineVideo.pause();

  if (fromDeepLink) {
    figure.scrollIntoView({ behavior: 'auto', block: 'center' });
  }

  const backdrop = document.createElement('div');
  backdrop.className = 'video-modal-backdrop';
  backdrop.setAttribute('role', 'dialog');
  backdrop.setAttribute('aria-modal', 'true');
  backdrop.setAttribute('aria-label', captionText || t['video.openFocus']);

  const dialog = document.createElement('div');
  dialog.className = 'video-modal-dialog';

  const header = document.createElement('div');
  header.className = 'video-modal-header';

  const actions = document.createElement('div');
  actions.className = 'video-modal-actions';

  const copyBtn = document.createElement('button');
  copyBtn.type = 'button';
  copyBtn.className = 'video-action-btn';
  copyBtn.innerHTML = `<svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M10 13a5 5 0 0 0 7.54.54l3-3a5 5 0 0 0-7.07-7.07l-1.72 1.71"></path><path d="M14 11a5 5 0 0 0-7.54-.54l-3 3a5 5 0 0 0 7.07 7.07l1.71-1.71"></path></svg><span>${t['video.copyLink']}</span>`;
  copyBtn.addEventListener('click', async () => {
    const ok = await copiarTextoClipboard(obterUrlCompartilhamentoVideo(videoId));
    if (ok) feedbackBotaoCopiado(copyBtn, t['video.copied']);
  });

  const readBtn = document.createElement('button');
  readBtn.type = 'button';
  readBtn.className = 'video-action-btn';
  readBtn.textContent = t['video.readArticle'];

  const closeBtn = document.createElement('button');
  closeBtn.type = 'button';
  closeBtn.className = 'video-action-btn video-modal-close';
  closeBtn.setAttribute('aria-label', t['video.closeAria']);
  closeBtn.textContent = '×';

  actions.append(copyBtn, readBtn, closeBtn);
  header.appendChild(actions);

  const modalVideo = document.createElement('video');
  modalVideo.className = 'video-modal-player';
  modalVideo.controls = true;
  modalVideo.playsInline = true;
  if (inlineVideo.hasAttribute('muted') || inlineVideo.muted) {
    modalVideo.muted = true;
  }
  if (inlineVideo.poster) {
    modalVideo.poster = inlineVideo.poster;
  }
  const sources = inlineVideo.querySelectorAll('source');
  if (sources.length > 0) {
    sources.forEach((srcEl) => {
      const cloned = document.createElement('source');
      cloned.src = srcEl.src;
      if (srcEl.type) cloned.type = srcEl.type;
      modalVideo.appendChild(cloned);
    });
  } else if (inlineVideo.src) {
    modalVideo.src = inlineVideo.src;
  }

  if (startTime > 0) {
    modalVideo.addEventListener('loadedmetadata', () => {
      try {
        modalVideo.currentTime = startTime;
      } catch {}
    }, { once: true });
  }

  dialog.append(header, modalVideo);

  if (captionText) {
    const cap = document.createElement('p');
    cap.className = 'video-modal-caption';
    cap.textContent = captionText;
    dialog.appendChild(cap);
  }

  const hint = document.createElement('p');
  hint.className = 'video-modal-hint';
  hint.textContent = t['video.modalHint'];
  dialog.appendChild(hint);

  backdrop.appendChild(dialog);
  document.body.appendChild(backdrop);
  document.body.classList.add('video-modal-aberto');

  requestAnimationFrame(() => {
    backdrop.classList.add('visivel');
  });

  modalVideo.play().catch(() => {});

  const fecharModal = () => {
    document.removeEventListener('keydown', onKeyDown);
    const resumeTime = Number.isFinite(modalVideo.currentTime) ? modalVideo.currentTime : 0;
    modalVideo.pause();
    backdrop.remove();
    document.body.classList.remove('video-modal-aberto');

    if (resumeTime > 0 && inlineVideo.readyState >= 1) {
      try {
        inlineVideo.currentTime = resumeTime;
      } catch {}
    }

    const rect = figure.getBoundingClientRect();
    if (rect.top < 0 || rect.bottom > window.innerHeight) {
      figure.scrollIntoView({ behavior: 'auto', block: 'center' });
    }

    const params = new URLSearchParams(window.location.search);
    if (params.has('video')) {
      window.history.replaceState(null, '', `${window.location.pathname}#video-${encodeURIComponent(videoId)}`);
    }
  };

  const onKeyDown = (e) => {
    if (e.key === 'Escape') {
      fecharModal();
    }
  };

  document.addEventListener('keydown', onKeyDown);
  backdrop.addEventListener('click', (e) => {
    if (e.target === backdrop) fecharModal();
  });
  closeBtn.addEventListener('click', fecharModal);
  readBtn.addEventListener('click', fecharModal);
}

function inicializarVideosNoArtigo(container) {
  if (!container) return;

  container.addEventListener('click', async (e) => {
    const copyBtn = e.target.closest('[data-video-copy]');
    if (copyBtn) {
      const videoId = copyBtn.getAttribute('data-video-copy');
      if (!videoId) return;
      const t = UI[currentLang] || UI.pt;
      const ok = await copiarTextoClipboard(obterUrlCompartilhamentoVideo(videoId));
      if (ok) feedbackBotaoCopiado(copyBtn, t['video.copied']);
      return;
    }

    const openBtn = e.target.closest('[data-video-open]');
    if (openBtn) {
      const figure = openBtn.closest('figure[data-video-id]');
      if (figure) abrirModalVideo(figure, { fromDeepLink: false });
    }
  });

  const targetVideoId = new URLSearchParams(window.location.search).get('video');
  if (targetVideoId) {
    const figures = container.querySelectorAll('figure[data-video-id]');
    const targetFigure = Array.from(figures).find(
      (fig) => fig.getAttribute('data-video-id') === targetVideoId
    );
    if (targetFigure) {
      abrirModalVideo(targetFigure, { fromDeepLink: true });
    }
  }
}

function renderizarPagina() {
  const t = UI[currentLang];
  aplicarTraducoesUI(t);

  if (document.getElementById('recent-posts-list')) {
    renderizarHome();
  } else if (document.getElementById('archive-years-container')) {
    renderizarArquivo();
  } else if (document.getElementById('post-body')) {
    renderizarPost();
  } else if (document.getElementById('about-page-container')) {
    renderizarSobre();
  }
}

function atualizarNavAtiva() {
  const path = window.location.pathname;
  const navHome = document.getElementById('nav-home');
  const navProjects = document.getElementById('nav-projects');
  const navAbout = document.getElementById('nav-about');
  const navArchive = document.getElementById('nav-archive');

  [navHome, navProjects, navAbout, navArchive].forEach((el) => {
    if (el) el.classList.remove('active');
  });

  if (path.includes('projetos.html') || path.includes('/en/projects/')) {
    if (navProjects) navProjects.classList.add('active');
  } else if (path.includes('arquivo.html')) {
    if (navArchive) navArchive.classList.add('active');
  } else if (path.includes('sobre.html') || path.includes('/en/about/')) {
    if (navAbout) navAbout.classList.add('active');
  } else if (!path.includes('post.html') && !path.includes('/pt/') && !path.includes('/en/')) {
    if (navHome) navHome.classList.add('active');
  }
}

/* =========================================================
   INICIALIZAÇÃO NO CARREGAMENTO DA PÁGINA
   ========================================================= */
document.addEventListener('DOMContentLoaded', () => {
  const staticPage = document.body.dataset.staticPage;
  if (staticPage) {
    currentLang = document.body.dataset.pageLang || currentLang;
  }

  aplicarTema(currentTheme);
  aplicarIdiomaDocumento();

  const toggleTema = document.getElementById('toggle-tema');
  if (toggleTema) {
    toggleTema.addEventListener('change', () => {
      aplicarTema(toggleTema.checked ? 'escuro' : 'claro', true);
    });
  }

  const navigateStaticLang = (targetLang) => {
    if (targetLang === currentLang) return;
    localStorage.setItem('idioma', targetLang);
    const altUrl = document.body.dataset.altUrl;
    if (altUrl) {
      window.location.href = altUrl;
    }
  };

  const btnPt = document.getElementById('btn-lang-pt');
  if (btnPt) {
    btnPt.addEventListener('click', () => {
      if (staticPage) navigateStaticLang('pt');
      else setIdioma('pt');
    });
  }

  const btnEn = document.getElementById('btn-lang-en');
  if (btnEn) {
    btnEn.addEventListener('click', () => {
      if (staticPage) navigateStaticLang('en');
      else setIdioma('en');
    });
  }

  atualizarBotoesIdioma();
  atualizarNavAtiva();

  if (staticPage) {
    const outroIdioma = currentLang === 'pt' ? 'en' : 'pt';
    const altBtn = document.getElementById('post-translation-btn') || document.getElementById('about-translation-btn') || document.getElementById('projects-translation-btn');
    if (altBtn) {
      altBtn.addEventListener('click', (e) => {
        if (document.body.dataset.altUrl) {
          e.preventDefault();
          navigateStaticLang(outroIdioma);
        }
      });
    }
    aplicarSyntaxHighlight(document.getElementById('post-body') || document.getElementById('about-body'));
    if (staticPage === 'post') {
      inicializarVideosNoArtigo(document.getElementById('post-body'));
    }
    return;
  }

  const navBrand = document.getElementById('nav-brand');
  const secPublicacoes = document.getElementById('publicacoes');
  if (navBrand && secPublicacoes) {
    navBrand.addEventListener('click', (e) => {
      e.preventDefault();
      secPublicacoes.scrollIntoView({ behavior: 'smooth' });
      history.pushState(null, '', '#publicacoes');
    });
  }

  renderizarPagina();
});
