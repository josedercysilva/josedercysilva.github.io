// Dicionário enxuto de interface (apenas rótulos curtos e estrutura de skills;
// textos longos ficam no HTML ou em arquivos Markdown em posts/)
export const UI = {
  pt: {
    'nav.brand': 'Artigos',
    'nav.home': 'Início',
    'nav.projects': 'Projetos',
    'nav.about': 'Sobre',
    'nav.archive': 'Publicações',
    'hero.about.title': 'Sobre mim',
    'hero.about.desc': 'Trajetória & engenharia',
    'about.back': '← Voltar para a página inicial',
    'about.title': 'Sobre Mim',
    'about.desc': 'Estudante de Engenharia na UFAM • Desenvolvimento Fullstack de ponta a ponta & Sistemas de Baixo Nível',
    'about.translationNotice': '🌐 Read this page in English',
    'about.tag.engineering': '#engenharia',
    'about.tag.lowLevel': '#baixo-nivel',
    'about.tag.linuxKernel': '#kernel-linux',
    'section.projects': 'Projetos no GitHub',
    'section.projects.subtitle': 'Principais repositórios em destaque ({count})',
    'projects.seeAll': 'Ver todos →',
    'projects.btn': 'Ver Todos os Projetos ({count}) →',
    'projects.githubBtn': 'GitHub',
    'projects.articleBtn': 'Artigo',
    'projects.demoBtn': 'Simulador',
    'projects.videoBtn': 'Vídeo',
    'projects.back': '← Voltar para a página inicial',
    'projects.title': 'Projetos',
    'projects.desc': 'Repositórios e implementações técnicas em Arquitetura de Hardware (Verilog/MIPS/FPGA), Sistemas de Baixo Nível (C/C++17, PIM/CXL, PyTorch) e Engenharia de Software.',
    'projects.translationNotice': '🌐 View this page in English',
    'section.recent': 'Artigos',
    'section.recent.showing': 'Exibindo {count} de {total} artigos',
    'section.empty.badge': 'Em breve',
    'section.empty.title': 'Ainda não há publicações',
    'section.empty.desc': 'Estou trabalhando em artigos e notas técnicas sobre desenvolvimento de sistemas, engenharia e arquitetura. Em breve novidades por aqui.',
    'archive.btn': 'Ver Todos os Artigos ({count}) →',
    'archive.title': 'Artigos',
    'archive.desc': 'Índice cronológico de todos os artigos técnicos, relatórios de arquitetura e notas de engenharia ({count} publicações).',
    'archive.back': '← Voltar para a página inicial',
    'post.back': '← Voltar para todos os artigos',
    'post.translationNotice': '🌐 Read this article in English',
    'post.notFoundTitle': 'Artigo não encontrado',
    'post.notFoundDesc': 'O artigo solicitado não existe ou foi movido. Confira todas as publicações na lista de artigos.',
    'video.copyLink': 'Copiar link do vídeo',
    'video.copied': 'Link copiado!',
    'video.openFocus': 'Assistir em destaque',
    'video.readArticle': 'Ler artigo',
    'video.closeAria': 'Fechar vídeo e ler o artigo',
    'video.modalHint': 'Clique fora do vídeo ou pressione Esc para continuar lendo o artigo',
    'footer.text': 'José Dercy • Construído com foco em simplicidade e conteúdo técnico.',
    skills: {
      label: 'CORE SKILLS',
      columns: [
        {
          title: 'LINGUAGENS',
          items: ['Linguagem C', 'Java', 'JavaScript', 'TypeScript', 'Python', 'SQL', 'Bash / Shell']
        },
        {
          title: 'SISTEMAS',
          items: ['Kernel Linux', 'POSIX Threads', 'CENT / PIM', 'Fedora (QEMU)', 'Concorrência']
        },
        {
          title: 'WEB & BACKEND',
          items: ['APIs RESTful', 'HTML5 & CSS3', 'PostgreSQL', 'Modelagem SQL', 'Arquitetura Web']
        },
        {
          title: 'FERRAMENTAS',
          items: ['Git & GitHub', 'Google Antigravity', 'Zed Editor', 'Manjaro Linux', 'GCC & Make']
        }
      ]
    }
  },
  en: {
    'nav.brand': 'Articles',
    'nav.home': 'Home',
    'nav.projects': 'Projects',
    'nav.about': 'About',
    'nav.archive': 'Publications',
    'hero.about.title': 'About me',
    'hero.about.desc': 'Background & engineering',
    'about.back': '← Back to home page',
    'about.title': 'About Me',
    'about.desc': 'Engineering Student at UFAM • End-to-End Fullstack Development & Low-Level Systems',
    'about.translationNotice': '🌐 Leia esta página em Português',
    'about.tag.engineering': '#engineering',
    'about.tag.lowLevel': '#low-level',
    'about.tag.linuxKernel': '#linux-kernel',
    'section.projects': 'GitHub Projects',
    'section.projects.subtitle': 'Showcasing {count} featured repositories',
    'projects.seeAll': 'See all →',
    'projects.btn': 'View All Projects ({count}) →',
    'projects.githubBtn': 'GitHub',
    'projects.articleBtn': 'Article',
    'projects.demoBtn': 'Simulator',
    'projects.videoBtn': 'Video',
    'projects.back': '← Back to home',
    'projects.title': 'Projects',
    'projects.desc': 'Open-source repositories and technical implementations in Hardware Architecture (Verilog/MIPS/FPGA), Low-Level Systems (C/C++17, PIM/CXL, PyTorch), and Software Engineering.',
    'projects.translationNotice': '🌐 Ver esta página em Português',
    'section.recent': 'Articles',
    'section.recent.showing': 'Showing {count} of {total} articles',
    'section.empty.badge': 'Coming soon',
    'section.empty.title': 'No publications yet',
    'section.empty.desc': 'I am currently working on technical articles and engineering notes on systems development and architecture. Stay tuned.',
    'archive.btn': 'View All Articles ({count}) →',
    'archive.title': 'Articles',
    'archive.desc': 'Chronological index of all technical articles, architecture reports, and engineering post-mortems ({count} publications).',
    'archive.back': '← Back to home',
    'post.back': '← Back to all articles',
    'post.translationNotice': '🌐 Leia este artigo em Português',
    'post.notFoundTitle': 'Article not found',
    'post.notFoundDesc': 'The requested article does not exist or has been moved. Check all publications on the articles page.',
    'video.copyLink': 'Copy video link',
    'video.copied': 'Link copied!',
    'video.openFocus': 'Watch in focus',
    'video.readArticle': 'Read article',
    'video.closeAria': 'Close video and read the article',
    'video.modalHint': 'Click outside the video or press Esc to continue reading',
    'footer.text': 'José Dercy • Built with focus on simplicity and technical substance.',
    skills: {
      label: 'CORE SKILLS',
      columns: [
        {
          title: 'LANGUAGES',
          items: ['C Language', 'Java', 'JavaScript', 'TypeScript', 'Python', 'SQL', 'Bash / Shell']
        },
        {
          title: 'SYSTEMS',
          items: ['Linux Kernel', 'POSIX Threads', 'CENT / PIM', 'Fedora (QEMU)', 'Concurrency']
        },
        {
          title: 'WEB & BACKEND',
          items: ['RESTful APIs', 'HTML5 & CSS3', 'PostgreSQL', 'SQL Modeling', 'Web Architecture']
        },
        {
          title: 'TOOLS',
          items: ['Git & GitHub', 'Google Antigravity', 'Zed Editor', 'Manjaro Linux', 'GCC & Make']
        }
      ]
    }
  }
};
