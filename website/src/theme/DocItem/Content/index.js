import React from 'react';
import Content from '@theme-original/DocItem/Content';
import {useDoc} from '@docusaurus/plugin-content-docs/client';

// Other pages, such as the decision records, use `status` for their own purposes.
const STATUS_LABELS = new Map([
  ['built', 'Built'],
  ['in-review', 'In review'],
  ['designed', 'Designed'],
]);

export default function ContentWithStatus(props) {
  const {frontMatter} = useDoc();
  const label = STATUS_LABELS.get(frontMatter.status);
  const detail =
    typeof frontMatter.status_detail === 'string' ? frontMatter.status_detail.trim() : '';
  return (
    <>
      {label && (
        <p className={`page-status page-status--${frontMatter.status}`}>
          {detail ? `${label} · ${detail}` : label}
        </p>
      )}
      <Content {...props} />
    </>
  );
}
