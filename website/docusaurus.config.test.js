const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const {describe, test} = require('node:test');

const config = require('./docusaurus.config');
const sidebars = require('./sidebars');

const docsRoot = path.resolve(__dirname, '..') + path.sep;
const sitePages = path.join(__dirname, 'src', 'pages') + path.sep;

function sitePagesPlugin() {
  const plugin = config.plugins
    .filter((entry) => typeof entry === 'function')
    .map((createPlugin) => createPlugin())
    .find(({name}) => name === 'keep-site-pages-out-of-docs-rule');
  assert.ok(plugin, 'the config lists the keep-site-pages-out-of-docs-rule plugin');
  return plugin;
}

// The docs plugin's rule lists its content directories, each with a trailing separator.
const docsRule = () => ({test: /\.mdx?$/i, include: [docsRoot], use: [{loader: 'mdx-loader'}]});
const pagesRule = () => ({test: /\.mdx?$/i, include: [sitePages], use: [{loader: 'mdx-loader'}]});
const cssRule = () => ({test: /\.css$/i, use: ['style-loader', 'css-loader']});

function patch(...rules) {
  return sitePagesPlugin().configureWebpack({module: {rules}});
}

describe('the plugin that keeps the site pages out of the docs rule', () => {
  test('adds the site pages directory to the exclude of the one docs rule', () => {
    const result = patch(docsRule());
    assert.deepEqual(result.module.rules, [{...docsRule(), exclude: [sitePages]}]);
  });

  test('replaces the rule list instead of appending to it', () => {
    assert.deepEqual(patch(docsRule()).mergeStrategy, {'module.rules': 'replace'});
  });

  test('throws, naming the plugin and the count, when there are no rules', () => {
    assert.throws(() => patch(), (error) => {
      assert.ok(error instanceof Error);
      assert.match(error.message, /keep-site-pages-out-of-docs-rule/);
      assert.match(error.message, /\b0\b/);
      return true;
    });
  });

  test('throws, naming the plugin and the count, when no rule is the docs rule', () => {
    assert.throws(() => patch(cssRule(), pagesRule()), (error) => {
      assert.ok(error instanceof Error);
      assert.match(error.message, /keep-site-pages-out-of-docs-rule/);
      assert.match(error.message, /\b0\b/);
      return true;
    });
  });

  test('throws, naming the plugin and the count, when two rules are the docs rule', () => {
    assert.throws(() => patch(docsRule(), cssRule(), docsRule()), (error) => {
      assert.ok(error instanceof Error);
      assert.match(error.message, /keep-site-pages-out-of-docs-rule/);
      assert.match(error.message, /\b2\b/);
      return true;
    });
  });

  const existingExcludes = {
    'a RegExp': [/\.partial\.md$/, [/\.partial\.md$/, sitePages]],
    'a string': ['/some/directory/', ['/some/directory/', sitePages]],
    'an array': [
      ['/some/directory/', /\.draft\.md$/],
      ['/some/directory/', /\.draft\.md$/, sitePages],
    ],
  };

  for (const [kind, [previous, expected]] of Object.entries(existingExcludes)) {
    test(`keeps an exclude that is ${kind}, as an array before the site pages`, () => {
      const [rule] = patch({...docsRule(), exclude: previous}).module.rules;
      assert.deepEqual(rule.exclude, expected);
    });
  }

  test('returns the rules that are not the docs rule unchanged and in order', () => {
    const rules = patch(cssRule(), docsRule(), null, pagesRule()).module.rules;
    assert.equal(rules.length, 4);
    assert.deepEqual(rules[0], cssRule());
    assert.equal(rules[2], null);
    assert.deepEqual(rules[3], pagesRule());
  });

  test('leaves the given rules alone, so the next compilation patches the same way', () => {
    const rule = docsRule();
    rule.exclude = [/\.partial\.md$/];
    const webpackConfig = {module: {rules: [rule]}};
    const plugin = sitePagesPlugin();
    const first = plugin.configureWebpack(webpackConfig);
    const second = plugin.configureWebpack(webpackConfig);
    assert.deepEqual(rule.exclude, [/\.partial\.md$/]);
    assert.deepEqual(second, first);
  });
});

