"use client";
import ReactMarkdown, { type Components } from "react-markdown";
import remarkGfm from "remark-gfm";
import rehypeSanitize from "rehype-sanitize";
import { redact } from "@/lib/redact";
import { safeHref } from "@/lib/sanitize";
import { cn } from "@/lib/utils";

// Markdown is parsed into React elements and passed through rehype-sanitize: no raw HTML, no XSS.
const components: Components = {
  a: ({ href, children }) => {
    const safe = safeHref(href);
    return safe ? (
      <a href={safe} target="_blank" rel="noopener noreferrer nofollow">{children}</a>
    ) : (
      <span>{children}</span>
    );
  },
  table: ({ children }) => (
    <div className="overflow-x-auto rounded-lg">
      <table>{children}</table>
    </div>
  ),
  img: () => null,
};

export function StreamingText({ text, streaming }: { text: string; streaming?: boolean }) {
  return (
    <div className={cn("answer", streaming && "caret")}>
      <ReactMarkdown remarkPlugins={[remarkGfm]} rehypePlugins={[rehypeSanitize]} components={components}>
        {redact(text)}
      </ReactMarkdown>
    </div>
  );
}
