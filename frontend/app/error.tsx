"use client";
import { useLanguage } from "@/context/LanguageContext";
import { Button } from "@/components/ui/Button";

export default function ErrorPage({ reset }: { error: Error; reset: () => void }) {
  const { t } = useLanguage();
  return (
    <div role="alert" className="mx-auto max-w-md px-4 py-24 text-center">
      <h1 className="text-2xl font-semibold">{t("error.title")}</h1>
      <p className="mb-6 mt-2 text-muted">{t("error.body")}</p>
      <Button onClick={reset}>{t("common.retry")}</Button>
    </div>
  );
}