describe('the front matter that the config supplies for GLOSSARY.md', () => {
  test('gives the page the title Glossary, which is the browser title', async () => {
    const body = '# rapid-ship\n';
    const result = await config.markdown.parseFrontMatter({
      filePath: path.resolve(__dirname, '..', 'GLOSSARY.md'),
      fileContent: pageFile({}, body, 'a banned word in a comment: seamless'),
      defaultParseFrontMatter: async () => ({frontMatter: {}, content: body}),
    });
    assert.equal(result.frontMatter.title, 'Glossary');
    assert.equal(result.content, body);
  });
});

const plainBody = '# Modes\n\nIn Walk, the owner merges every pull request.\n';
const completeFrontMatter = {
  title: 'Modes: Walk to Flight',
  sidebar_position: 4,
  status: 'built',
  status_detail: 'Spec 1',
};

// A page as it sits on disk: a front matter block, a blank line and the body. A comment sits inside
// the block, where the YAML parser drops it.
function pageFile(frontMatter, body, comment) {
  const lines = Object.entries(frontMatter).map(([key, value]) => `${key}: ${JSON.stringify(value)}`);
  if (comment !== undefined) {
    lines.unshift(`# ${comment}`);
  }
  return ['---', ...lines, '---', '', body].join('\n');
}

// Calls the config's parseFrontMatter as Docusaurus does: `fileContent` is the whole file, and the
// default parser returns the front matter and the body without its block. The default parser
// returns a copy of the front matter, so a change that the hook makes to it cannot also change the
// expectation.
function parse(relativePath, frontMatter, body = plainBody, comment) {
  return config.markdown.parseFrontMatter({
    filePath: path.join(docsRoot, ...relativePath.split('/')),
    fileContent: pageFile(frontMatter, body, comment),
    defaultParseFrontMatter: async () => ({frontMatter: {...frontMatter}, content: body}),
  });
}

describe('the hook that applies the page rules to each document', () => {
  test('rejects a docs page without a status, naming the file', async () => {
    const frontMatter = {title: 'Modes', status_detail: 'Spec 1'};
    await assert.rejects(parse('docs/concepts/modes.md', frontMatter), (error) => {
      assert.ok(error instanceof Error);
      assert.match(error.message, /^docs\/concepts\/modes\.md: status is missing/);
      return true;
    });
  });

  test('returns the front matter and the content of a valid page unchanged', async () => {
    const result = await parse('docs/concepts/modes.md', completeFrontMatter);
    assert.deepEqual(result, {frontMatter: completeFrontMatter, content: plainBody});
  });

  test('reports every problem of a page in one error, each naming the file', async () => {
    const promise = parse('docs/concepts/modes.md', {title: 'Modes'}, 'A powerful page.');
    await assert.rejects(promise, (error) => {
      const lines = error.message.split('\n');
      assert.equal(lines.length, 3, error.message);
      assert.match(lines[0], /status is missing/);
      assert.match(lines[1], /status_detail/);
      assert.match(lines[2], /the page must not contain "powerful"/);
      for (const line of lines) {
        assert.ok(line.startsWith('docs/concepts/modes.md: '), line);
      }
      return true;
    });
  });

  test('passes the content of the page to the rules', async () => {
    const promise = parse('docs/concepts/modes.md', completeFrontMatter, 'A seamless page.\n');
    await assert.rejects(promise, (error) => {
      assert.match(error.message, /^docs\/concepts\/modes\.md: the page must not contain "seamless"$/);
      return true;
    });
  });

  test('does not read a banned word from a comment in the front matter of the file', async () => {
    const comment = '100x, powerful, seamless and effortless';
    const result = await parse('docs/concepts/modes.md', completeFrontMatter, plainBody, comment);
    assert.deepEqual(result, {frontMatter: completeFrontMatter, content: plainBody});
  });

  test('does not read a banned word from a key in the front matter of the file', async () => {
    const frontMatter = {...completeFrontMatter, effortless: true};
    const result = await parse('docs/concepts/modes.md', frontMatter);
    assert.deepEqual(result, {frontMatter, content: plainBody});
  });

  test('does not check a page that is not documentation', async () => {
    const designRecord = 'docs/superpowers/specs/2026-10-14-rapid-ship-design.md';
    const result = await parse(designRecord, {}, 'A 100x, powerful, seamless and effortless page.\n');
    assert.deepEqual(result.frontMatter, {});
  });

  test('gives the default parser the parameters that Docusaurus gave it', async () => {
    const calls = [];
    const params = {
      filePath: path.join(docsRoot, 'docs', 'concepts', 'modes.md'),
      fileContent: pageFile(completeFrontMatter, plainBody),
      defaultParseFrontMatter: async (given) => {
        calls.push(given);
        return {frontMatter: {...completeFrontMatter}, content: plainBody};
      },
    };
    await config.markdown.parseFrontMatter(params);
    assert.equal(calls.length, 1);
    assert.equal(calls[0], params);
  });
});

