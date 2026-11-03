"use client";
import { useRouter } from "next/navigation";
import { useState, type FormEvent } from "react";
import { Button } from "@/components/ui/Button";
import { Input } from "@/components/ui/Input";
import { adminLogin } from "@/lib/api";
import { toApiError } from "@/lib/errors";

export default function AdminLoginPage() {
  const router = useRouter();
  const [token, setToken] = useState("");
  const [error, setError] = useState<string | null>(null);
  const [busy, setBusy] = useState(false);

  async function submit(e: FormEvent) {
    e.preventDefault();
    if (!token.trim()) return setError("Enter the admin token.");
    setBusy(true);
    setError(null);
    try {
      await adminLogin(token.trim());
      router.replace("/admin");
    } catch (err) {
      const code = toApiError(err).code;
      setError(code === "unauthorized" ? "That token isn't valid." : "Couldn't reach the server. Try again.");
    } finally {
      setBusy(false);
    }
  }

  return (
    <div className="mx-auto max-w-sm px-4 py-20">
      <h1 className="text-2xl font-bold">Staff login</h1>
      <p className="mb-6 mt-1 text-sm text-muted">Upload documents and manage the index.</p>
      <form onSubmit={submit} className="space-y-4">
        <Input label="Admin token" type="password" autoComplete="current-password" value={token} onChange={(e) => setToken(e.target.value)} error={error} />
        <Button type="submit" className="w-full" loading={busy}>Log in</Button>
      </form>
    </div>
  );
}
