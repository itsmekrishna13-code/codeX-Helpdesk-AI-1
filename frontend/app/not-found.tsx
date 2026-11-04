"use client";
import Link from "next/link";
import { useLanguage } from "@/context/LanguageContext";

export default function NotFound() {
  const { t } = useLanguage();
  return (
    <div className="mx-auto max-w-md px-4 py-24 text-center">
      <h1 className="text-2xl font-semibold">{t("notfound.title")}</h1>
      <p className="mb-6 mt-2 text-muted">{t("notfound.body")}</p>
      <Link href="/" className="inline-flex h-11 items-center rounded-xl bg-brand px-5 text-sm font-medium text-on-brand">{t("common.home")}</Link>
    </div>
  );
}
