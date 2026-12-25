const path = require('node:path');

const {pageProblems} = require('./page-rules');

const repositoryRoot = path.resolve(__dirname, '..');

// The docs content path is the repository root, so the docs Markdown rule would also claim the
// Markdown pages under src/pages and chain a second loader onto them. The plugin throws unless
// exactly one rule is the docs rule: none means the exclusion no longer reaches the pages, and
// more than one means the match is too broad.
function keepSitePagesOutOfDocsRule() {
  const name = 'keep-site-pages-out-of-docs-rule';
  const docsRoot = repositoryRoot + path.sep;
  const sitePages = path.join(__dirname, 'src', 'pages') + path.sep;
  return {
    name,
    configureWebpack(config) {
      let patched = 0;
      const rules = config.module.rules.map((rule) => {
        if (!(Array.isArray(rule?.include) && rule.include.includes(docsRoot))) {
          return rule;
        }
        patched += 1;
        const exclude = rule.exclude == null ? [] : [].concat(rule.exclude);
        return {...rule, exclude: [...exclude, sitePages]};
      });
      if (patched !== 1) {
        throw new Error(`${name}: expected exactly one docs rule, found ${patched}`);
      }
      return {mergeStrategy: {'module.rules': 'replace'}, module: {rules}};
    },
  };
}

/** @type {import('@docusaurus/types').Config} */
module.exports = {
  title: 'rapid-ship',
  tagline: 'Becoming a 100x developer starts with agents that earn your trust.',
  url: 'https://proxy-hatch.github.io',
  baseUrl: '/rapid-ship/',
  organizationName: 'proxy-hatch',
  projectName: 'rapid-ship',
  trailingSlash: true,
  onBrokenLinks: 'throw',
  onBrokenAnchors: 'throw',
  staticDirectories: ['../asset/public'],
  markdown: {
    format: 'md',
    hooks: {
      onBrokenMarkdownLinks: 'throw',
      onBrokenMarkdownImages: 'throw',
    },
    async parseFrontMatter(params) {
      const result = await params.defaultParseFrontMatter(params);
      const relativePath = path.relative(repositoryRoot, params.filePath).split(path.sep).join('/');
      // Supply site metadata without adding website-only fields to GitHub docs.
      if (relativePath === 'ARCHITECTURE.md') {
        Object.assign(result.frontMatter, {slug: '/architecture'});
      } else if (relativePath === 'GLOSSARY.md') {
        Object.assign(result.frontMatter, {
          slug: '/reference/glossary',
          title: 'Glossary',
          sidebar_label: 'Glossary',
          status: 'built',
          status_detail: 'the glossary',
        });
      }
      const problems = pageProblems(relativePath, result.frontMatter, result.content);
      if (problems.length > 0) {
        throw new Error(problems.join('\n'));
      }
      return result;
    },
  },
  plugins: [keepSitePagesOutOfDocsRule],
  presets: [
    [
      '@docusaurus/preset-classic',
      {
        docs: {
          path: '..',
          include: ['GLOSSARY.md', 'ARCHITECTURE.md', 'docs/**/*.md'],
          exclude: ['**/AGENTS.md', 'docs/corrections/**'],
          routeBasePath: '/',
          sidebarPath: './sidebars.js',
          editUrl: ({docPath}) =>
            `https://github.com/proxy-hatch/rapid-ship/edit/main/${docPath}`,
          numberPrefixParser: false,
        },
        blog: false,
        theme: {customCss: './src/css/custom.css'},
      },
    ],
  ],
  themeConfig: {
    colorMode: {respectPrefersColorScheme: true},
    navbar: {
      title: 'rapid-ship',
      logo: {alt: 'rapid-ship boat', src: 'logo.jpeg'},
      items: [
        // Plain links: a doc item is active for the whole sidebar, so every item would always light up.
        {
          to: '/docs/start/get-started',
          label: 'Get started',
          position: 'left',
          activeBaseRegex: '/start/get-started',
        },
        {
          to: '/docs/guides/set-up-a-repository-with-rs-setup',
          label: 'Guides',
          position: 'left',
          activeBaseRegex: '/guides/',
        },
        {
          to: '/docs/concepts/life-of-one-change',
          label: 'Concepts',
          position: 'left',
          activeBaseRegex: '/concepts/',
        },
        {
          to: '/docs/reference/rapid-ship-cli',
          label: 'Reference',
          position: 'left',
          activeBaseRegex: '/reference/',
        },
        {href: 'https://github.com/proxy-hatch/rapid-ship', label: 'GitHub', position: 'right'},
      ],
    },
    footer: {
      style: 'light',
      copyright: 'rapid-ship · Early preview. Build trust before adding autonomy.',
    },
  },
};