describe('the metadata that the config supplies for ARCHITECTURE.md', () => {
  test('is the slug /architecture and no other field', async () => {
    const result = await parse('ARCHITECTURE.md', {});
    assert.deepEqual(result.frontMatter, {slug: '/architecture'});
  });
});

describe('the metadata that the config supplies for GLOSSARY.md', () => {
  const supplied = {
    slug: '/reference/glossary',
    title: 'Glossary',
    sidebar_label: 'Glossary',
    status: 'built',
    status_detail: 'the glossary',
  };

  for (const [field, value] of Object.entries(supplied)) {
    test(`includes ${field} ${JSON.stringify(value)}`, async () => {
      const result = await parse('GLOSSARY.md', {});
      assert.equal(result.frontMatter[field], value);
    });
  }

  test('includes no other field', async () => {
    const result = await parse('GLOSSARY.md', {});
    assert.deepEqual(Object.keys(result.frontMatter).sort(), Object.keys(supplied).sort());
  });
});

describe('a page that only shares a file name with ARCHITECTURE.md or GLOSSARY.md', () => {
  for (const name of ['ARCHITECTURE.md', 'GLOSSARY.md']) {
    test(`gets no metadata from the config: docs/concepts/${name}`, async () => {
      const result = await parse(`docs/concepts/${name}`, completeFrontMatter);
      assert.deepEqual(result.frontMatter, completeFrontMatter);
    });
  }
});

describe('the site settings', () => {
  test('fail the build on a broken link', () => {
    assert.equal(config.onBrokenLinks, 'throw');
  });

  test('fail the build on a broken anchor', () => {
    assert.equal(config.onBrokenAnchors, 'throw');
  });

  test('fail the build on a broken Markdown link', () => {
    assert.equal(config.markdown.hooks.onBrokenMarkdownLinks, 'throw');
  });

  test('fail the build on a broken Markdown image', () => {
    assert.equal(config.markdown.hooks.onBrokenMarkdownImages, 'throw');
  });
});

describe('the documents that the docs plugin publishes', () => {
  const [, presetOptions] = config.presets.find(([name]) => name === '@docusaurus/preset-classic');

  test('leave out README.md, which Home replaces', () => {
    assert.ok(!presetOptions.docs.include.includes('README.md'), presetOptions.docs.include.join());
  });
});

// The ids of the pages in docs/<directory>, such as docs/guides/write-a-pattern.
function pagesOf(directory) {
  return fs
    .readdirSync(path.join(docsRoot, 'docs', directory))
    .filter((name) => name.endsWith('.md'))
    .map((name) => `docs/${directory}/${name.slice(0, -'.md'.length)}`);
}

// The sidebar_position in the front matter of the page with this id.
function sidebarPosition(id) {
  const text = fs.readFileSync(path.join(docsRoot, `${id}.md`), 'utf8');
  const [, frontMatter] = /^---\n([\s\S]*?)\n---\n/.exec(text);
  return Number(/^sidebar_position: (\d+)$/m.exec(frontMatter)[1]);
}

// The page that opens a category: the first one in its generated sidebar, which has the lowest
// sidebar_position.
function firstPage(directory) {
  const [first] = pagesOf(directory).sort((a, b) => sidebarPosition(a) - sidebarPosition(b));
  assert.ok(first, `docs/${directory} holds no page`);
  return `/${first}`;
}

const navbarItems = config.themeConfig.navbar.items;
const leftItems = navbarItems.filter(({position}) => position === 'left');
const categoryLinks = [
  ['Guides', 'guides'],
  ['Concepts', 'concepts'],
  ['Reference', 'reference'],
];

function navbarItem(label) {
  const item = leftItems.find((candidate) => candidate.label === label);
  assert.ok(item, `the navbar has a ${label} item on the left`);
  return item;
}

