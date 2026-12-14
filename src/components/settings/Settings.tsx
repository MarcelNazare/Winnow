import { useEffect, useState } from "react";
import { Button } from "@/components/ui/Button";
import { Dialog } from "@/components/ui/Dialog";
import { updateSettings } from "@/lib/api";
import type { CaptionStyle } from "@/types/clip";
import type { UserSettings } from "@/types/api";

interface SettingsDialogProps {
  open: boolean;
  onClose: () => void;
  initialSettings: UserSettings | null;
  onSaved: (settings: UserSettings, geminiConfigured: boolean) => void;
  onNotify: (kind: "success" | "error", text: string) => void;
}

export function SettingsDialog({
  open,
  onClose,
  initialSettings,
  onSaved,
  onNotify,
}: SettingsDialogProps) {
  const [form, setForm] = useState<UserSettings | null>(initialSettings);
  const [saving, setSaving] = useState(false);

  useEffect(() => {
    if (open && initialSettings) {
      setForm(initialSettings);
    }
  }, [open, initialSettings]);

  if (!form) return null;

  async function handleSave() {
    if (!form) return;
    setSaving(true);
    try {
      const res = await updateSettings(form);
      onSaved(res.settings, res.gemini_key_configured);
      onNotify("success", "Settings saved");
      onClose();
    } catch (e) {
      onNotify("error", e instanceof Error ? e.message : "Failed to save settings");
    } finally {
      setSaving(false);
    }
  }

  return (
    <Dialog open={open} onClose={onClose} title="Settings & Brand Kit" maxWidthClass="max-w-2xl">
      <div className="space-y-5 text-xs">
        <section className="space-y-3 rounded-xl border border-white/5 bg-bg p-4">
          <h3 className="text-xs font-semibold text-ink">AI Clip Selection (BYO Key)</h3>
          <div className="grid grid-cols-1 gap-3 sm:grid-cols-2">
            <div>
              <label className="mb-1 block text-[11px] text-ink-muted">Provider</label>
              <select
                value={form.llm_provider}
                onChange={(e) =>
                  setForm({ ...form, llm_provider: e.target.value as UserSettings["llm_provider"] })
                }
                className="w-full rounded-lg border border-white/10 bg-bg-surface px-3 py-2 text-xs text-ink"
              >
                <option value="gemini">Google Gemini (Free Tier / API Key)</option>
                <option value="openai_compatible">OpenAI / Local Ollama / llama.cpp</option>
              </select>
            </div>
            <div>
              <label className="mb-1 block text-[11px] text-ink-muted">Model</label>
              <input
                value={form.gemini_model}
                onChange={(e) => setForm({ ...form, gemini_model: e.target.value })}
                className="w-full rounded-lg border border-white/10 bg-bg-surface px-3 py-2 text-xs text-ink"
              />
            </div>
          </div>

          {form.llm_provider === "gemini" ? (
            <div>
              <label className="mb-1 block text-[11px] text-ink-muted">
                Gemini API Key (Google AI Studio)
              </label>
              <input
                type="password"
                value={form.gemini_api_key}
                onChange={(e) => setForm({ ...form, gemini_api_key: e.target.value })}
                placeholder="AIza..."
                className="w-full rounded-lg border border-white/10 bg-bg-surface px-3 py-2 font-mono text-xs text-ink"
              />
            </div>
          ) : (
            <div className="grid grid-cols-1 gap-3 sm:grid-cols-2">
              <div>
                <label className="mb-1 block text-[11px] text-ink-muted">Base URL</label>
                <input
                  value={form.llm_base_url}
                  onChange={(e) => setForm({ ...form, llm_base_url: e.target.value })}
                  placeholder="http://localhost:11434/v1"
                  className="w-full rounded-lg border border-white/10 bg-bg-surface px-3 py-2 font-mono text-xs text-ink"
                />
              </div>
              <div>
                <label className="mb-1 block text-[11px] text-ink-muted">API Key (optional for local)</label>
                <input
                  type="password"
                  value={form.openai_api_key}
                  onChange={(e) => setForm({ ...form, openai_api_key: e.target.value })}
                  className="w-full rounded-lg border border-white/10 bg-bg-surface px-3 py-2 font-mono text-xs text-ink"
                />
              </div>
            </div>
          )}
        </section>

        <section className="space-y-3 rounded-xl border border-white/5 bg-bg p-4">
          <h3 className="text-xs font-semibold text-ink">Local Whisper Transcription</h3>
          <div className="grid grid-cols-3 gap-3">
            <div>
              <label className="mb-1 block text-[11px] text-ink-muted">Model Size</label>
              <select
                value={form.whisper_model}
                onChange={(e) => setForm({ ...form, whisper_model: e.target.value })}
                className="w-full rounded-lg border border-white/10 bg-bg-surface px-3 py-2 text-xs text-ink"
              >
                <option value="tiny">tiny (fastest)</option>
                <option value="base">base (recommended)</option>
                <option value="small">small</option>
                <option value="medium">medium</option>
                <option value="large-v3">large-v3 (most accurate)</option>
              </select>
            </div>
            <div>
              <label className="mb-1 block text-[11px] text-ink-muted">Device</label>
              <select
                value={form.whisper_device}
                onChange={(e) => setForm({ ...form, whisper_device: e.target.value })}
                className="w-full rounded-lg border border-white/10 bg-bg-surface px-3 py-2 text-xs text-ink"
              >
                <option value="cpu">cpu</option>
                <option value="cuda">cuda (GPU)</option>
                <option value="auto">auto</option>
              </select>
            </div>
            <div>
              <label className="mb-1 block text-[11px] text-ink-muted">Target Clips</label>
              <input
                type="number"
                min={1}
                max={20}
                value={form.target_clip_count}
                onChange={(e) =>
                  setForm({ ...form, target_clip_count: Math.max(1, Number(e.target.value) || 10) })
                }
                className="w-full rounded-lg border border-white/10 bg-bg-surface px-3 py-2 font-mono text-xs text-ink"
              />
            </div>
          </div>
        </section>

        <section className="space-y-3 rounded-xl border border-white/5 bg-bg p-4">
          <h3 className="text-xs font-semibold text-ink">Brand Kit (Burned Captions)</h3>
          <div className="grid grid-cols-2 gap-3 sm:grid-cols-4">
            <div>
              <label className="mb-1 block text-[11px] text-ink-muted">Style Preset</label>
              <select
                value={form.brand_kit.caption_style}
                onChange={(e) =>
                  setForm({
                    ...form,
                    brand_kit: { ...form.brand_kit, caption_style: e.target.value as CaptionStyle },
                  })
                }
                className="w-full rounded-lg border border-white/10 bg-bg-surface px-2.5 py-2 text-xs text-ink"
              >
                <option value="founder">Founder</option>
                <option value="minimal">Minimal</option>
                <option value="bold">Bold</option>
              </select>
            </div>
            <div>
              <label className="mb-1 block text-[11px] text-ink-muted">Highlight Color</label>
              <input
                type="color"
                value={form.brand_kit.accent_color}
                onChange={(e) =>
                  setForm({
                    ...form,
                    brand_kit: { ...form.brand_kit, accent_color: e.target.value },
                  })
                }
                className="h-9 w-full cursor-pointer rounded-lg border border-white/10 bg-bg-surface p-1"
              />
            </div>
            <div>
              <label className="mb-1 block text-[11px] text-ink-muted">Font Size</label>
              <input
                type="number"
                min={32}
                max={96}
                value={form.brand_kit.font_size}
                onChange={(e) =>
                  setForm({
                    ...form,
                    brand_kit: { ...form.brand_kit, font_size: Number(e.target.value) || 58 },
                  })
                }
                className="w-full rounded-lg border border-white/10 bg-bg-surface px-2.5 py-2 font-mono text-xs text-ink"
              />
            </div>
            <div>
              <label className="mb-1 block text-[11px] text-ink-muted">Position</label>
              <select
                value={form.brand_kit.position}
                onChange={(e) =>
                  setForm({
                    ...form,
                    brand_kit: {
                      ...form.brand_kit,
                      position: e.target.value as "bottom" | "center",
                    },
                  })
                }
                className="w-full rounded-lg border border-white/10 bg-bg-surface px-2.5 py-2 text-xs text-ink"
              >
                <option value="bottom">Lower Third</option>
                <option value="center">Center</option>
              </select>
            </div>
          </div>
        </section>

        <div className="flex justify-end gap-2">
          <Button variant="ghost" onClick={onClose}>
            Cancel
          </Button>
          <Button onClick={handleSave} disabled={saving}>
            {saving ? "Saving…" : "Save Settings"}
          </Button>
        </div>
      </div>
    </Dialog>
  );
}
