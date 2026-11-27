import type { ButtonHTMLAttributes, PropsWithChildren } from "react";

type Variant = "primary" | "ghost";

interface Props extends ButtonHTMLAttributes<HTMLButtonElement> {
  variant?: Variant;
}

const base =
  "inline-flex items-center justify-center gap-2 rounded-lg px-4 py-2 text-sm font-medium transition-colors focus:outline-none focus-visible:ring-2 focus-visible:ring-accent/40 disabled:opacity-50";

const variants: Record<Variant, string> = {
  primary: "bg-accent text-bg hover:bg-accent-hover",
  ghost: "bg-bg-raised text-ink hover:bg-bg-surface border border-white/5",
};

export function Button({ variant = "primary", className = "", children, ...rest }: PropsWithChildren<Props>) {
  return <button className={`${base} ${variants[variant]} ${className}`} {...rest}>{children}</button>;
}