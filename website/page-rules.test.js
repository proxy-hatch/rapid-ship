const assert = require('node:assert/strict');
const {describe, test} = require('node:test');

const {pageProblems} = require('./page-rules');

const conceptPath = 'docs/concepts/modes.md';
const plainBody = '# Modes\n\nIn Walk, the owner merges every pull request.\n';
const completeFrontMatter = {
  title: 'Modes: Walk to Flight',
  sidebar_position: 4,
  status: 'built',
  status_detail: 'Spec 1',
};

function assertOneProblem(problems, path, pattern) {
  assert.equal(problems.length, 1, `expected one problem, got ${JSON.stringify(problems)}`);
  assert.ok(problems[0].startsWith(path), `a problem starts with the path: ${problems[0]}`);
  assert.match(problems[0], pattern);
}

describe('a checked page', () => {
  test('with a valid status, a status detail and plain words has no problems', () => {
    assert.deepEqual(pageProblems(conceptPath, completeFrontMatter, plainBody), []);
  });

  for (const status of ['built', 'in-review', 'designed']) {
    test(`accepts the status ${status}`, () => {
      assert.deepEqual(pageProblems(conceptPath, {...completeFrontMatter, status}, plainBody), []);
    });
  }

  test('without a status reports one problem', () => {
    const frontMatter = {title: 'Modes', status_detail: 'Spec 1'};
    assertOneProblem(pageProblems(conceptPath, frontMatter, plainBody), conceptPath, /\bstatus\b/);
  });

  for (const status of ['draft', 'Built', 'done', '', 'in review', 5]) {
    test(`reports the status ${JSON.stringify(status)} as invalid`, () => {
      const problems = pageProblems(conceptPath, {...completeFrontMatter, status}, plainBody);
      assertOneProblem(problems, conceptPath, /\bstatus\b/);
    });
  }

  test('reports a null status as missing', () => {
    const problems = pageProblems(conceptPath, {...completeFrontMatter, status: null}, plainBody);
    assertOneProblem(problems, conceptPath, /status is missing/);
  });

  test('with empty content has no problems by itself', () => {
    assert.deepEqual(pageProblems(conceptPath, completeFrontMatter, ''), []);
  });

  test('without a status_detail reports one problem', () => {
    const frontMatter = {title: 'Modes', status: 'built'};
    assertOneProblem(
      pageProblems(conceptPath, frontMatter, plainBody),
      conceptPath,
      /\bstatus_detail\b/,
    );
  });

  for (const statusDetail of ['', '   ', '\n']) {
    test(`reports the blank status_detail ${JSON.stringify(statusDetail)}`, () => {
      const frontMatter = {...completeFrontMatter, status_detail: statusDetail};
      assertOneProblem(
        pageProblems(conceptPath, frontMatter, plainBody),
        conceptPath,
        /\bstatus_detail\b/,
      );
    });
  }

  for (const statusDetail of [42, true, ['plan 5'], null]) {
    test(`reports the status_detail ${JSON.stringify(statusDetail)} that is not a string`, () => {
      const frontMatter = {...completeFrontMatter, status_detail: statusDetail};
      assertOneProblem(
        pageProblems(conceptPath, frontMatter, plainBody),
        conceptPath,
        /\bstatus_detail\b/,
      );
    });
  }

  test('reports every problem at once, each starting with the path', () => {
    const problems = pageProblems(conceptPath, {title: 'Modes'}, 'A powerful, seamless page.');
    assert.equal(problems.length, 4);
    for (const problem of problems) {
      assert.ok(problem.startsWith(conceptPath), problem);
    }
  });
});

