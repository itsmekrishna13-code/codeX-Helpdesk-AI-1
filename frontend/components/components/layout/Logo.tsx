export function Logo({ className = "h-8 w-8" }: { className?: string }) {
  return (
    <svg viewBox="0 0 32 32" className={className} aria-hidden>
      <rect width="32" height="32" rx="9" fill="rgb(var(--brand))" />
      <path d="M8 10.5A3.5 3.5 0 0 1 11.5 7h9A3.5 3.5 0 0 1 24 10.5v6a3.5 3.5 0 0 1-3.5 3.5H15l-4.5 4v-4h0A3.5 3.5 0 0 1 8 16.5z" fill="rgb(var(--on-brand))" />
      <circle cx="21.5" cy="22.5" r="3" fill="rgb(var(--accent))" />
    </svg>
  );
}
