export function TitleBar() {
  return (
    <header className="flex h-12 items-center justify-between border-b border-white/5 bg-bg-surface px-5">
      <div className="flex items-center gap-2">
        <div className="h-2 w-2 rounded-full bg-accent" />
        <span className="text-sm font-medium tracking-tight">Winnow</span>
        <span className="text-xs text-ink-faint">/ studio</span>
      </div>
      <div className="text-xs text-ink-faint">Phase 1</div>
    </header>
  );
}