describe('the navbar', () => {
  test('lists Get started, Guides, Concepts and Reference on the left, in that order', () => {
    const labels = leftItems.map(({label}) => label);
    assert.deepEqual(labels, ['Get started', 'Guides', 'Concepts', 'Reference']);
  });

  test('lists the GitHub link alone on the right', () => {
    const rightItems = navbarItems.filter(({position}) => position === 'right');
    assert.deepEqual(rightItems, [
      {href: 'https://github.com/proxy-hatch/rapid-ship', label: 'GitHub', position: 'right'},
    ]);
  });

  test('links Get started to the Get started page', () => {
    assert.equal(navbarItem('Get started').to, '/docs/start/get-started');
  });

  for (const [label, directory] of categoryLinks) {
    test(`links ${label} to the first page of its sidebar category`, () => {
      assert.equal(navbarItem(label).to, firstPage(directory));
    });

    test(`gives each page of docs/${directory} its own sidebar position`, () => {
      const positions = pagesOf(directory).map(sidebarPosition);
      assert.equal(new Set(positions).size, positions.length, positions.join());
    });
  }

  test('uses plain links, because a doc item lights up for the whole sidebar', () => {
    for (const item of leftItems) {
      assert.equal(typeof item.to, 'string', item.label);
      assert.equal(item.type, undefined, item.label);
    }
  });
});

describe('the navbar highlight', () => {
  // Docusaurus lights a plain link when its activeBaseRegex matches the path of the page, which
  // starts with the base URL and ends with a slash.
  function litItems(sitePath) {
    const pathname = sitePath === '/' ? config.baseUrl : `${config.baseUrl}${sitePath.slice(1)}/`;
    return leftItems
      .filter(({activeBaseRegex}) => new RegExp(activeBaseRegex).test(pathname))
      .map(({label}) => label);
  }

  test('gives every link on the left an activeBaseRegex', () => {
    for (const {label, activeBaseRegex} of leftItems) {
      assert.equal(typeof activeBaseRegex, 'string', label);
    }
  });

  test('lights Get started alone on the Get started page', () => {
    assert.deepEqual(litItems('/docs/start/get-started'), ['Get started']);
  });

  for (const [label, directory] of categoryLinks) {
    test(`lights ${label} alone on each page of docs/${directory}`, () => {
      for (const id of pagesOf(directory)) {
        assert.deepEqual(litItems(`/${id}`), [label], id);
      }
    });
  }

  test('lights Reference alone on the Glossary page, which the Reference sidebar lists', () => {
    assert.deepEqual(litItems('/reference/glossary'), ['Reference']);
  });

  test('lights no item on Home or on any Start page but Get started', () => {
    const others = pagesOf('start').filter((id) => id !== 'docs/start/get-started');
    for (const sitePath of ['/', ...others.map((id) => `/${id}`)]) {
      assert.deepEqual(litItems(sitePath), [], sitePath);
    }
  });
});

describe('the sidebar', () => {
  const categories = sidebars.docs;

  function category(label) {
    const found = categories.find((candidate) => candidate.label === label);
    assert.ok(found, `the sidebar has a ${label} category`);
    return found;
  }

  test('has the categories Start, Guides, Concepts, Reference and Project, in that order', () => {
    assert.ok(categories.every(({type}) => type === 'category'));
    const labels = categories.map(({label}) => label);
    assert.deepEqual(labels, ['Start', 'Guides', 'Concepts', 'Reference', 'Project']);
  });

  test('opens every category except Project, which stays collapsed', () => {
    const states = categories.map(({label, collapsed}) => [label, collapsed]);
    assert.deepEqual(states, [
      ['Start', false],
      ['Guides', false],
      ['Concepts', false],
      ['Reference', false],
      ['Project', true],
    ]);
  });

  test('lists Home, Why rapid-ship, The journey and Get started in Start, in that order', () => {
    assert.deepEqual(category('Start').items, [
      {type: 'link', label: 'Home', href: '/'},
      'docs/start/why-rapid-ship',
      'docs/start/the-journey',
      'docs/start/get-started',
    ]);
  });

  test('orders the pages of Start by their sidebar positions', () => {
    const ids = category('Start').items.filter((item) => typeof item === 'string');
    assert.deepEqual(ids.map(sidebarPosition), [1, 2, 3]);
  });

  test('builds Guides from the docs/guides directory', () => {
    assert.deepEqual(category('Guides').items, [{type: 'autogenerated', dirName: 'docs/guides'}]);
  });

  test('builds Concepts and Reference from their directories, with the Glossary last', () => {
    assert.deepEqual(category('Concepts').items, [
      {type: 'autogenerated', dirName: 'docs/concepts'},
    ]);
    assert.deepEqual(category('Reference').items, [
      {type: 'autogenerated', dirName: 'docs/reference'},
      'GLOSSARY',
    ]);
  });
});
