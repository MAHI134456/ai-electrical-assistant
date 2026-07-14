export interface DiagnosisResult {
  equipment_type: string;
  summary: string;
  possible_causes: string[];
  troubleshooting_steps: string[];
  safety_warnings: string[];
  required_tools: string[];
  spare_parts: string[];
  estimated_repair_time: string;
  confidence: number;
  source: "ai" | "knowledge_base";
}

export interface DiagnosisRequestPayload {
  description: string;
  equipment_type?: string;
  image_base64?: string;
}

const API_BASE = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000";

export async function diagnose(payload: DiagnosisRequestPayload): Promise<DiagnosisResult> {
  const res = await fetch(`${API_BASE}/api/diagnose`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(payload),
  });

  if (!res.ok) {
    const body = await res.json().catch(() => ({ detail: "Unknown error" }));
    throw new Error(body.detail || `Request failed with status ${res.status}`);
  }

  return res.json();
}

export function fileToBase64(file: File): Promise<string> {
  return new Promise((resolve, reject) => {
    const reader = new FileReader();
    reader.onload = () => {
      const result = reader.result as string;
      resolve(result.split(",")[1] ?? result);
    };
    reader.onerror = reject;
    reader.readAsDataURL(file);
  });
}