describe('banned words', () => {
  const spellings = {
    '100x': ['100x', '100X'],
    powerful: ['powerful', 'POWERFUL', 'PoWeRfUl'],
    seamless: ['seamless', 'SEAMLESS', 'SeAmLeSs'],
    effortless: ['effortless', 'EFFORTLESS', 'EfFoRtLeSs'],
  };

  for (const [word, variants] of Object.entries(spellings)) {
    for (const variant of variants) {
      test(`reports ${variant} as one problem`, () => {
        const problems = pageProblems(conceptPath, completeFrontMatter, `A page with ${variant} in it.`);
        assertOneProblem(problems, conceptPath, new RegExp(word, 'i'));
      });
    }
  }

  test('reports a word that is repeated once', () => {
    const body = 'Powerful. More powerful. The most POWERFUL.';
    assertOneProblem(pageProblems(conceptPath, completeFrontMatter, body), conceptPath, /powerful/);
  });

  test('reports each different word', () => {
    const body = 'It is seamless and effortless, and it is 100x better.';
    const problems = pageProblems(conceptPath, completeFrontMatter, body);
    assert.equal(problems.length, 3);
    for (const problem of problems) {
      assert.ok(problem.startsWith(conceptPath), problem);
    }
  });

  test('finds a word inside a longer word', () => {
    const problems = pageProblems(conceptPath, completeFrontMatter, 'It works seamlessly.');
    assertOneProblem(problems, conceptPath, /seamless/);
  });

  for (const [token, word] of [
    ['powerfully', 'powerful'],
    ['effortlessly', 'effortless'],
    ['1100x', '100x'],
  ]) {
    test(`finds ${word} inside the longer token ${token}`, () => {
      const problems = pageProblems(conceptPath, completeFrontMatter, `It runs ${token} here.`);
      assertOneProblem(problems, conceptPath, new RegExp(word));
    });
  }

  test('finds a word in a code block', () => {
    const body = '```text\neffortless\n```\n';
    assertOneProblem(pageProblems(conceptPath, completeFrontMatter, body), conceptPath, /effortless/);
  });

  test('finds a word in the title', () => {
    const frontMatter = {...completeFrontMatter, title: 'A powerful tool'};
    assertOneProblem(pageProblems(conceptPath, frontMatter, plainBody), conceptPath, /powerful/);
  });

  test('finds a word in the status_detail', () => {
    const frontMatter = {...completeFrontMatter, status_detail: 'Seamless Spec 1'};
    assertOneProblem(pageProblems(conceptPath, frontMatter, plainBody), conceptPath, /seamless/);
  });

  test('finds a word in a string under another front matter key', () => {
    const frontMatter = {...completeFrontMatter, description: 'Effortless setup'};
    assertOneProblem(pageProblems(conceptPath, frontMatter, plainBody), conceptPath, /effortless/);
  });

  // Docusaurus puts keywords into the page head and shows tags on the page.
  test('finds a word in a keywords array', () => {
    const frontMatter = {...completeFrontMatter, keywords: ['rapid-ship', 'powerful']};
    assertOneProblem(pageProblems(conceptPath, frontMatter, plainBody), conceptPath, /powerful/);
  });

  test('finds a word in a tags entry that is a string', () => {
    const frontMatter = {...completeFrontMatter, tags: ['walk', 'seamless']};
    assertOneProblem(pageProblems(conceptPath, frontMatter, plainBody), conceptPath, /seamless/);
  });

  test('finds a word in the label of a tags entry', () => {
    const frontMatter = {
      ...completeFrontMatter,
      tags: [{label: 'Effortless', permalink: '/tags/effortless-setup'}],
    };
    assertOneProblem(pageProblems(conceptPath, frontMatter, plainBody), conceptPath, /effortless/);
  });

  test('finds a word in an object nested in an object and an array', () => {
    const frontMatter = {...completeFrontMatter, extra: {note: {deeper: ['plain', '100x']}}};
    assertOneProblem(pageProblems(conceptPath, frontMatter, plainBody), conceptPath, /100x/);
  });

  test('finds a word in a string value of last_update', () => {
    const frontMatter = {...completeFrontMatter, last_update: {date: new Date(0), author: 'Seamless'}};
    assertOneProblem(pageProblems(conceptPath, frontMatter, plainBody), conceptPath, /seamless/);
  });

  test('has no problem with a number, a boolean, null, a date or an empty value', () => {
    const frontMatter = {
      ...completeFrontMatter,
      sidebar_position: 100,
      draft: false,
      hide_title: true,
      last_update: null,
      date: new Date(0),
      keywords: [],
      tags: [100, true, null, {}],
      extra: {},
    };
    assert.deepEqual(pageProblems(conceptPath, frontMatter, plainBody), []);
  });

  test('reports a word once when it is in the front matter and in the content', () => {
    const frontMatter = {...completeFrontMatter, title: 'Powerful'};
    const problems = pageProblems(conceptPath, frontMatter, 'More powerful.');
    assertOneProblem(problems, conceptPath, /powerful/);
  });

  test('reports a word once when it is in several places of the front matter', () => {
    const frontMatter = {
      ...completeFrontMatter,
      title: 'Powerful',
      keywords: ['powerful'],
      tags: [{label: 'powerful'}],
    };
    assertOneProblem(pageProblems(conceptPath, frontMatter, 'More powerful.'), conceptPath, /powerful/);
  });

  test('reports each different word in the front matter', () => {
    const frontMatter = {...completeFrontMatter, keywords: ['seamless'], tags: [{label: '100x'}]};
    const problems = pageProblems(conceptPath, frontMatter, plainBody);
    assert.equal(problems.length, 2, JSON.stringify(problems));
    for (const problem of problems) {
      assert.ok(problem.startsWith(conceptPath), problem);
    }
  });
});

describe('where the rules apply', () => {
  const checkedPaths = [
    'docs/start/get-started.md',
    'docs/concepts/modes.md',
    'docs/concepts/deeper/page.md',
    'docs/guides/write-a-pattern.md',
    'docs/reference/skills.md',
    'GLOSSARY.md',
  ];

  for (const path of checkedPaths) {
    test(`checks ${path}`, () => {
      const problems = pageProblems(path, {}, plainBody);
      assert.equal(problems.length, 2, JSON.stringify(problems));
      for (const problem of problems) {
        assert.ok(problem.startsWith(path), problem);
      }
    });

    test(`accepts a complete ${path}`, () => {
      assert.deepEqual(pageProblems(path, completeFrontMatter, plainBody), []);
    });
  }

  const exemptPaths = [
    'website/src/pages/index.md',
    'ARCHITECTURE.md',
    'docs/credits.md',
    'docs/superpowers/specs/2026-10-14-kit-and-setup-design.md',
    'docs/superpowers/plans/2026-10-14-kit-and-setup.md',
    'docs/adr/0002-github-gates-merges-reviews-run-locally.md',
    'docs/trials/2026-10-21-agent-identity.md',
    'docs/branding.md',
    'docs/concepts.md',
    'docs/conceptsx/page.md',
    'docs/starting/page.md',
    'docs/guides-archive/page.md',
    'docs/references/page.md',
    'website/docs/concepts/page.md',
    'docs/GLOSSARY.md',
    'GLOSSARY.md.bak',
    'GLOSSARY.mdx',
  ];

  for (const path of exemptPaths) {
    test(`does not check ${path}`, () => {
      const body = 'A 100x, powerful, seamless and effortless page.';
      assert.deepEqual(pageProblems(path, {}, body), []);
    });
  }
});
