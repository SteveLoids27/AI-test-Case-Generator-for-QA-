"use client";

import axios from "axios";
import { useMemo, useState } from "react";

type AnalyzeResponse = {
  upload_id: string;
  image_url: string;
  original_filename: string;
  ui: {
    page_name?: string;
    elements?: { type?: string; label?: string; notes?: string | null }[];
    workflows?: { name?: string; steps?: string[] }[];
  };
  tests: {
    test_cases?: {
      title?: string;
      priority?: string;
      steps?: string[];
      expected_result?: string;
      category?: string;
    }[];
  };
};

export default function HomePage() {
  const apiBase = useMemo(
    () => (process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000").replace(/\/$/, ""),
    [],
  );

  const [file, setFile] = useState<File | null>(null);
  const [uploadId, setUploadId] = useState<string | null>(null);
  const [previewUrl, setPreviewUrl] = useState<string | null>(null);
  const [result, setResult] = useState<AnalyzeResponse | null>(null);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const reset = () => {
    setError(null);
    setResult(null);
    setUploadId(null);
    if (previewUrl) URL.revokeObjectURL(previewUrl);
    setPreviewUrl(null);
    setFile(null);
  };

  const onPick = (f: File | null) => {
    reset();
    if (!f) return;
    setFile(f);
    setPreviewUrl(URL.createObjectURL(f));
  };

  const upload = async () => {
    if (!file) return;
    setBusy(true);
    setError(null);
    setResult(null);
    setUploadId(null);
    try {
      const fd = new FormData();
      fd.append("image", file);
      const res = await axios.post<{ upload_id: string; image_url: string; original_filename: string }>(
        `${apiBase}/upload`,
        fd,
        { headers: { "Content-Type": "multipart/form-data" } },
      );
      setUploadId(res.data.upload_id);
    } catch (e: unknown) {
      if (axios.isAxiosError(e)) {
        setError(e.response?.data?.detail ?? e.message);
      } else {
        setError("Upload failed");
      }
    } finally {
      setBusy(false);
    }
  };

  const analyze = async () => {
    if (!uploadId) return;
    setBusy(true);
    setError(null);
    setResult(null);
    try {
      const res = await axios.post<AnalyzeResponse>(`${apiBase}/analyze`, { upload_id: uploadId });
      setResult(res.data);
    } catch (e: unknown) {
      if (axios.isAxiosError(e)) {
        const d = e.response?.data;
        setError(typeof d?.detail === "string" ? d.detail : e.message);
      } else {
        setError("Analyze failed");
      }
    } finally {
      setBusy(false);
    }
  };

  const downloadReport = async () => {
    if (!result?.upload_id) return;
    setBusy(true);
    setError(null);
    try {
      const res = await axios.get(`${apiBase}/export/csv/${result.upload_id}`, {
        responseType: "blob",
      });
      const blob = new Blob([res.data], { type: "text/csv;charset=utf-8;" });
      const url = URL.createObjectURL(blob);
      const a = document.createElement("a");
      a.href = url;
      a.download = `qa_report_${result.upload_id}.csv`;
      document.body.appendChild(a);
      a.click();
      a.remove();
      URL.revokeObjectURL(url);
    } catch (e: unknown) {
      if (axios.isAxiosError(e)) {
        const d = e.response?.data as { detail?: string } | undefined;
        setError(typeof d?.detail === "string" ? d.detail : e.message);
      } else {
        setError("Download failed");
      }
    } finally {
      setBusy(false);
    }
  };

  const imageSrc = result ? `${apiBase}${result.image_url}` : previewUrl;

  return (
    <main className="mx-auto flex max-w-5xl flex-col gap-8 px-4 py-10">
      <header className="space-y-2">
        <h1 className="text-2xl font-semibold tracking-tight">AI QA Test Case Generator (MVP)</h1>
        <p className="text-sm text-slate-400">
          Upload a UI screenshot, run analysis, and review structured UI extraction plus generated test cases.
        </p>
      </header>

      <section className="rounded-xl border border-slate-800 bg-slate-900/40 p-5">
        <div className="flex flex-col gap-4 sm:flex-row sm:items-end sm:justify-between">
          <div className="space-y-2">
            <label className="text-sm font-medium text-slate-200" htmlFor="shot">
              Screenshot (PNG / JPG / WebP)
            </label>
            <input
              id="shot"
              type="file"
              accept="image/png,image/jpeg,image/webp"
              className="block w-full max-w-md text-sm text-slate-300 file:mr-3 file:rounded-md file:border-0 file:bg-slate-800 file:px-3 file:py-2 file:text-sm file:text-slate-100 hover:file:bg-slate-700"
              onChange={(e) => onPick(e.target.files?.[0] ?? null)}
            />
          </div>
          <div className="flex flex-wrap gap-2">
            <button
              type="button"
              className="rounded-md bg-indigo-600 px-4 py-2 text-sm font-medium text-white hover:bg-indigo-500 disabled:opacity-50"
              disabled={!file || busy}
              onClick={upload}
            >
              Upload
            </button>
            <button
              type="button"
              className="rounded-md bg-slate-800 px-4 py-2 text-sm font-medium text-slate-100 hover:bg-slate-700 disabled:opacity-50"
              disabled={!uploadId || busy}
              onClick={analyze}
            >
              Analyze with LLM
            </button>
            <button
              type="button"
              className="rounded-md border border-slate-700 px-4 py-2 text-sm text-slate-200 hover:bg-slate-800 disabled:opacity-50"
              disabled={busy}
              onClick={reset}
            >
              Reset
            </button>
            <button
              type="button"
              className="rounded-md border border-emerald-700 bg-emerald-900/40 px-4 py-2 text-sm text-emerald-200 hover:bg-emerald-800/40 disabled:opacity-50"
              disabled={!result || busy}
              onClick={downloadReport}
            >
              Download Report
            </button>
          </div>
        </div>
        {uploadId ? (
          <p className="mt-3 text-xs text-slate-500">
            Upload id: <span className="font-mono text-slate-400">{uploadId}</span>
          </p>
        ) : null}
        {error ? <p className="mt-3 text-sm text-rose-400">{error}</p> : null}
      </section>

      {imageSrc ? (
        <section className="space-y-2">
          <h2 className="text-sm font-medium text-slate-300">Preview</h2>
          {/* eslint-disable-next-line @next/next/no-img-element */}
          <img
            src={imageSrc}
            alt="Screenshot preview"
            className="w-full rounded-lg border border-slate-800 bg-black object-contain"
          />
        </section>
      ) : null}

      {result ? (
        <section className="space-y-6">
          <h2 className="text-lg font-semibold text-slate-100">Structured results</h2>

          <div className="grid gap-6 lg:grid-cols-2">
            <div className="rounded-xl border border-slate-800 bg-slate-900/30 p-4">
              <h3 className="text-sm font-medium text-indigo-300">UI</h3>
              <p className="mt-2 text-sm text-slate-200">
                <span className="text-slate-500">Page:</span> {result.ui?.page_name ?? "—"}
              </p>
              <ul className="mt-3 list-disc space-y-1 pl-5 text-sm text-slate-300">
                {(result.ui?.elements ?? []).map((el, i) => (
                  <li key={i}>
                    <span className="font-mono text-xs text-slate-400">{el.type}</span> — {el.label}
                    {el.notes ? <span className="text-slate-500"> ({el.notes})</span> : null}
                  </li>
                ))}
              </ul>
            </div>

            <div className="rounded-xl border border-slate-800 bg-slate-900/30 p-4">
              <h3 className="text-sm font-medium text-indigo-300">Workflows</h3>
              <ul className="mt-3 space-y-3 text-sm text-slate-300">
                {(result.ui?.workflows ?? []).map((w, i) => (
                  <li key={i}>
                    <p className="font-medium text-slate-100">{w.name}</p>
                    <ol className="mt-1 list-decimal space-y-1 pl-5">
                      {(w.steps ?? []).map((s, j) => (
                        <li key={j}>{s}</li>
                      ))}
                    </ol>
                  </li>
                ))}
              </ul>
            </div>
          </div>

          <div className="overflow-hidden rounded-xl border border-slate-800">
            <table className="w-full border-collapse text-left text-sm">
              <thead className="bg-slate-900/60 text-xs uppercase tracking-wide text-slate-400">
                <tr>
                  <th className="px-3 py-2">Title</th>
                  <th className="px-3 py-2">Priority</th>
                  <th className="px-3 py-2">Category</th>
                  <th className="px-3 py-2">Steps</th>
                  <th className="px-3 py-2">Expected</th>
                </tr>
              </thead>
              <tbody>
                {(result.tests?.test_cases ?? []).map((tc, i) => (
                  <tr key={i} className="border-t border-slate-800 align-top">
                    <td className="px-3 py-2 text-slate-100">{tc.title}</td>
                    <td className="px-3 py-2 text-slate-300">{tc.priority}</td>
                    <td className="px-3 py-2 text-slate-300">{tc.category}</td>
                    <td className="px-3 py-2 text-slate-300">
                      <ol className="list-decimal space-y-1 pl-4">
                        {(tc.steps ?? []).map((s, j) => (
                          <li key={j}>{s}</li>
                        ))}
                      </ol>
                    </td>
                    <td className="px-3 py-2 text-slate-300">{tc.expected_result}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </section>
      ) : null}
    </main>
  );
}
