import type { ButtonHTMLAttributes, PropsWithChildren } from "react";

type Variant = "primary" | "secondary" | "ghost";

interface Props extends ButtonHTMLAttributes<HTMLButtonElement> {
  variant?: Variant;
}

const base =
  "inline-flex items-center justify-center gap-2 rounded-lg px-3.5 py-2 text-xs font-medium transition-colors focus:outline-none focus-visible:ring-2 focus-visible:ring-accent/40 disabled:opacity-50";

const variants: Record<Variant, string> = {
  primary: "bg-accent text-bg font-semibold hover:bg-accent-hover",
  secondary: "bg-bg-raised text-ink hover:bg-white/10 border border-white/10",
  ghost: "text-ink-muted hover:text-ink hover:bg-white/5",
};

export function Button({ variant = "primary", className = "", children, ...rest }: PropsWithChildren<Props>) {
  return <button className={`${base} ${variants[variant]} ${className}`} {...rest}>{children}</button>;
}