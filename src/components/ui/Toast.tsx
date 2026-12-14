export interface ToastMessage {
  id: string;
  kind: "info" | "success" | "error";
  text: string;
}

export function ToastList({
  toasts,
  onDismiss,
}: {
  toasts: ToastMessage[];
  onDismiss: (id: string) => void;
}) {
  if (toasts.length === 0) return null;
  return (
    <div className="fixed bottom-11 right-4 z-50 flex max-w-sm flex-col gap-2">
      {toasts.map((t) => {
        const border =
          t.kind === "error"
            ? "border-err/40 text-err"
            : t.kind === "success"
              ? "border-ok/40 text-ok"
              : "border-white/10 text-ink";
        return (
          <div
            key={t.id}
            onClick={() => onDismiss(t.id)}
            className={`cursor-pointer rounded-lg border bg-bg-raised px-3.5 py-2.5 text-xs shadow-lg ${border}`}
          >
            {t.text}
          </div>
        );
      })}
    </div>
  );
}
