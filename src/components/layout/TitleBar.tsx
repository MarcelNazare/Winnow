export function TitleBar() {
  return (
    <header className="flex h-11 shrink-0 items-center justify-between border-b border-white/5 bg-bg-surface px-4">
      <div className="flex items-center gap-2">
        <div className="h-2 w-2 rounded-full bg-accent" />
        <span className="text-sm font-semibold tracking-tight text-ink">Winnow</span>
        <span className="text-xs text-ink-faint">/ studio</span>
      </div>
      <div className="text-[11px] text-ink-faint">Local-first · B2B Authority Clips</div>
    </header>
  );
}
