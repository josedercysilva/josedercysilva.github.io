# Portfólio Vanilla (HTML, CSS e JavaScript Puro)

Site/blog pessoal de **José Dercy**, construído **100% em Vanilla Web puro** — **zero build tools, zero bundlers, zero `npm install`**.

**Site no ar:** [josedercysilva.github.io](https://josedercysilva.github.io)

![HTML5](https://img.shields.io/badge/HTML5-E34F26?style=for-the-badge&logo=html5&logoColor=white)
![CSS3](https://img.shields.io/badge/CSS3-1572B6?style=for-the-badge&logo=css&logoColor=white)
![JavaScript](https://img.shields.io/badge/JavaScript-F7DF1E?style=for-the-badge&logo=javascript&logoColor=black)
![Markdown](https://img.shields.io/badge/Markdown-000000?style=for-the-badge&logo=markdown&logoColor=white)
![GitHub Pages](https://img.shields.io/badge/GitHub%20Pages-222222?style=for-the-badge&logo=githubpages&logoColor=white)

---

## Como Iniciar o Servidor Local

Como os navegadores bloqueiam requisições `fetch()` de arquivos locais (`file://`) por CORS, execute na raiz do projeto qualquer servidor HTTP local:

```bash
# Opção 1: Com Python 3 nativo (Recomendado)
python3 -m http.server 3000

# Opção 2: Com npx live-server (com hot-reload)
npx live-server --port=3000
```

Abra no navegador: `http://localhost:3000`

---

## Arquitetura do Projeto

- **HTML (`*.html`, `pt/`, `en/`)**: Estrutura das páginas dinâmicas (`index.html`, `arquivo.html`, `post.html`) e páginas estáticas pré-renderizadas bilíngues (`pt/<slug>/`, `en/<slug>/`, `projetos.html`, `en/projects/`, `sobre.html`, `en/about/`).
- **Markdown & Metadados (`posts/`)**: Conteúdo editorial em `posts/<slug>/{pt,en}.md` (com mídias locais em `img/`), `posts/sobre/` e catálogos `posts/posts.json` e `posts/projects.json`.
- **JavaScript (`js/`)**: Rótulos de interface (`i18n.js`), metadados gerados (`posts-data.js`, `projects-data.js`) e lógica de renderização, tema, idioma e lightbox de vídeo (`main.js`).
- **Build & SEO (`scripts/build.py`)**: Gerador estático em Python puro que pré-renderiza as rotas bilíngues, páginas de compartilhamento de vídeo (`video/<id>/`), `sitemap.xml`, `feed.xml` e `llms.txt`.

```text
josedercysilva.github.io/
├── .nojekyll                   # Desativa processamento Jekyll no GitHub Pages
├── index.html                  # Página inicial (Hero, Projetos no GitHub, Core Skills, Publicações)
├── projetos.html               # Hub de projetos open-source (PT-BR)
├── arquivo.html                # Índice cronológico completo de artigos
├── sobre.html                  # Página Sobre Mim (PT-BR)
├── post.html                   # Leitor legado (?slug=...) com redirecionamento para rota estática
├── pt/<slug>/                  # Artigos estáticos em PT-BR (+ video/<id>/ compartilhável)
├── en/
│   ├── projects/               # Hub de projetos open-source (EN)
│   ├── about/                  # Página About Me (EN)
│   └── <slug>/                 # Artigos estáticos em EN (+ video/<id>/ compartilhável)
├── img/
│   └── foto_josedercysilva.jpg # Foto do perfil
├── css/
│   └── style.css               # Estilos minimalistas + Temas (Dark Charcoal / Light Papel)
├── js/
│   ├── main.js                 # Controlador: tema, i18n, renderização e lightbox de vídeo
│   ├── i18n.js                 # Dicionário de UI (PT / EN) + dados de Core Skills
│   ├── posts-data.js           # Metadados dos artigos publicados (gerado pelo build)
│   └── projects-data.js        # Metadados dos projetos no GitHub (gerado pelo build)
├── posts/
│   ├── posts.json              # Catálogo fonte dos artigos
│   ├── projects.json           # Catálogo fonte dos projetos no GitHub
│   ├── sobre/                  # Bio e contatos da página Sobre ({pt,en}.md)
│   └── <slug>/                 # Pasta por artigo ({pt,en}.md + img/)
├── scripts/
│   └── build.py                # Gerador estático HTML/SEO/RSS/llms.txt (Python puro)
├── sitemap.xml                 # Sitemap XML com hreflang PT/EN
├── feed.xml                    # Feed RSS 2.0
├── robots.txt                  # Regras de rastreamento e ponteiro para sitemap.xml
└── llms.txt                    # Resumo estruturado para LLMs e crawlers de IA
```

---

## Recursos Implementados

1. **Estética Minimalista de Engenharia:**
   - Tema escuro padrão (`#2a2a2a` com destaque `#64ffda`) e tema claro em tom papel (`#f0f0e8` com destaque `#d85d2a`), com tipografia `Inter` e `Fira Code`.
   - Largura contida (`max-width: 800px`) focada em legibilidade.

2. **Interruptor de Tema:**
   - Detecção automática do tema do sistema operacional (`prefers-color-scheme`) e persistência no `localStorage`.

3. **Bilinguismo Nativo (PT / EN):**
   - Seletor de idioma no cabeçalho (`PT | EN`) com detecção inicial pelo `navigator.language` e troca instantânea sem recarregar a página.

4. **Pré-renderização Estática & Leitor Markdown:**
   - Páginas de artigos, projetos e bio são pré-renderizadas em HTML estático bilíngue via `scripts/build.py` (com OpenGraph, `hreflang` e JSON-LD), mantendo suporte a vídeos com link próprio e lightbox sobre o artigo, além de fallback client-side com `marked.min.js`.

---

## Como Adicionar um Novo Artigo

1. Crie os arquivos Markdown em `posts/<seu-slug>/pt.md` (e `en.md` se houver tradução) e coloque eventuais imagens em `posts/<seu-slug>/img/`, referenciando-as no Markdown como `![Legenda](img/diagrama.svg)`.
2. Em `posts/posts.json`, adicione a entrada do novo artigo (`slug`, `pubDate`, `tags`, `repoUrl`, `ogImage`, `pt`, `en`).
3. Execute o gerador estático (sem dependências npm):

```bash
python3 scripts/build.py
```

O script pré-renderiza as páginas estáticas bilíngues (`pt/<slug>/`, `en/<slug>/`, `sobre.html`, `en/about/`, `projetos.html`, `en/projects/`), atualiza `index.html`, `arquivo.html`, `js/posts-data.js` e `js/projects-data.js`, e gera `sitemap.xml`, `feed.xml` (RSS) e `llms.txt` com `hreflang`, OpenGraph e JSON-LD (`TechArticle`, `SoftwareSourceCode`).

---

## Como Adicionar um Novo Projeto

1. Em `posts/projects.json`, adicione a entrada do repositório (`id`, `pinned: true` para exibir na Home, `repo`, `repoUrl`, `languages`, `tags`, `pt`, `en` e opcionalmente `articleSlug`, `demoUrl`, `videoId`).
2. Execute `python3 scripts/build.py` para atualizar a grade da Home, `projetos.html`, `en/projects/`, `sitemap.xml` e `llms.txt`.
