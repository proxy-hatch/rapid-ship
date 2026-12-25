const CHECKED_DIRECTORIES = ['docs/start/', 'docs/concepts/', 'docs/guides/', 'docs/reference/'];
const CHECKED_FILES = ['GLOSSARY.md'];
const STATUSES = ['built', 'in-review', 'designed'];
const BANNED_WORDS = ['100x', 'powerful', 'seamless', 'effortless'];

function isChecked(relativePath) {
  return (
    CHECKED_FILES.includes(relativePath) ||
    CHECKED_DIRECTORIES.some((directory) => relativePath.startsWith(directory))
  );
}

// Docusaurus puts `keywords` in the page head and shows `tags`, which can be objects with a label,
// so a banned word can sit in an array or an object of the front matter.
function stringsIn(value) {
  if (typeof value === 'string') {
    return [value];
  }
  if (value !== null && typeof value === 'object') {
    return Object.values(value).flatMap(stringsIn);
  }
  return [];
}

/**
 * Lists what the build must reject on a page. `relativePath` is the document's
 * repository-relative path with forward slashes, and each problem starts with it.
 * Only the pages that the site presents as documentation are checked.
 * A banned word is reported once, wherever it is in the content or in a string
 * anywhere in the front matter, arrays and nested objects included.
 */
function pageProblems(relativePath, frontMatter, content) {
  if (!isChecked(relativePath)) {
    return [];
  }
  const problems = [];
  const {status, status_detail: statusDetail} = frontMatter;
  if (status == null) {
    problems.push(`${relativePath}: status is missing; it must be one of ${STATUSES.join(', ')}`);
  } else if (!STATUSES.includes(status)) {
    problems.push(
      `${relativePath}: status ${JSON.stringify(status)} is not one of ${STATUSES.join(', ')}`,
    );
  }
  if (typeof statusDetail !== 'string' || statusDetail.trim() === '') {
    problems.push(`${relativePath}: status_detail must be a string that is not blank`);
  }
  const searchedText = [...stringsIn(frontMatter), content].join('\n').toLowerCase();
  for (const word of BANNED_WORDS) {
    if (searchedText.includes(word)) {
      problems.push(`${relativePath}: the page must not contain "${word}"`);
    }
  }
  return problems;
}

module.exports = {pageProblems};
