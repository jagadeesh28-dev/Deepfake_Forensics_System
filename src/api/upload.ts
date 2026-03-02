export interface AIResult {
  label: string;
  confidence: number;
  risk: string;
}

export interface UploadResponse {
  status: string;
  case_id: string;
  ai_result: AIResult;
}

/**
 * Upload a file to the backend upload endpoint.
 * POST multipart/form-data with field name `file` and `email`.
 */
export async function uploadFile(file: File, email: string): Promise<UploadResponse> {
  const url = "http://127.0.0.1:8000/api/upload";

  const form = new FormData();
  form.append("file", file);
  form.append("email", email);

  const res = await fetch(url, {
    method: "POST",
    body: form,
  });

  if (!res.ok) {
    let body = "";
    try {
      body = await res.text();
    } catch {
      // ignore
    }
    throw new Error(`Upload failed: ${res.status} ${res.statusText} ${body}`);
  }

  const data = await res.json();

  return data as UploadResponse;
}
