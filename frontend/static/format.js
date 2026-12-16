// Light formatting for spoken lines: the model sometimes writes **bold**, *italic* or ***both***.
// Builds text nodes and <strong>/<em> elements only, never HTML, so a reply cannot inject markup.
// A marker needs text right inside it ("*sighs*", not "a * b"), so lone asterisks stay as typed.
const emphasis = /\*\*\*(?=\S)(.+?)(?<=\S)\*\*\*|\*\*(?=\S)(.+?)(?<=\S)\*\*|\*(?=[^\s*])(.+?)(?<=[^\s*])\*/g;

export function formatted(content) {
  const nodes = [];
  let last = 0;
  for (const match of content.matchAll(emphasis)) {
    if (match.index > last) nodes.push(document.createTextNode(content.slice(last, match.index)));
    const [, both, bold, italic] = match;
    const node = document.createElement(italic !== undefined ? "em" : "strong");
    if (both !== undefined) {
      const inner = document.createElement("em");
      inner.textContent = both;
      node.append(inner);
    } else {
      node.textContent = bold ?? italic;
    }
    nodes.push(node);
    last = match.index + match[0].length;
  }
  if (last < content.length) nodes.push(document.createTextNode(content.slice(last)));
  return nodes;
}

// The same text without markers, for screen-reader announcements.
export const plain = content => content.replace(emphasis, (_, both, bold, italic) => both ?? bold ?? italic);
