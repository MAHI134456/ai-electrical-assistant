"use client";

import { useRef, useState } from "react";
import {
  Zap,
  Camera,
  X,
  Loader2,
  AlertTriangle,
  ListOrdered,
  ShieldAlert,
  Wrench,
  PackageSearch,
  Clock,
  Radio,
} from "lucide-react";
import { diagnose, fileToBase64, type DiagnosisResult } from "@/lib/api";
import ConfidenceGauge from "@/app/components/ConfidenceGauge";
import ThemeToggle from "@/app/components/ThemeToggle";

const EQUIPMENT_HINTS = [
  "UPS",
  "Induction Motor",
  "Circuit Breaker",
  "Transformer",
  "Contactor / Relay",
  "Other / Not sure",
];

export default function Home() {
  const [description, setDescription] = useState("");
  const [equipmentType, setEquipmentType] = useState("");
  const [imageFile, setImageFile] = useState<File | null>(null);
  const [imagePreview, setImagePreview] = useState<string | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [result, setResult] = useState<DiagnosisResult | null>(null);
  const fileInputRef = useRef<HTMLInputElement>(null);

  async function handleImageSelect(file: File) {
    setImageFile(file);
    setImagePreview(URL.createObjectURL(file));
  }

  function clearImage() {
    setImageFile(null);
    setImagePreview(null);
    if (fileInputRef.current) fileInputRef.current.value = "";
  }

  async function handleSubmit(e: React.FormEvent) {
    e.preventDefault();
    if (description.trim().length < 3) {
      setError("Give a short description of the fault first.");
      return;
    }
    setError(null);
    setLoading(true);
    setResult(null);
    try {
      const image_base64 = imageFile ? await fileToBase64(imageFile) : undefined;
      const data = await diagnose({
        description,
        equipment_type: equipmentType || undefined,
        image_base64,
      });
      setResult(data);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Something went wrong reaching the backend.");
    } finally {
      setLoading(false);
    }
  }

  return (
    <main className="min-h-screen pb-24">
      {/* Header */}
      <header className="border-b border-panel-border">
        <div className="h-1.5 bg-diagonal-hazard" />
        <div className="mx-auto max-w-5xl px-6 py-6 flex items-center gap-4">
          <div className="flex h-11 w-11 items-center justify-center rounded bg-hazard text-panel rivet">
            <Zap className="h-6 w-6" strokeWidth={2.5} />
          </div>
          <div>
            <h1 className="font-display text-3xl font-bold uppercase tracking-wide leading-none">
              Volt<span className="text-hazard">/</span>Line
            </h1>
            <p className="font-mono text-xs uppercase tracking-[0.2em] text-ink-muted mt-1">
              AI Maintenance Assistant — Electrical Equipment
            </p>
          </div>
          <ThemeToggle />
        </div>
      </header>

      <div className="mx-auto max-w-5xl px-6">
        {/* Input console */}
        <section className="mt-8 rounded-lg border border-panel-border bg-panel rivet overflow-hidden">
          <div className="flex items-center gap-2 border-b border-panel-border bg-panel-light px-5 py-3">
            <Radio className="h-4 w-4 text-hazard" />
            <span className="font-mono text-xs uppercase tracking-[0.2em] text-ink-muted">
              Fault Input Console
            </span>
          </div>

          <form onSubmit={handleSubmit} className="p-5 sm:p-6 space-y-5">
            <div>
              <label htmlFor="description" className="block font-mono text-xs uppercase tracking-widest text-ink-muted mb-2">
                Describe the problem
              </label>
              <textarea
                id="description"
                rows={4}
                value={description}
                onChange={(e) => setDescription(e.target.value)}
                placeholder='e.g. "My UPS keeps beeping every 10 seconds" or "3-phase motor hums but won&rsquo;t start"'
                className="w-full rounded-md border border-panel-border bg-input px-4 py-3 text-ink placeholder:text-ink-muted/60 focus:border-hazard outline-none resize-none"
              />
            </div>

            <div className="grid gap-5 sm:grid-cols-2">
              <div>
                <label htmlFor="equipment" className="block font-mono text-xs uppercase tracking-widest text-ink-muted mb-2">
                  Equipment type (optional)
                </label>
                <select
                  id="equipment"
                  value={equipmentType}
                  onChange={(e) => setEquipmentType(e.target.value)}
                  className="w-full rounded-md border border-panel-border bg-input px-4 py-3 text-ink focus:border-hazard outline-none"
                >
                  <option value="">Let the AI decide</option>
                  {EQUIPMENT_HINTS.map((opt) => (
                    <option key={opt} value={opt}>
                      {opt}
                    </option>
                  ))}
                </select>
              </div>

              <div>
                <span className="block font-mono text-xs uppercase tracking-widest text-ink-muted mb-2">
                  Photo (optional)
                </span>
                {imagePreview ? (
                  <div className="relative h-[46px] flex items-center gap-3 rounded-md border border-panel-border bg-input px-3">
                    {/* eslint-disable-next-line @next/next/no-img-element */}
                    <img src={imagePreview} alt="Selected fault" className="h-8 w-8 rounded object-cover" />
                    <span className="truncate text-sm text-ink-muted">{imageFile?.name}</span>
                    <button
                      type="button"
                      onClick={clearImage}
                      className="ml-auto text-ink-muted hover:text-danger"
                      aria-label="Remove photo"
                    >
                      <X className="h-4 w-4" />
                    </button>
                  </div>
                ) : (
                  <button
                    type="button"
                    onClick={() => fileInputRef.current?.click()}
                    className="flex w-full items-center gap-2 rounded-md border border-dashed border-panel-border bg-input-muted px-4 py-3 text-sm text-ink-muted hover:border-hazard hover:text-ink transition-colors"
                  >
                    <Camera className="h-4 w-4" />
                    Attach a photo of the equipment/fault
                  </button>
                )}
                <input
                  ref={fileInputRef}
                  type="file"
                  accept="image/*"
                  className="hidden"
                  onChange={(e) => e.target.files?.[0] && handleImageSelect(e.target.files[0])}
                />
              </div>
            </div>

            {error && (
              <p className="flex items-center gap-2 rounded-md border border-danger/40 bg-danger/10 px-4 py-2.5 text-sm text-danger">
                <AlertTriangle className="h-4 w-4 shrink-0" />
                {error}
              </p>
            )}

            <button
              type="submit"
              disabled={loading}
              className="inline-flex items-center gap-2 rounded-md bg-hazard px-6 py-3 font-display text-lg font-bold uppercase tracking-wide text-panel transition-transform hover:-translate-y-0.5 disabled:opacity-60 disabled:hover:translate-y-0"
            >
              {loading ? (
                <>
                  <Loader2 className="h-5 w-5 animate-spin" /> Running diagnostic…
                </>
              ) : (
                <>
                  <Zap className="h-5 w-5" /> Run diagnostic
                </>
              )}
            </button>
          </form>
        </section>

        {/* Result report */}
        {result && (
          <section className="mt-8 rounded-lg border border-panel-border bg-panel rivet overflow-hidden">
            <div className="flex flex-wrap items-center justify-between gap-4 border-b border-panel-border bg-panel-light px-5 py-4">
              <div>
                <p className="font-mono text-xs uppercase tracking-[0.2em] text-ink-muted">
                  Diagnostic report — {result.source === "ai" ? "AI model" : "offline knowledge base"}
                </p>
                <h2 className="font-display text-2xl font-bold uppercase tracking-wide">
                  {result.equipment_type}
                </h2>
              </div>
              <ConfidenceGauge value={result.confidence} />
            </div>

            <div className="p-5 sm:p-6 space-y-6">
              <p className="border-l-2 border-hazard pl-4 text-ink/90 italic">{result.summary}</p>

              <ReportSection icon={AlertTriangle} title="Possible causes" tone="text-hazard">
                <ul className="space-y-2">
                  {result.possible_causes.map((c, i) => (
                    <li key={i} className="flex items-start gap-2 text-sm">
                      <span className="mt-0.5 text-safe">✓</span>
                      <span>{c}</span>
                    </li>
                  ))}
                </ul>
              </ReportSection>

              <ReportSection icon={ListOrdered} title="Troubleshooting steps" tone="text-readout">
                <ol className="space-y-2">
                  {result.troubleshooting_steps.map((s, i) => (
                    <li key={i} className="flex items-start gap-3 text-sm">
                      <span className="font-mono text-xs shrink-0 mt-0.5 rounded bg-badge px-1.5 py-0.5 text-readout">
                        {String(i + 1).padStart(2, "0")}
                      </span>
                      <span>{s}</span>
                    </li>
                  ))}
                </ol>
              </ReportSection>

              <div className="rounded-md border border-danger/40 bg-danger/10 p-4">
                <div className="mb-2 flex items-center gap-2 text-danger">
                  <ShieldAlert className="h-4 w-4" />
                  <span className="font-mono text-xs uppercase tracking-widest">Safety warnings</span>
                </div>
                <ul className="space-y-1.5">
                  {result.safety_warnings.map((w, i) => (
                    <li key={i} className="text-sm text-ink/90">
                      • {w}
                    </li>
                  ))}
                </ul>
              </div>

              <div className="grid gap-6 sm:grid-cols-3">
                <ReportSection icon={Wrench} title="Required tools" tone="text-ink-muted" compact>
                  <ul className="space-y-1.5">
                    {result.required_tools.map((t, i) => (
                      <li key={i} className="text-sm">{t}</li>
                    ))}
                  </ul>
                </ReportSection>

                <ReportSection icon={PackageSearch} title="Likely spare parts" tone="text-ink-muted" compact>
                  <ul className="space-y-1.5">
                    {result.spare_parts.map((p, i) => (
                      <li key={i} className="text-sm">{p}</li>
                    ))}
                  </ul>
                </ReportSection>

                <ReportSection icon={Clock} title="Estimated repair time" tone="text-ink-muted" compact>
                  <p className="font-mono text-sm text-readout">{result.estimated_repair_time}</p>
                </ReportSection>
              </div>
            </div>
          </section>
        )}
      </div>
    </main>
  );
}

function ReportSection({
  icon: Icon,
  title,
  tone,
  compact,
  children,
}: {
  icon: React.ComponentType<{ className?: string }>;
  title: string;
  tone: string;
  compact?: boolean;
  children: React.ReactNode;
}) {
  return (
    <div>
      <div className={`mb-2.5 flex items-center gap-2 ${tone}`}>
        <Icon className="h-4 w-4" />
        <span className="font-mono text-xs uppercase tracking-widest">{title}</span>
      </div>
      <div className={compact ? "" : "pl-1"}>{children}</div>
    </div>
  );
}
