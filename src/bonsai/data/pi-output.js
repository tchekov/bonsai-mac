// bonsai's only Pi extension: a tool result shows one line where it has binary data.
//
// A model needs about one token for each unreadable byte, so `cat` on a small program fills a
// 48K context. In calendar-rules, agents took a compiled `test/run-test` for a script: 25
// sessions ended that way, and the next one read the file again.
//
// In 21,669 recorded tool results, all 25 with binary data were more than 90% unreadable there.
// The readable ones with odd characters (a Latin-1 file, a test of control characters) had at
// most 6 of them, up to 10% of the lines.

const UNREADABLE = /[\x00-\x07\x0e-\x1a\x1c-\x1f\x7f\ufffd]/g;     // not \b, line ends and Esc, which programs print
const SHARE = 1 / 3;
const LEAST = 100;      // characters

const count = (text) => (text.match(UNREADABLE) || []).length;
const binary = (text) => count(text) > text.length * SHARE;

/** The text with everything from its first binary line to its last one replaced; null if it has none. */
export function withoutBinary(text) {
  if (count(text) < LEAST) return null;
  const lines = text.split("\n");
  const first = lines.findIndex(binary);
  if (first < 0) return null;
  let last = lines.length - 1;
  while (!binary(lines[last])) last--;
  const hidden = lines.slice(first, last + 1).join("\n");
  if (count(hidden) < LEAST || !binary(hidden)) return null;
  const note = `[not shown: ${hidden.length.toLocaleString("en-US")} characters of binary data, such as a compiled ` +
    "program, an image or text in UTF-16]";
  return [...lines.slice(0, first), note, ...lines.slice(last + 1)].join("\n");
}

export default function (pi) {
  pi.on("tool_result", (event) => {
    let changed = false;
    const content = event.content.map((block) => {
      const text = block.type === "text" ? withoutBinary(block.text) : null;
      if (text === null) return block;
      changed = true;
      return { ...block, text };
    });
    // Pi drops structuredContent (bash's exit code) unless it is returned too
    if (changed) return { content, structuredContent: event.structuredContent };
  });
}
