"use client";

import { ChangeEvent, FormEvent, useState } from "react";

interface DocumentIngestProps {
  onStatus: (value: string) => void;
  onError: (value: string) => void;
  onSuccess: () => void;
}

export default function DocumentIngest({ onStatus, onError, onSuccess }: DocumentIngestProps) {
  const [pasteText, setPasteText] = useState("");
  const [files, setFiles] = useState<FileList | null>(null);
  const [isUploading, setIsUploading] = useState(false);

  function handleFiles(event: ChangeEvent<HTMLInputElement>) {
    setFiles(event.target.files);
  }

  async function submitIngest(event: FormEvent) {
    event.preventDefault();
    onError("");
    onStatus("");

    if (!pasteText.trim() && (!files || files.length === 0)) {
      onError("Please paste text or choose a document to ingest.");
      return;
    }

    setIsUploading(true);
    const formData = new FormData();
    if (pasteText.trim()) {
      formData.append("paste_text", pasteText);
    }
    if (files) {
      Array.from(files).forEach((file) => {
        formData.append("files", file);
      });
    }

    try {
      const response = await fetch("http://localhost:8000/api/ingest", {
        method: "POST",
        body: formData,
      });

      if (!response.ok) {
        throw new Error("Ingestion failed.");
      }
      const data = await response.json();
      onSuccess();
      onStatus(`Ingested ${data.documents_added} document(s), ${data.chunks_added} chunk(s).`);
      setPasteText("");
      setFiles(null);
      (document.getElementById("file-upload") as HTMLInputElement | null)?.value && ((document.getElementById("file-upload") as HTMLInputElement).value = "");
    } catch (err) {
      onError("Failed to ingest documents. Check the backend and try again.");
    } finally {
      setIsUploading(false);
    }
  }

  return (
    <section className="ingest-card">
      <div className="chat-header">
        <div>
          <h2>Document ingestion</h2>
          <p>Paste text or upload files to build your local retrieval database.</p>
        </div>
      </div>
      <form className="ingest-form" onSubmit={submitIngest}>
        <label className="field-label">
          Pasted text
          <textarea
            value={pasteText}
            onChange={(event) => setPasteText(event.target.value)}
            placeholder="Paste document text here..."
            rows={8}
          />
        </label>

        <label className="field-label">
          Upload files
          <input id="file-upload" type="file" onChange={handleFiles} multiple />
        </label>

        <button type="submit" disabled={isUploading}>
          {isUploading ? "Ingesting..." : "Ingest documents"}
        </button>
      </form>
    </section>
  );
}
