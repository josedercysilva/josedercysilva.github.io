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

- **HTML (`*.html`)**: Estrutura das páginas e conteúdo principal da página inicial (`data-lang="pt"` / `data-lang="en"`).
- **Markdown (`posts/<slug>/{pt,en}.md`)**: Conteúdo editorial — artigos (com imagens locais em `img/`) e página *Sobre Mim* (`posts/sobre/`).
- **JavaScript (`js/`)**: Rótulos curtos de interface (`i18n.js`), metadados dos artigos (`posts-data.js`) e lógica de renderização (`main.js`).

```text
josedercysilva.github.io/
├── index.html                  # Página inicial (Hero, Core Skills, Publicações)
├── sobre.html                  # Página Sobre Mim (carrega posts/sobre/{pt,en}.md)
├── arquivo.html                # Índice cronológico completo agrupado por ano
├── post.html                   # Leitor universal de artigos (?slug=...)
├── img/
│   └── foto_josedercysilva.jpg # Foto do perfil
├── css/
│   └── style.css               # Estilos minimalistas + Temas (Dark Charcoal / Light Papel)
├── js/
│   ├── main.js                 # Controlador: tema, i18n via data-i18n, fetch e renderização
│   ├── i18n.js                 # Dicionário enxuto de UI (PT / EN) + dados de Core Skills
│   └── posts-data.js           # Metadados dos artigos publicados
└── posts/
    ├── sobre/                  # Bio e contatos da página Sobre
    │   ├── pt.md
    │   └── en.md
    └── <slug>/                 # Pasta por artigo (ex: mips-pipeline-verilog/)
        ├── pt.md
        ├── en.md               # Opcional se o artigo ainda estiver só em PT
        └── img/                # Imagens/SVGs referenciadas como img/arquivo.svg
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

4. **Leitor de Markdown Client-Side:**
   - Renderiza os arquivos `.md` diretamente no navegador usando `marked.min.js`, com parser de fallback offline e remoção automática de `frontmatter`.

---

## Como Adicionar um Novo Artigo

1. Crie os arquivos Markdown em `posts/<seu-slug>/pt.md` (e `en.md` se houver tradução) e coloque eventuais imagens em `posts/<seu-slug>/img/`, referenciando-as no Markdown como `![Legenda](img/diagrama.svg)`.
2. Em `posts/posts.json`, adicione a entrada do novo artigo (`slug`, `pubDate`, `tags`, `repoUrl`, `ogImage`, `pt`, `en`).
3. Execute o gerador estático (sem dependências npm):

```bash
python3 scripts/build.py
```

O script pré-renderiza as páginas estáticas bilíngues (`pt/<slug>/`, `en/<slug>/`, `sobre.html`, `en/about/`), atualiza `index.html`, `arquivo.html` e `js/posts-data.js`, e gera `sitemap.xml`, `feed.xml` (RSS) e `llms.txt` com `hreflang`, OpenGraph e JSON-LD (`TechArticle`).
